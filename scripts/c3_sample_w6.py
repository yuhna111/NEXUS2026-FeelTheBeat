"""Tuần 6: chấm tay mù một mẫu nhỏ C3 để kiểm tra giám khảo LLM (Claude Haiku 5.5, Mistral-Nemo).

Lý do: C2/C3 chỉ có nhãn giám khảo (Phụ lục A). Giám khảo Haiku được chọn sau khi đã thấy κ trên C0/C4,
nên cần một mẫu C3 chưa từng dùng để so sánh. Đây là kết quả phụ, không đổi số chính của báo cáo.

- Lấy câu NEEDS_JUDGE ở C3 của 3 mô hình (bộ benchmark_v0.3, 308 câu), cùng cách lọc với
  `scripts/export_human_grading_w5.py`.
- Chọn ngẫu nhiên 20 câu mỗi mô hình (seed cố định, chọn trước khi xem nhãn giám khảo), tổng 60 câu.
- Ẩn mô hình, cấu hình, xáo thứ tự, chia đều 3 lô 20 câu cho TV1, TV2, TV3 (mỗi lô trộn cả 3 mô hình).
- Xuất:
    outputs/human_w6_c3/cham_tay_c3_TV1.xlsx, ..._TV2.xlsx, ..._TV3.xlsx  (cột Nhãn trống)
    outputs/human_w6_c3/cham_tay_c3_key.csv  (khoá giải mã, không gửi cho người chấm)

Sau khi chấm:
    python scripts/c3_sample_w6.py --import-xlsx <file.xlsx> --annotator TV1   # -> labels/TV1.jsonl
    python scripts/c3_sample_w6.py --compare      # κ người–giám khảo, SR⁺ trên mẫu -> results/judge_w5/c3_check_w6.md
"""
from __future__ import annotations

import argparse
import csv
import json
import random
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import scripts.export_human_grading_w5 as w5  # noqa: E402
from eval.metrics import LABELS  # noqa: E402

SEED = 20261214
PER_MODEL = 20
OUT_DIR = ROOT / "outputs/human_w6_c3"
JUDGES = {"claude-haiku-5-5": ROOT / "results/judge_w5/claude-haiku-5-5",
          "mistral-nemo-12b": ROOT / "results/judge_w5/mistral-nemo-12b"}
SR_PLUS = {"STALE", "BLENDED"}


def sample_items(bench: Path, outputs_dir: Path, seed: int = SEED, per_model: int = PER_MODEL) -> list[dict]:
    w5.CONFIGS = ("C3",)
    items = w5.collect_items(bench, outputs_dir)
    rng = random.Random(seed)
    picked: list[dict] = []
    for m in w5.MODELS:
        pool = sorted((it for it in items if it["model_id"] == m), key=lambda it: it["question_id"])
        picked += rng.sample(pool, min(per_model, len(pool)))
    rng.shuffle(picked)
    for i, it in enumerate(picked, start=1):
        it["code"] = f"C{i:03d}"
        it["annotators"] = [w5.ANNOTATORS[(i - 1) % 3]]
    return picked


def write_outputs(items: list[dict], out_dir: Path, seed: int) -> None:
    from openpyxl import load_workbook

    out_dir.mkdir(parents=True, exist_ok=True)
    with (out_dir / "cham_tay_c3_key.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["code", "question_id", "category", "item_role", "config", "model_id", "model_version", "annotators"])
        for it in items:
            w.writerow([it["code"], it["question_id"], it["category"], it["item_role"], it["config"],
                        it["model_id"], it["model_version"], "+".join(it["annotators"])])
    for a in w5.ANNOTATORS:
        rows = [it for it in items if a in it["annotators"]]
        path = out_dir / f"cham_tay_c3_{a}.xlsx"
        w5.write_blank_excel(rows, path, seed)
        wb = load_workbook(path)
        g = wb["Huong_dan_v0.4"]
        g.title = "Huong_dan"
        g["A1"] = f"CHẤM TAY MẪU C3 TUẦN 6 — LÔ CỦA {a} ({len(rows)} CÂU)"
        g["A2"] = "Quy tắc bắt buộc"
        g["B2"] = ("Chấm độc lập, KHÔNG dùng AI, KHÔNG xem nhãn giám khảo, KHÔNG bàn nhãn với người khác trước khi khoá file. "
                   "Áp dụng hướng dẫn v0.5 (eval/metrics_spec.md), giống hệt đợt chấm tuần 5; ca khó ghi vào cột Ghi chú.")
        g["B3"] = (f"Mẫu ngẫu nhiên câu luật chưa chấm được ở một cấu hình RAG (seed = {seed}); "
                   "đã ẩn tên mô hình, cấu hình và xáo thứ tự.")
        g["B4"] = f'=COUNTA(Gan_nhan!J2:J{len(rows) + 1})&" / {len(rows)} câu"'
        g["B6"] = "ĐỊNH NGHĨA NGẮN GỌN (xem chi tiết eval/metrics_spec.md v0.5)"
        g["B13"] = "ÁP DỤNG THỐNG NHẤT KHI CHẤM LÔ NÀY"
        g.append([None, None])
        g.append(["4 QUY TẮC CHỐT Ở v0.5 (07/12)", "ĐÃ ĐÓNG BĂNG, KHÔNG CHỈNH TRONG LÚC CHẤM"])
        for k, v in w5.V05_RULES:
            g.append([k, v])
        wb.save(path)


def _jsonl(p: Path) -> list[dict]:
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


def kappa(a: list[str], b: list[str]) -> float:
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    pe = sum((a.count(l) / n) * (b.count(l) / n) for l in set(a) | set(b))
    return float("nan") if pe == 1 else (po - pe) / (1 - pe)


def boot_ci(a: list[str], b: list[str], seed: int = 0, n: int = 1000) -> tuple[float, float]:
    rng = random.Random(seed)
    vals = []
    for _ in range(n):
        idx = [rng.randrange(len(a)) for _ in a]
        k = kappa([a[i] for i in idx], [b[i] for i in idx])
        if k == k:
            vals.append(k)
    vals.sort()
    return vals[int(0.025 * len(vals))], vals[int(0.975 * len(vals)) - 1]


def judge_labels(root: Path) -> dict[tuple[str, str], str]:
    out = {}
    for p in root.glob("*/C3/*.jsonl"):
        for r in _jsonl(p):
            out[(r["question_id"], p.stem)] = r["label"]
    return out


def compare(out_dir: Path) -> str:
    key = {r["code"]: r for r in csv.DictReader((out_dir / "cham_tay_c3_key.csv").open(encoding="utf-8"))}
    human = {}
    for p in sorted((out_dir / "labels").glob("TV*.jsonl")):
        for r in _jsonl(p):
            human[r["code"]] = r["label"]
    lines = [f"# Kiểm tra giám khảo trên mẫu C3 chấm tay (tuần 6)\n",
             f"Mẫu: {len(key)} câu (seed {SEED}), đã chấm {len(human)}. Kết quả phụ, không đổi số chính của báo cáo.\n",
             "| Giám khảo | n | κ 5 nhãn [CI 95%] | κ SR⁺ [CI 95%] | SR⁺ người | SR⁺ giám khảo |", "|---|---|---|---|---|---|"]
    for name, root in JUDGES.items():
        J = judge_labels(root)
        codes = [c for c in key if c in human and (key[c]["question_id"], key[c]["model_id"]) in J]
        if not codes:
            continue
        h = [human[c] for c in codes]
        j = [J[(key[c]["question_id"], key[c]["model_id"])] for c in codes]
        hb = ["Y" if x in SR_PLUS else "N" for x in h]
        jb = ["Y" if x in SR_PLUS else "N" for x in j]
        k5, kb = kappa(h, j), kappa(hb, jb)
        c5, cb = boot_ci(h, j), boot_ci(hb, jb)
        lines.append(f"| {name} | {len(codes)} | {k5:.2f} [{c5[0]:.2f}–{c5[1]:.2f}] | {kb:.2f} [{cb[0]:.2f}–{cb[1]:.2f}] | "
                     f"{hb.count('Y')}/{len(codes)} | {jb.count('Y')}/{len(codes)} |")
    lines += ["\n## Ước lượng SR⁺ C3 hiệu chỉnh bằng nhãn người\n",
              "Câu luật đã quyết giữ nhãn luật; tỷ lệ lỗi thời trong nhóm NEEDS_JUDGE lấy từ mẫu chấm tay của mô hình đó "
              "(CI 95% bootstrap 2000 lần trên mẫu, seed 0).\n",
              "| Mô hình | n | lỗi thời do luật | NEEDS_JUDGE | mẫu người SR⁺ | SR⁺ C3 ước lượng [CI 95%] | SR⁺ C3 theo Haiku |",
              "|---|---|---|---|---|---|---|"]
    for m in w5.MODELS:
        rows = [r for p in JUDGES["claude-haiku-5-5"].glob(f"*/C3/{m}.jsonl") for r in _jsonl(p)]
        rule_stale = sum(r["label"] in SR_PLUS for r in rows if r.get("source") == "auto")
        nj = sum(r.get("source") == "llm_judge" for r in rows)
        hs = [human[c] in SR_PLUS for c in key if key[c]["model_id"] == m and c in human]
        if not hs or not rows:
            continue
        est = lambda x: (rule_stale + nj * sum(x) / len(x)) / len(rows)  # noqa: E731
        rng = random.Random(0)
        bs = sorted(est([rng.choice(hs) for _ in hs]) for _ in range(2000))
        hk = sum(r["label"] in SR_PLUS for r in rows) / len(rows)
        lines.append(f"| {m} | {len(rows)} | {rule_stale} | {nj} | {sum(hs)}/{len(hs)} | "
                     f"{est(hs):.1%} [{bs[50]:.1%}–{bs[1949]:.1%}] | {hk:.1%} |")
    lines.append("\nPhân bố nhãn người: " + ", ".join(f"{k} {v}" for k, v in Counter(human.values()).most_common()))
    lines.append("\nLưu ý: mẫu nhỏ (60 câu), CI rộng; chỉ dùng để kiểm tra hướng lệch của giám khảo ở C3.")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--bench", type=Path, default=ROOT / "data/benchmark/benchmark_v0.3.jsonl")
    ap.add_argument("--outputs-dir", type=Path, default=ROOT / "outputs")
    ap.add_argument("--out-dir", type=Path, default=OUT_DIR)
    ap.add_argument("--import-xlsx", type=Path)
    ap.add_argument("--annotator", choices=w5.ANNOTATORS)
    ap.add_argument("--compare", action="store_true")
    a = ap.parse_args(argv)
    if a.import_xlsx:
        (a.out_dir / "labels").mkdir(parents=True, exist_ok=True)
        out = a.out_dir / "labels" / f"{a.annotator}.jsonl"
        from openpyxl import load_workbook
        key = {r["code"]: r for r in csv.DictReader((a.out_dir / "cham_tay_c3_key.csv").open(encoding="utf-8"))}
        ws = load_workbook(a.import_xlsx, data_only=True)["Gan_nhan"]
        n = 0
        with out.open("w", encoding="utf-8") as f:
            for row in ws.iter_rows(min_row=2, values_only=True):
                code = row[0]
                if not code:
                    continue
                label = row[9].strip() if isinstance(row[9], str) else row[9]
                if label not in LABELS:
                    raise ValueError(f"{code}: nhãn không hợp lệ hoặc trống: {label!r}")
                k = key[code]
                f.write(json.dumps({"code": code, "question_id": k["question_id"], "config": k["config"],
                                    "model_id": k["model_id"], "label": label, "annotator": a.annotator,
                                    "note": row[10]}, ensure_ascii=False) + "\n")
                n += 1
        print(f"Đã nhập {n} nhãn của {a.annotator} -> {out}")
        return 0
    if a.compare:
        md = compare(a.out_dir)
        (ROOT / "results/judge_w5/c3_check_w6.md").write_text(md, encoding="utf-8")
        print(md)
        return 0
    items = sample_items(a.bench, a.outputs_dir)
    write_outputs(items, a.out_dir, SEED)
    print(f"{len(items)} câu:", dict(Counter(it["model_id"] for it in items)),
          {x: sum(x in it["annotators"] for it in items) for x in w5.ANNOTATORS})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
