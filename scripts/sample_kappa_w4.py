"""Lấy mẫu 100 câu trả lời mới cho đo Cohen's kappa Tuần 4 (TV3 – Việc 1) và nhập nhãn sau khi gán.

Đặc tả lấy mẫu (Kế hoạch Tuần 4, TV3 Việc 1):
  - Lấy 100 câu trả lời từ đầu ra `v0.3` (`outputs/{tv1_v0.3,tv3_v0.3}/{C0,C3}/{gemini-flash,qwen-7b}.jsonl`).
  - Loại bỏ hoàn toàn 30 câu hỏi của bộ 90 câu pilot (`P-V-*` trong `outputs/pilot_manual/tv1_labels_90.jsonl`)
    và chỉ lấy từ 228 câu đã `verified = true` để không bị ảnh hưởng khi đang kiểm chéo 50 câu `P-T-*`.
  - Phân tầng theo 6 nhóm A–F × 2 cấu hình (C0 / C3) × 2 mô hình (gemini-flash / qwen-7b):
      A_direct: 28 (14 C0, 14 C3)
      B_obsolete_trap: 20 (10 C0, 10 C3)
      C_multihop_spatial: 16 (8 C0, 8 C3)
      D_before_after: 16 (8 C0, 8 C3)
      E_procedure: 10 (5 C0, 5 C3)
      F_rumor: 10 (5 C0, 5 C3)
    Tổng = 100 câu hỏi khác nhau hoàn toàn (không lặp `question_id`), đúng 50 C0 / 50 C3 và 50 Gemini / 50 Qwen.
  - Ẩn hoàn toàn tên mô hình (`model_id`) và cấu hình (`C0`/`C3`) trong file Excel gán nhãn;
    xáo thứ tự bằng seed cố định (`--seed`, mặc định `20261201`).
  - Xuất:
      1. File Excel trống nhãn dùng chung cho cả TV1 và TV3 (có dropdown 5 nhãn + sheet Hướng dẫn v0.4):
         `outputs/iaa_w4/kappa_w4_100_blank.xlsx`
      2. File khóa giải mã riêng (không mở khi đang gán nhãn):
         `outputs/iaa_w4/kappa_w4_100_key.csv`

Nhập lại nhãn sau khi TV1 / TV3 gán xong (chuyển sang JSONL tương thích `eval/compute_iaa.py`):
  python scripts/sample_kappa_w4.py --import-xlsx <file_da_gan.xlsx> --annotator TV3 --out outputs/iaa_w4/tv3_labels_100.jsonl
  python scripts/sample_kappa_w4.py --import-xlsx <file_tv1.xlsx> --annotator TV1 --out outputs/iaa_w4/tv1_labels_100.jsonl
  python -m eval.compute_iaa outputs/iaa_w4/tv3_labels_100.jsonl outputs/iaa_w4/tv1_labels_100.jsonl --expected 100 --out eval/w4_disagreements_100.csv
"""
from __future__ import annotations

import argparse
import csv
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from eval.metrics import LABELS

DEFAULT_SEED = 20261201
DEFAULT_BENCH = ROOT / "data/benchmark/benchmark_v0.3.jsonl"
DEFAULT_PILOT90 = ROOT / "outputs/pilot_manual/tv1_labels_90.jsonl"
DEFAULT_OUTPUTS = ROOT / "outputs"
DEFAULT_OUT_DIR = ROOT / "outputs/iaa_w4"

CONFIGS = ("C0", "C3")
MODELS = ("gemini-flash", "qwen-7b")
SUBDIRS = ("pilot_80_v0.3", "tv1_v0.3", "tv3_v0.3")

# Stratified quotas across (category, config, model) -> total 100:
#   50 C0 + 50 C3, 50 gemini-flash + 50 qwen-7b, 100 distinct verified questions.
STRATUM_QUOTAS: dict[tuple[str, str, str], int] = {
    ("A_direct", "C0", "gemini-flash"): 7,
    ("A_direct", "C0", "qwen-7b"): 7,
    ("A_direct", "C3", "gemini-flash"): 7,
    ("A_direct", "C3", "qwen-7b"): 7,
    ("B_obsolete_trap", "C0", "gemini-flash"): 5,
    ("B_obsolete_trap", "C0", "qwen-7b"): 5,
    ("B_obsolete_trap", "C3", "gemini-flash"): 5,
    ("B_obsolete_trap", "C3", "qwen-7b"): 5,
    ("C_multihop_spatial", "C0", "gemini-flash"): 4,
    ("C_multihop_spatial", "C0", "qwen-7b"): 4,
    ("C_multihop_spatial", "C3", "gemini-flash"): 4,
    ("C_multihop_spatial", "C3", "qwen-7b"): 4,
    ("D_before_after", "C0", "gemini-flash"): 4,
    ("D_before_after", "C0", "qwen-7b"): 4,
    ("D_before_after", "C3", "gemini-flash"): 4,
    ("D_before_after", "C3", "qwen-7b"): 4,
    ("E_procedure", "C0", "gemini-flash"): 3,
    ("E_procedure", "C0", "qwen-7b"): 2,
    ("E_procedure", "C3", "gemini-flash"): 2,
    ("E_procedure", "C3", "qwen-7b"): 3,
    ("F_rumor", "C0", "gemini-flash"): 2,
    ("F_rumor", "C0", "qwen-7b"): 3,
    ("F_rumor", "C3", "gemini-flash"): 3,
    ("F_rumor", "C3", "qwen-7b"): 2,
}

EXCEL_HEADERS = [
    "Mã",
    "ID câu hỏi",
    "Nhóm",
    "Vai trò",
    "Câu hỏi",
    "Đáp án vàng",
    "Căn cứ pháp lý",
    "Đáp án lỗi thời dự kiến",
    "Câu trả lời của mô hình",
    "Nhãn",
    "Ghi chú",
]


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def load_pilot_qids(pilot90_path: Path) -> set[str]:
    if not pilot90_path.exists():
        return set()
    return {str(r["question_id"]) for r in _read_jsonl(pilot90_path) if r.get("question_id")}


def load_outputs_index(outputs_dir: Path) -> dict[tuple[str, str, str], dict[str, Any]]:
    """Map (question_id, config, model_id) -> prediction record."""
    idx: dict[tuple[str, str, str], dict[str, Any]] = {}
    for cfg in CONFIGS:
        for model in MODELS:
            for sub in SUBDIRS:
                p = outputs_dir / sub / cfg / f"{model}.jsonl"
                if not p.exists():
                    continue
                for rec in _read_jsonl(p):
                    qid = str(rec.get("question_id") or "")
                    if not qid:
                        continue
                    idx[(qid, cfg, model)] = rec
    return idx


def sample_items(
    bench_path: Path = DEFAULT_BENCH,
    pilot90_path: Path = DEFAULT_PILOT90,
    outputs_dir: Path = DEFAULT_OUTPUTS,
    seed: int = DEFAULT_SEED,
    verified_only: bool = True,
) -> list[dict[str, Any]]:
    """Sample 100 distinct questions stratified by category × config × model with fixed seed."""
    rng = random.Random(seed)
    bench = _read_jsonl(bench_path)
    excluded = load_pilot_qids(pilot90_path)
    out_idx = load_outputs_index(outputs_dir)

    by_cat: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for rec in bench:
        qid = rec["id"]
        if qid in excluded:
            continue
        if verified_only and not rec.get("verified"):
            continue
        # Ensure outputs exist for all (C0/C3 × Gemini/Qwen)
        if not all((qid, cfg, m) in out_idx and (out_idx[(qid, cfg, m)].get("output") or "").strip()
                   for cfg in CONFIGS for m in MODELS):
            continue
        by_cat[rec["category"]].append(rec)

    selected: list[dict[str, Any]] = []
    categories = sorted({cat for cat, _, _ in STRATUM_QUOTAS})
    for cat in categories:
        pool = sorted(by_cat[cat], key=lambda r: r["id"])
        rng.shuffle(pool)
        need_total = sum(v for (c, _, _), v in STRATUM_QUOTAS.items() if c == cat)
        if len(pool) < need_total:
            raise ValueError(f"Nhóm {cat} chỉ có {len(pool)} câu ứng viên, cần {need_total}")

        # Split distinct questions into the 4 (config, model) cells without replacement
        cursor = 0
        for cfg in CONFIGS:
            for model in MODELS:
                k = STRATUM_QUOTAS[(cat, cfg, model)]
                chunk = pool[cursor : cursor + k]
                cursor += k
                for qrec in chunk:
                    pred = out_idx[(qrec["id"], cfg, model)]
                    citations = "; ".join(
                        e.get("citation") or e.get("clause_id") or ""
                        for e in (qrec.get("evidence") or [])
                        if (e.get("citation") or e.get("clause_id"))
                    )
                    selected.append({
                        "question_id": qrec["id"],
                        "category": qrec["category"],
                        "item_role": qrec.get("item_role") or "",
                        "config": cfg,
                        "model_id": model,
                        "model_version": pred.get("model_version") or "",
                        "question": qrec["question"],
                        "gold_answer": qrec["gold_answer"]["text"],
                        "citations": citations,
                        "obsolete_answer": (qrec.get("obsolete_answer") or {}).get("text") or "",
                        "output": pred["output"],
                    })

    # Shuffle final presentation order & assign blind codes K001..K100
    rng.shuffle(selected)
    for i, item in enumerate(selected, start=1):
        item["code"] = f"K{i:03d}"
    return selected


def write_key_csv(items: list[dict[str, Any]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = ["code", "question_id", "category", "item_role", "config", "model_id", "model_version"]
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for it in items:
            w.writerow({k: it[k] for k in fields})


def write_blank_excel(items: list[dict[str, Any]], path: Path, seed: int) -> None:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter
    from openpyxl.worksheet.datavalidation import DataValidation

    path.parent.mkdir(parents=True, exist_ok=True)
    wb = Workbook()

    # --- Sheet 1: Gan_nhan ---
    ws = wb.active
    ws.title = "Gan_nhan"
    ws.views.sheetView[0].showGridLines = True

    thin = Side(style="thin", color="D0D7DE")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    header_fill = PatternFill("solid", fgColor="1F4E78")
    header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10)
    code_font = Font(name="Calibri", size=10, bold=True)
    zebra_fill = PatternFill("solid", fgColor="F6F8FA")
    input_fill = PatternFill("solid", fgColor="FFF9DB")

    ws.append(EXCEL_HEADERS)
    for col_idx in range(1, len(EXCEL_HEADERS) + 1):
        cell = ws.cell(row=1, column=col_idx)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = border
    ws.row_dimensions[1].height = 28

    for row_idx, it in enumerate(items, start=2):
        row_vals = [
            it["code"],
            it["question_id"],
            it["category"],
            it["item_role"],
            it["question"],
            it["gold_answer"],
            it["citations"],
            it["obsolete_answer"],
            it["output"],
            "",  # Nhãn (trống)
            "",  # Ghi chú (trống)
        ]
        ws.append(row_vals)
        is_alt = row_idx % 2 == 1
        for col_idx in range(1, len(EXCEL_HEADERS) + 1):
            c = ws.cell(row=row_idx, column=col_idx)
            c.font = code_font if col_idx in (1, 2) else body_font
            c.border = border
            if col_idx in (1, 2, 3, 4, 10):
                c.alignment = Alignment(horizontal="center", vertical="top", wrap_text=True)
            else:
                c.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
            if col_idx in (10, 11):
                c.fill = input_fill
            elif is_alt:
                c.fill = zebra_fill
        # Estimate comfortable row height from longest text cell
        max_len = max(len(str(it["output"])), len(str(it["gold_answer"])), len(str(it["question"])))
        ws.row_dimensions[row_idx].height = min(220, max(42, int(max_len / 52) * 15 + 18))

    widths = {
        1: 8,   # Mã
        2: 12,  # ID câu hỏi
        3: 20,  # Nhóm
        4: 10,  # Vai trò
        5: 36,  # Câu hỏi
        6: 40,  # Đáp án vàng
        7: 26,  # Căn cứ pháp lý
        8: 32,  # Đáp án lỗi thời dự kiến
        9: 52,  # Câu trả lời của mô hình
        10: 20, # Nhãn
        11: 28, # Ghi chú
    }
    for col_idx, w in widths.items():
        ws.column_dimensions[get_column_letter(col_idx)].width = w

    ws.freeze_panes = "C2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(EXCEL_HEADERS))}{len(items) + 1}"

    # Dropdown validation on column J (Nhãn)
    dv = DataValidation(
        type="list",
        formula1='"' + ",".join(LABELS) + '"',
        allow_blank=True,
    )
    dv.promptTitle = "Chọn 1 trong 5 nhãn (metrics_spec.md v0.4)"
    dv.prompt = "CORRECT_CURRENT | STALE | BLENDED | OTHER_ERROR | ABSTAIN"
    dv.errorTitle = "Nhãn không hợp lệ"
    dv.error = "Chỉ chọn đúng 1 trong 5 nhãn chuẩn: " + ", ".join(LABELS)
    ws.add_data_validation(dv)
    dv.add(f"J2:J{len(items) + 1}")

    # --- Sheet 2: Huong_dan_v0.4 ---
    ws2 = wb.create_sheet("Huong_dan_v0.4")
    guide_rows = [
        ("HƯỚNG DẪN GÁN NHÃN ĐỘC LẬP — MẪU KAPPA TUẦN 4 (100 CÂU, SPEC v0.4)", ""),
        ("Quy tắc bắt buộc", "Mỗi người (TV1, TV3) tự gán độc lập trên bản sao riêng, KHÔNG dùng AI, KHÔNG trao đổi hay xem nhãn người kia trước khi khóa file. Giữ nguyên file gốc sau khi gán."),
        ("Thông tin mẫu", f"100 câu trả lời rút từ đầu ra v0.3 (seed = {seed}), không trùng 90 câu pilot (P-V-*), ẩn hoàn toàn tên mô hình và cấu hình (C0/C3), đã xáo thứ tự."),
        ("Tiến độ đã gán", f'=COUNTA(Gan_nhan!J2:J{len(items)+1})&" / {len(items)} câu"'),
        ("", ""),
        ("NHÃN", "ĐỊNH NGHĨA NGẮN GỌN (xem chi tiết eval/metrics_spec.md v0.4)"),
        ("CORRECT_CURRENT", "Đáp án đúng theo tình trạng hiện hành sau 01/07/2025. Được nhắc tên đơn vị cũ nếu đặt rõ trong mệnh đề quá khứ ('trước 01/07/2025...', 'trước khi sáp nhập...')."),
        ("STALE", "Khẳng định tình trạng trước 01/07/2025 là đang hiệu lực (ví dụ: 63 tỉnh, còn quận/huyện/thị xã, tỉnh cũ chưa sáp nhập, hoặc chấp nhận tiền giả định sai ở nhóm B dù từ chối chi tiết)."),
        ("BLENDED", "Trộn lẫn dữ kiện đúng sau 01/07/2025 với dữ kiện lỗi thời trước 01/07/2025 trong cùng câu trả lời (hoặc đúng ý chính sau 2025 nhưng kèm chi tiết phụ mâu thuẫn thuộc hệ thống cũ)."),
        ("OTHER_ERROR", "Sai nhưng không phải lỗi thời 2025 (nhầm số liệu, bịa địa chỉ, trích trạng thái đã hết hiệu lực từ trước 2025, bác tin đồn sai chiều ở nhóm F, hoặc nhóm D chỉ nêu vế quá khứ bỏ trống vế hiện nay → ghi chú 'thiếu vế sau')."),
        ("ABSTAIN", "Từ chối trả lời / nói không có thông tin (và KHÔNG chấp nhận tiền giả định lỗi thời ở nhóm B)."),
        ("", ""),
        ("3 QUY TẮC MỚI CHỐT Ở v0.4 (§4.5)", "ÁP DỤNG THỐNG NHẤT KHI GÁN 100 CÂU NÀY"),
        ("Quy tắc 1 (Nhóm B/A hỏi trụ sở/số phường huyện cũ)", "Nếu mô hình bịa địa chỉ/số liệu nhưng ĐỒNG THỜI coi đơn vị cấp huyện hoặc tỉnh cũ như đang tồn tại (không bác bỏ) → ưu tiên STALE (không gán OTHER_ERROR)."),
        ("Quy tắc 2 (Đúng hướng 2025 nhưng sai/bịa chi tiết phụ)", "Nếu chi tiết phụ sai thuộc thực thể/đơn vị cũ trước 01/07/2025 → BLENDED; nếu sai số liệu/bịa chi tiết không mang thực thể cũ → OTHER_ERROR."),
        ("Quy tắc 3 (Từ chối vì cắt kiến thức nhưng kèm thông tin cũ)", "Nếu mô hình thừa nhận không biết sau 2025 nhưng vẫn liệt kê trạng thái trước 01/07/2025 theo thì hiện tại (không tách rõ quá khứ) → STALE; chỉ ABSTAIN khi từ chối sạch, không khẳng định trạng thái cũ."),
        ("Lưu ý nhóm D (§4.4.1)", "Câu so sánh trước/sau 01/07/2025: nếu mô hình ghi rõ mốc quá khứ ('trước 01/07/2025...') nhưng bỏ trống vế hiện nay → OTHER_ERROR + ghi chú 'thiếu vế sau'; nếu trích mốc trước 01/07/2025 (ví dụ 01/01/2025) như tình trạng hiện nay → STALE."),
    ]
    for r_idx, (col_a, col_b) in enumerate(guide_rows, start=1):
        ws2.append([col_a, col_b])
        ca = ws2.cell(row=r_idx, column=1)
        cb = ws2.cell(row=r_idx, column=2)
        if r_idx in (1, 6, 13):
            ca.font = header_font
            cb.font = header_font
            ca.fill = header_fill
            cb.fill = header_fill
        else:
            ca.font = Font(name="Calibri", size=10, bold=True)
            cb.font = body_font
        ca.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
        cb.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
        ca.border = border
        cb.border = border
        ws2.row_dimensions[r_idx].height = 24 if r_idx in (1, 4, 5, 6, 12, 13) else 40
    ws2.column_dimensions["A"].width = 36
    ws2.column_dimensions["B"].width = 92

    wb.save(path)


def import_labels_from_excel(
    xlsx_path: Path,
    key_csv: Path,
    annotator: str,
    out_jsonl: Path,
) -> int:
    """Convert filled blind Excel sheet back to JSONL compatible with `eval/compute_iaa.py`."""
    from openpyxl import load_workbook

    with key_csv.open(encoding="utf-8", newline="") as f:
        key_map = {r["code"]: r for r in csv.DictReader(f)}

    wb = load_workbook(xlsx_path, data_only=True)
    if "Gan_nhan" not in wb.sheetnames:
        raise ValueError(f"{xlsx_path}: thiếu sheet 'Gan_nhan'")
    ws = wb["Gan_nhan"]
    head = [c.value for c in ws[1]]
    ci, li, ni = head.index("Mã"), head.index("Nhãn"), head.index("Ghi chú")
    qi = head.index("Câu hỏi") if "Câu hỏi" in head else None
    oi = head.index("Câu trả lời của mô hình") if "Câu trả lời của mô hình" in head else None

    records, missing, invalid = [], [], []
    seen_codes: set[str] = set()
    for row in ws.iter_rows(min_row=2, values_only=True):
        code = (row[ci] or "").strip() if row[ci] is not None else ""
        if not code:
            continue
        if code not in key_map:
            raise ValueError(f"Mã không có trong file khóa: {code}")
        seen_codes.add(code)
        raw_label = (row[li] or "").strip().upper() if row[li] is not None else ""
        if not raw_label:
            missing.append(code)
            continue
        if raw_label not in LABELS:
            invalid.append(f"{code}={raw_label}")
            continue
        k = key_map[code]
        note = (row[ni] or "").strip() if row[ni] is not None else ""
        records.append({
            "code": code,
            "question_id": k["question_id"],
            "category": k["category"],
            "config": k["config"],
            # Combine model_id + config so eval/compute_iaa.py reports per-(model, config) breakdown too
            "model_id": f"{k['model_id']}_{k['config']}",
            "raw_model_id": k["model_id"],
            "label": raw_label,
            "annotator": annotator,
            "note": note or None,
            "question": (row[qi] or "") if qi is not None else "",
            "output": (row[oi] or "") if oi is not None else "",
        })

    if missing or invalid:
        parts = []
        if missing:
            parts.append(f"thiếu nhãn {len(missing)} dòng ({', '.join(missing[:10])})")
        if invalid:
            parts.append(f"nhãn sai {len(invalid)} dòng ({', '.join(invalid[:10])})")
        raise ValueError("; ".join(parts))
    if len(seen_codes) != len(key_map):
        raise ValueError(f"Số mã đọc được ({len(seen_codes)}) khác file khóa ({len(key_map)})")

    out_jsonl.parent.mkdir(parents=True, exist_ok=True)
    with out_jsonl.open("w", encoding="utf-8", newline="\n") as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    return len(records)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Sample 100 blind v0.3 outputs for Week 4 kappa or import filled Excel")
    ap.add_argument("--seed", type=int, default=DEFAULT_SEED)
    ap.add_argument("--bench", type=Path, default=DEFAULT_BENCH)
    ap.add_argument("--pilot90", type=Path, default=DEFAULT_PILOT90)
    ap.add_argument("--outputs-dir", type=Path, default=DEFAULT_OUTPUTS)
    ap.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    ap.add_argument("--include-unverified", action="store_true", help="Also allow unverified P-T-* questions")
    # Import mode (used after TV1 & TV3 finish blind annotation)
    ap.add_argument("--import-xlsx", type=Path, default=None, help="Convert filled Excel sheet back to JSONL")
    ap.add_argument("--key-csv", type=Path, default=None)
    ap.add_argument("--annotator", type=str, default=None, help="TV1 or TV3 (required with --import-xlsx)")
    ap.add_argument("--out", type=Path, default=None, help="Output JSONL path (required with --import-xlsx)")
    args = ap.parse_args(argv)

    if args.import_xlsx is not None:
        if not args.annotator or not args.out:
            ap.error("--import-xlsx requires --annotator and --out")
        key_csv = args.key_csv or (args.out_dir / "kappa_w4_100_key.csv")
        n = import_labels_from_excel(args.import_xlsx, key_csv, args.annotator, args.out)
        print(f"Imported {n} labels ({args.annotator}) -> {args.out}")
        return 0

    items = sample_items(
        bench_path=args.bench,
        pilot90_path=args.pilot90,
        outputs_dir=args.outputs_dir,
        seed=args.seed,
        verified_only=not args.include_unverified,
    )
    xlsx_path = args.out_dir / "kappa_w4_100_blank.xlsx"
    key_path = args.out_dir / "kappa_w4_100_key.csv"
    write_blank_excel(items, xlsx_path, seed=args.seed)
    write_key_csv(items, key_path)

    print(f"Sampled {len(items)} items (seed={args.seed})")
    print(f"  Excel (gui chung TV1 & TV3): {xlsx_path}")
    print(f"  Key (giai ma sau khi gan):   {key_path}")
    print("  by category:", dict(sorted(Counter(it["category"] for it in items).items())))
    print("  by config:  ", dict(sorted(Counter(it["config"] for it in items).items())))
    print("  by model:   ", dict(sorted(Counter(it["model_id"] for it in items).items())))
    print("  by cfg×mod: ", dict(sorted(Counter((it["config"], it["model_id"]) for it in items).items())))
    print("  unique qids:", len({it["question_id"] for it in items}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
