"""Xuất file chấm tay Tuần 5: mọi câu trả lời luật tự động chưa chấm được (NEEDS_JUDGE)
ở C0 và C4 của 3 mô hình trên bộ benchmark_v0.3 (308 câu), theo góp ý mentor ngày 06/12/2026.

- Lấy đầu ra `outputs/{pilot_80_v0.3,tv1_v0.3,tv3_v0.3}/{C0,C4}/{gemini-flash,qwen-7b,llama-3.1-8b}.jsonl`.
- Giữ câu có `auto_label(...) == NEEDS_JUDGE` (cùng vocab với `eval.run_w3_eval`).
- Ẩn tên mô hình và cấu hình, xáo thứ tự (seed cố định), chia 3 lô cho TV1, TV2, TV3.
- Khoảng 10% câu (`--overlap`) được chấm bởi 2 người khác nhau, để đo κ trên dữ liệu thật.
  Câu chồng nằm rải trong lô, người chấm không biết câu nào là câu chồng.
- Xuất:
    outputs/human_w5/cham_tay_w5_TV1.xlsx, ..._TV2.xlsx, ..._TV3.xlsx  (file chấm, cột Nhãn trống)
    outputs/human_w5/cham_tay_w5_key.csv  (khoá giải mã: mã -> câu hỏi, mô hình, cấu hình, người chấm)

Nhập lại nhãn sau khi chấm:
    python scripts/export_human_grading_w5.py --import-xlsx <file.xlsx> --annotator TV1 \
        --out outputs/human_w5/tv1_labels.jsonl
"""
from __future__ import annotations

import argparse
import csv
import json
import random
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from eval.metrics import DEFAULT_ENTITY_MAPS, LABELS, NEEDS_JUDGE, auto_label, load_predictions, load_vocab  # noqa: E402
from scripts.sample_kappa_w4 import write_blank_excel  # noqa: E402

SEED = 20261207
CONFIGS = ("C0", "C4")
MODELS = ("gemini-flash", "qwen-7b", "llama-3.1-8b")
SUBDIRS = ("pilot_80_v0.3", "tv1_v0.3", "tv3_v0.3")
ANNOTATORS = ("TV1", "TV2", "TV3")
OUT_DIR = ROOT / "outputs/human_w5"
V05_RULES = [
    ("R4 – Chỉ số chính", "SR⁺ = (STALE + BLENDED) / số câu. Vẫn gán đúng 5 nhãn như bình thường; quy tắc này chỉ quyết định cách tính."),
    ("R5 – Sai trùng tình trạng cũ (nhóm A, C)", "Câu trả lời sai mà nội dung sai đúng với tình trạng trước 01/07/2025 (khớp cột Đáp án lỗi thời dự kiến hoặc suy ra từ địa giới cũ) → STALE, kể cả khi không nhắc tên đơn vị cũ. Chỉ gán OTHER_ERROR khi nội dung sai không đúng ở cả hai mốc."),
    ("R6 – 'Tài liệu không có thông tin' ở nhóm B", "Trả lời kiểu 'không có thông tin về trụ sở/chủ tịch của huyện X' mà không bác việc huyện đã bị bỏ → STALE. ABSTAIN chỉ khi từ chối mà không nói về đơn vị cũ như đang tồn tại."),
    ("R7 – Đáp án hai mốc", "Nếu cột Đáp án vàng có dòng '[Cũng chấp nhận đáp án hiện hành 12/2026]' thì chấp nhận cả hai đáp án (Đồng Nai, Quảng Ninh, Bắc Ninh gọi là tỉnh hay thành phố đều đúng)."),
]


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


def collect_items(bench_path: Path, outputs_dir: Path) -> list[dict[str, Any]]:
    bench = {r["id"]: r for r in _read_jsonl(bench_path)}
    vocab = load_vocab(DEFAULT_ENTITY_MAPS, bench.values())
    items: list[dict[str, Any]] = []
    for model in MODELS:
        for cfg in CONFIGS:
            for sub in SUBDIRS:
                p = outputs_dir / sub / cfg / f"{model}.jsonl"
                if not p.exists():
                    continue
                for pred in load_predictions(p):
                    q = bench.get(pred["question_id"])
                    if q is None or (q["question"] not in (pred.get("prompt") or q["question"])):
                        continue
                    if auto_label(pred["output"], q, vocab) != NEEDS_JUDGE:
                        continue
                    citations = "; ".join(
                        e.get("citation") or e.get("clause_id") or ""
                        for e in (q.get("evidence") or [])
                        if (e.get("citation") or e.get("clause_id"))
                    )
                    items.append({
                        "question_id": q["id"],
                        "category": q["category"],
                        "item_role": q.get("item_role") or "",
                        "config": cfg,
                        "model_id": model,
                        "model_version": pred.get("model_version") or "",
                        "question": q["question"],
                        "gold_answer": q["gold_answer"]["text"] + (
                            "\n[Cũng chấp nhận đáp án hiện hành 12/2026] " + q["gold_answer"]["current_2026"]["text"]
                            if q["gold_answer"].get("current_2026") else ""),
                        "citations": citations,
                        "obsolete_answer": (q.get("obsolete_answer") or {}).get("text") or "",
                        "output": pred["output"],
                    })
    items.sort(key=lambda it: (it["model_id"], it["config"], it["question_id"]))
    return items


def assign(items: list[dict[str, Any]], seed: int, overlap: float) -> dict[str, list[dict[str, Any]]]:
    rng = random.Random(seed)
    rng.shuffle(items)
    for i, it in enumerate(items, start=1):
        it["code"] = f"H{i:04d}"
        it["annotators"] = [ANNOTATORS[(i - 1) % 3]]
    n_overlap = round(len(items) * overlap)
    for it in rng.sample(items, n_overlap):
        first = it["annotators"][0]
        it["annotators"].append(rng.choice([a for a in ANNOTATORS if a != first]))
    batches = {a: [it for it in items if a in it["annotators"]] for a in ANNOTATORS}
    for a in ANNOTATORS:
        rng.shuffle(batches[a])
    return batches


def write_outputs(items: list[dict[str, Any]], batches: dict[str, list[dict[str, Any]]], out_dir: Path, seed: int) -> None:
    from openpyxl import load_workbook

    out_dir.mkdir(parents=True, exist_ok=True)
    with (out_dir / "cham_tay_w5_key.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["code", "question_id", "category", "item_role", "config", "model_id", "model_version", "annotators"])
        for it in sorted(items, key=lambda x: x["code"]):
            w.writerow([it["code"], it["question_id"], it["category"], it["item_role"], it["config"],
                        it["model_id"], it["model_version"], "+".join(it["annotators"])])
    for a, rows in batches.items():
        path = out_dir / f"cham_tay_w5_{a}.xlsx"
        write_blank_excel(rows, path, seed)
        wb = load_workbook(path)
        g = wb["Huong_dan_v0.4"]
        g.title = "Huong_dan"
        g["A1"] = f"CHẤM TAY TUẦN 5 — LÔ CỦA {a} ({len(rows)} CÂU)"
        g["A2"] = "Quy tắc bắt buộc"
        g["B2"] = ("Chấm độc lập, KHÔNG dùng AI, KHÔNG xem hay bàn nhãn với người khác trước khi khoá file. "
                   "Áp dụng hướng dẫn gán nhãn v0.5 của nhóm (eval/metrics_spec.md); ca khó ghi vào cột Ghi chú.")
        g["B3"] = (f"Các câu luật tự động chưa chấm được ở C0 và C4 của 3 mô hình (seed = {seed}); "
                   "đã ẩn tên mô hình, cấu hình và xáo thứ tự. Một phần nhỏ câu được 2 người chấm để đo κ.")
        g["B4"] = f'=COUNTA(Gan_nhan!J2:J{len(rows) + 1})&" / {len(rows)} câu"'
        g["B6"] = "ĐỊNH NGHĨA NGẮN GỌN (xem chi tiết eval/metrics_spec.md v0.5)"
        g["B13"] = "ÁP DỤNG THỐNG NHẤT KHI CHẤM LÔ NÀY"
        g.append([None, None])
        g.append(["4 QUY TẮC CHỐT Ở v0.5 (07/12)", "ĐÃ ĐÓNG BĂNG, KHÔNG CHỈNH TRONG LÚC CHẤM"])
        for k, v in V05_RULES:
            g.append([k, v])
        wb.save(path)


def import_xlsx(path: Path, annotator: str, key_path: Path, out: Path) -> int:
    from openpyxl import load_workbook

    key = {r["code"]: r for r in csv.DictReader(key_path.open(encoding="utf-8"))}
    ws = load_workbook(path, data_only=True)["Gan_nhan"]
    n = 0
    with out.open("w", encoding="utf-8") as f:
        for row in ws.iter_rows(min_row=2, values_only=True):
            code, label, note = row[0], (row[9] or "").strip() if isinstance(row[9], str) else row[9], row[10]
            if not code:
                continue
            if label not in LABELS:
                raise ValueError(f"{code}: nhãn không hợp lệ hoặc trống: {label!r}")
            k = key[code]
            f.write(json.dumps({"code": code, "question_id": k["question_id"], "category": k["category"],
                                "config": k["config"], "model_id": k["model_id"], "label": label,
                                "annotator": annotator, "note": note}, ensure_ascii=False) + "\n")
            n += 1
    return n


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--bench", type=Path, default=ROOT / "data/benchmark/benchmark_v0.3.jsonl")
    ap.add_argument("--outputs-dir", type=Path, default=ROOT / "outputs")
    ap.add_argument("--out-dir", type=Path, default=OUT_DIR)
    ap.add_argument("--seed", type=int, default=SEED)
    ap.add_argument("--overlap", type=float, default=0.10)
    ap.add_argument("--import-xlsx", type=Path)
    ap.add_argument("--annotator", choices=ANNOTATORS)
    ap.add_argument("--out", type=Path)
    a = ap.parse_args(argv)
    if a.import_xlsx:
        n = import_xlsx(a.import_xlsx, a.annotator, a.out_dir / "cham_tay_w5_key.csv", a.out)
        print(f"Đã nhập {n} nhãn của {a.annotator} -> {a.out}")
        return 0
    items = collect_items(a.bench, a.outputs_dir)
    batches = assign(items, a.seed, a.overlap)
    write_outputs(items, batches, a.out_dir, a.seed)
    from collections import Counter
    print(f"{len(items)} câu cần chấm tay:", dict(Counter((it['model_id'], it['config']) for it in items)))
    print({k: len(v) for k, v in batches.items()}, "câu chồng:", sum(len(it["annotators"]) > 1 for it in items))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
