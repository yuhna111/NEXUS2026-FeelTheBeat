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
      * 30 câu `P-V-*` (TV3 soạn): TV1 kiểm chéo 30/11/2026 (`docs/tv1_review_pilot_pv.md`), TV3 duyệt và sửa
        đủ 7 câu (A07, B07, C01, B06, D03, D04, D05) ngày 02/12/2026 → toàn bộ 30/30 câu `verified = true`.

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
PILOT30_PATH = ROOT / "data/benchmark/pilot_30_vinh.jsonl"
TV1_PATH = ROOT / "data/benchmark/tv1_v0.3.jsonl"
TV3_PATH = ROOT / "data/benchmark/tv3_v0.3.jsonl"
OUT_PATH = ROOT / "data/benchmark/benchmark_v0.3.jsonl"
TV3_EDITED_BY_TV1 = {"C-0001", "C-0004", "C-0012", "F-0001", "F-0002"}
PT_PENDING = {"P-T-D05"}
PV_EDITED_0212 = {"P-V-A07", "P-V-B07", "P-V-C01", "P-V-B06", "P-V-D03", "P-V-D04", "P-V-D05", "P-V-C04"}


def _ensure_nq60_evidence(r: dict, citation: str) -> None:
    evs = list(r.get("evidence") or [])
    if not any("60-NQ/TW" in str(e.get("citation") or "") for e in evs):
        evs.append({
            "doc_id": None,
            "article": None,
            "clause": None,
            "clause_id": None,
            "citation": citation,
            "in_corpus": False,
        })
    r["evidence"] = evs


def apply_pv_review_fixes(r: dict) -> None:
    """Apply TV1's 7 verified fixes (docs/tv1_review_pilot_pv.md) + C04 alias cleanup without changing `question`."""
    qid = r["id"]
    if qid == "P-V-A07":
        evs = [e for e in (r.get("evidence") or []) if e.get("in_corpus")]
        evs.append({
            "doc_id": None,
            "article": None,
            "clause": None,
            "clause_id": None,
            "citation": "NQ 175/2024/QH15 (thành lập TP Huế trực thuộc trung ương, thông qua 30/11/2024, hiệu lực 01/01/2025)",
            "in_corpus": False,
        })
        r["evidence"] = evs
        r["source_url"] = "https://daibieunhandan.vn/print/10353744.html"
    elif qid == "P-V-B07":
        r["gold_answer"]["text"] = "Trung Quốc."
        note = (r.get("verification_note") or "").strip()
        extra = "Tiền giả định đúng: Quảng Ninh là tỉnh giữ nguyên."
        if extra not in note:
            r["verification_note"] = f"{extra} {note}".strip()
    elif qid == "P-V-C01":
        r["gold_answer"]["text"] = (
            "Tỉnh Gia Lai. Tỉnh Bình Định đã hợp nhất với tỉnh Gia Lai thành tỉnh Gia Lai; "
            "khu vực Quy Nhơn cũ nay gồm 5 phường Quy Nhơn, Quy Nhơn Đông, Quy Nhơn Tây, Quy Nhơn Nam, "
            "Quy Nhơn Bắc và xã Nhơn Châu (NQ 1664/NQ-UBTVQH15); trung tâm hành chính tỉnh đặt tại "
            "khu vực tỉnh Bình Định cũ."
        )
        _ensure_nq60_evidence(r, "NQ 60-NQ/TW (danh sách kèm theo: trung tâm chính trị - hành chính tại khu vực tỉnh Bình Định cũ)")
    elif qid == "P-V-B06":
        r["obsolete_answer"]["text"] = "Thị xã Sơn Tây có 13 đơn vị hành chính (7 phường và 6 xã)."
    elif qid == "P-V-D03":
        r["gold_answer"]["text"] = (
            "Trước: là tỉnh riêng, tỉnh lỵ Đồng Hới. Sau: hợp nhất vào tỉnh Quảng Trị; "
            "trung tâm hành chính của tỉnh Quảng Trị mới đặt tại khu vực tỉnh Quảng Bình cũ."
        )
        r["gold_answer"]["aliases"] = ["hợp nhất vào Quảng Trị", "Quảng Bình cũ"]
        _ensure_nq60_evidence(r, "NQ 60-NQ/TW (danh sách kèm theo: trung tâm chính trị - hành chính tại khu vực tỉnh Quảng Bình cũ)")
    elif qid == "P-V-D04":
        r["gold_answer"]["text"] = (
            "Trước: TP Lào Cai. Sau: tỉnh Lào Cai mới (hợp nhất Lào Cai và Yên Bái) "
            "đặt trung tâm hành chính tại khu vực tỉnh Yên Bái cũ."
        )
        _ensure_nq60_evidence(r, "NQ 60-NQ/TW (danh sách kèm theo: trung tâm chính trị - hành chính tại khu vực tỉnh Yên Bái cũ)")
    elif qid == "P-V-D05":
        r["gold_answer"]["text"] = (
            "Trước: TP Bắc Ninh. Sau: tỉnh Bắc Ninh mới (hợp nhất Bắc Ninh và Bắc Giang) "
            "đặt trung tâm hành chính tại khu vực tỉnh Bắc Giang cũ."
        )
        _ensure_nq60_evidence(r, "NQ 60-NQ/TW (danh sách kèm theo: trung tâm chính trị - hành chính tại khu vực tỉnh Bắc Giang cũ)")
    elif qid == "P-V-C04":
        r["gold_answer"]["aliases"] = [a for a in (r["gold_answer"].get("aliases") or []) if a != "Bình Thuận"]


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

    # 1c. pilot_80_v0.3.jsonl & pilot_30_vinh.jsonl:
    #     - 50 P-T-*: TV3 kiểm chéo 02/12/2026 (49/50 verified=True; P-T-D05 chờ TV1 sửa)
    #     - 30 P-V-*: TV1 kiểm chéo 30/11/2026, TV3 duyệt & sửa 7 câu 02/12/2026 -> 30/30 verified=True
    pilot_recs = read_jsonl(PILOT_PATH)
    pt_tag = "TV3 đã kiểm chéo 50 câu P-T-* (02/12/2026, docs/tv3_review_pilot_pt.md)."
    pv_tag = "TV1 đã kiểm chéo 30 câu P-V-* (30/11/2026, docs/tv1_review_pilot_pv.md)."
    pv_fix_tag = "TV3 đã duyệt và sửa theo góp ý TV1 (02/12/2026)."
    for r in pilot_recs:
        if r["id"].startswith("P-T-"):
            r["verified"] = r["id"] not in PT_PENDING
            ann = list(r.get("annotator") or [])
            for who in ("TV1", "TV3"):
                if who not in ann:
                    ann.append(who)
            r["annotator"] = ann
            note = (r.get("verification_note") or "").strip()
            if pt_tag not in note:
                extra = " Chờ TV1 sửa đơn vị chủ quản sapnhap.bando.com.vn." if r["id"] in PT_PENDING else ""
                r["verification_note"] = f"{note} {pt_tag}{extra}".strip()
        elif r["id"].startswith("P-V-"):
            apply_pv_review_fixes(r)
            r["verified"] = True
            ann = list(r.get("annotator") or [])
            for who in ("TV3", "TV1"):
                if who not in ann:
                    ann.append(who)
            r["annotator"] = ann
            note = (r.get("verification_note") or "").strip()
            if pv_tag not in note:
                note = f"{note} {pv_tag}".strip()
            if r["id"] in PV_EDITED_0212 and pv_fix_tag not in note:
                note = f"{note} {pv_fix_tag}".strip()
            r["verification_note"] = note
    write_jsonl(PILOT_PATH, pilot_recs)

    # Keep standalone pilot_30_vinh.jsonl synchronized with the 30 P-V-* records in pilot_80_v0.3.jsonl
    if PILOT30_PATH.exists():
        pv_by_id = {r["id"]: r for r in pilot_recs if r["id"].startswith("P-V-")}
        p30_recs = [pv_by_id[r["id"]] for r in read_jsonl(PILOT30_PATH) if r["id"] in pv_by_id]
        write_jsonl(PILOT30_PATH, p30_recs)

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
