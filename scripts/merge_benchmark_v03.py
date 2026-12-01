"""Đặt `verified = true` cho `tv1_v0.3.jsonl` (sau khi TV3 kiểm lại 15 câu sửa) và gộp `benchmark_v0.3.jsonl` (308 câu).

Quy tắc (phân công Tuần 3):
  - Chỉ đặt `verified = true` khi người thứ hai đã kiểm đối chiếu với văn bản gốc.
  - `tv1_v0.3.jsonl` (168 câu): TV1 soạn, TV3 kiểm chéo (`docs/tv3_review_tv1_v03.md`),
    TV1 sửa 15 câu (`docs/tv1_response_review_v03.md`), TV3 kiểm lại 28/11/2026 → đặt `verified = true`.
  - `tv3_v0.3.jsonl` (60 câu): TV3 soạn, TV1 kiểm chéo 28/11/2026 (`docs/tv1_review_tv3_v03.md`) và sửa
    5 câu (C-0001, C-0004, C-0012, F-0001, F-0002) trong `qgen/build_tv3_v03.py`; TV3 đã kiểm lại cả 5 câu
    sửa (28/11/2026) và xác nhận nguồn C-0012 → toàn bộ 60/60 câu `verified = true`.
  - `pilot_80_v0.3.jsonl` (80 câu):
      * 50 câu `P-T-*` (TV1 soạn): TV3 kiểm chéo 02/12/2026 (`docs/tv3_review_pilot_pt.md`) → 49/50 câu
        `verified = true`; riêng `P-T-D05` giữ `false` chờ TV1 sửa tên cơ quan chủ quản `sapnhap.bando.com.vn`.
      * 30 câu `P-V-*` (TV3 soạn): giữ nguyên cờ `verified` hiện có (chờ TV1 kiểm chéo `docs/tv1_review_pilot_pv.md`).

Chạy:
  python scripts/merge_benchmark_v03.py
"""
from __future__ import annotations

import collections
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from eval.qa_schema import load_clause_ids, read_jsonl, recall_gold_ids, validate_records

PILOT_PATH = ROOT / "data/benchmark/pilot_80_v0.3.jsonl"
TV1_PATH = ROOT / "data/benchmark/tv1_v0.3.jsonl"
TV3_PATH = ROOT / "data/benchmark/tv3_v0.3.jsonl"
OUT_PATH = ROOT / "data/benchmark/benchmark_v0.3.jsonl"
TV3_EDITED_BY_TV1 = {"C-0001", "C-0004", "C-0012", "F-0001", "F-0002"}
PT_PENDING = {"P-T-D05"}


def write_jsonl(path: Path, recs: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="\n") as f:
        for r in recs:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def main() -> int:
    known = load_clause_ids(ROOT / "data/parsed")

    # 1. Mark tv1_v0.3.jsonl as verified=True after TV3 re-checked all 15 fixes on 28/11/2026
    tv1_recs = read_jsonl(TV1_PATH)
    note_tag = "TV3 đã kiểm chéo toàn bộ 168 câu (27/11) và xác nhận 15 câu sửa (28/11/2026)."
    for r in tv1_recs:
        r["verified"] = True
        ann = list(r.get("annotator") or [])
        if "TV3" not in ann:
            ann.append("TV3")
        r["annotator"] = ann
        note = (r.get("verification_note") or "").strip()
        if note_tag not in note:
            r["verification_note"] = f"{note} {note_tag}".strip()
    write_jsonl(TV1_PATH, tv1_recs)

    # 1b. tv3_v0.3.jsonl: TV1 kiểm chéo 60 câu và TV3 đã xác nhận 5 câu TV1 sửa (28/11/2026) -> 60/60 verified=True
    tv3_recs = read_jsonl(TV3_PATH)
    tv3_tag = "TV1 đã kiểm chéo 60 câu (28/11/2026, docs/tv1_review_tv3_v03.md)."
    old_pending = " TV1 sửa nội dung, chờ TV3 xem lại."
    tv3_confirm = "TV3 đã xem lại và xác nhận 5 câu sửa (28/11/2026)."
    for r in tv3_recs:
        r["verified"] = True
        ann = list(r.get("annotator") or [])
        if "TV1" not in ann:
            ann.append("TV1")
        if "TV3" not in ann:
            ann.append("TV3")
        r["annotator"] = ann
        note = (r.get("verification_note") or "").strip()
        note = note.replace(old_pending, "").replace(old_pending.strip(), "").strip()
        if tv3_tag not in note:
            note = f"{note} {tv3_tag}".strip()
        if r["id"] in TV3_EDITED_BY_TV1 and tv3_confirm not in note:
            note = f"{note} {tv3_confirm}".strip()
        r["verification_note"] = note
    write_jsonl(TV3_PATH, tv3_recs)

    # 1c. pilot_80_v0.3.jsonl: TV3 kiểm chéo 50 câu P-T-* (02/12/2026); 49/50 đạt -> verified=True, P-T-D05 chờ TV1 sửa
    pilot_recs = read_jsonl(PILOT_PATH)
    pt_tag = "TV3 đã kiểm chéo 50 câu P-T-* (02/12/2026, docs/tv3_review_pilot_pt.md)."
    for r in pilot_recs:
        if not r["id"].startswith("P-T-"):
            continue
        r["verified"] = r["id"] not in PT_PENDING
        ann = list(r.get("annotator") or [])
        if "TV1" not in ann:
            ann.append("TV1")
        if "TV3" not in ann:
            ann.append("TV3")
        r["annotator"] = ann
        note = (r.get("verification_note") or "").strip()
        if pt_tag not in note:
            extra = " Chờ TV1 sửa đơn vị chủ quản sapnhap.bando.com.vn." if r["id"] in PT_PENDING else ""
            r["verification_note"] = f"{note} {pt_tag}{extra}".strip()
    write_jsonl(PILOT_PATH, pilot_recs)

    # 2. Merge pilot_80_v0.3 (80) + tv1_v0.3 (168) + tv3_v0.3 (60) -> benchmark_v0.3.jsonl (308)
    merged = pilot_recs + tv1_recs + tv3_recs

    bad = validate_records(merged, known)
    if bad:
        for qid, errs in bad.items():
            print(f"INVALID {qid}: {'; '.join(errs)}")
        return 1

    write_jsonl(OUT_PATH, merged)

    cats = collections.Counter(r["category"] for r in merged)
    roles = collections.Counter(r["item_role"] for r in merged)
    n_ver = sum(r["verified"] for r in merged)
    n_rec = sum(recall_gold_ids(r) is not None for r in merged)
    print(f"Wrote {len(merged)} records -> {OUT_PATH} (verified={n_ver}/{len(merged)}, Recall@k-ready={n_rec}/{len(merged)})")
    print("  by category:", dict(sorted(cats.items())))
    print("  by item_role:", dict(sorted(roles.items())))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
