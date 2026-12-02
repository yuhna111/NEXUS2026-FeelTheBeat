"""Automatic pre-check of v1.1 candidate questions, groups C and D (TV2 review aid).

Flags questions whose gold answer disagrees with TV1's lineage table / entity map or
whose cited clauses do not support it, so the human reviewer looks at those first.
It does NOT decide Đạt/Sửa/Bỏ: the second checker fills the review sheet.

    python scripts/precheck_v11_cd.py [--out Soat_tu_dong_CD_v1.1.xlsx]

Checks
- every gold_clause_id exists in data/parsed;
- question text not duplicated inside v1.1 or with benchmark_v0.3;
- commune-level questions (C commune_to_province, C same_province_pair, D *): each
  old unit named in the question is looked up in commune_lineage.csv (name + old
  province); the gold answer must contain the new unit and new province, the cited
  clauses must include the lineage legal basis; partial splits and unmatched units are
  flagged; D control questions must map to an unchanged unit (code ...-Unn);
- province-level questions (C district_to_province): old province -> new province
  from entity_map_63_34_v1.csv must be in the gold aliases;
- same_province_pair: yes/no in the gold answer must match the lineage provinces.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CAND = ROOT / "data/benchmark/candidates_v1.1.jsonl"
V03 = ROOT / "data/benchmark/benchmark_v0.3.jsonl"
LINEAGE = ROOT / "data/processed/commune_lineage.csv"
ENTITY_MAP = ROOT / "data/processed/entity_map_63_34_v1.csv"
PARSED = ROOT / "data/parsed"
UNIT = r"(?:thị trấn|xã|phường|đặc khu)"
SEVERITY = {"LỖI": 0, "CẦN XEM": 1, "GHI CHÚ": 2}


def n(s: str) -> str:
    return " ".join(unicodedata.normalize("NFC", s or "").lower().split())


def has(text: str, phrase: str) -> bool:
    return re.search(r"(?<!\w)" + re.escape(n(phrase)) + r"(?!\w)", n(text)) is not None


def basis_to_clause(basis: str) -> str | None:
    m = re.search(r"NQ (\d+)/NQ-UBTVQH15, Điều (\d+), khoản (\d+)", basis or "")
    return f"NQ-{m[1]}-2025-UBTVQH15#D{m[2]}.K{m[3]}" if m else None


def load():
    cand = [json.loads(l) for l in CAND.open(encoding="utf-8") if l.strip()]
    v03 = [json.loads(l) for l in V03.open(encoding="utf-8") if l.strip()]
    clauses: dict[str, str] = {}
    for p in PARSED.glob("*.json"):
        for a in json.loads(p.read_text(encoding="utf-8"))["articles"]:
            for c in a.get("clauses") or []:
                clauses[c["id"]] = clauses.get(c["id"], "") + " " + c["text"]
    lineage = list(csv.DictReader(LINEAGE.open(encoding="utf-8-sig", newline="")))
    by_old = defaultdict(list)          # n(old_commune) -> rows
    members = defaultdict(list)         # new_commune_code -> rows
    for r in lineage:
        by_old[n(r["old_commune"])].append(r)
        members[r["new_commune_code"]].append(r)
    emap = {n(r["old_province"]): r["new_province"]
            for r in csv.DictReader(ENTITY_MAP.open(encoding="utf-8-sig", newline=""))}
    return cand, v03, clauses, by_old, members, emap


def units_in(question: str, by_old) -> list[tuple[str, list[dict]]]:
    """Old units (type + name) named in the question that exist in the lineage table,
    narrowed to the old province / district mentioned in the question when possible."""
    found = []
    # (?<!thị ) so "thị xã Sơn Tây" (a district-level town) is not read as "xã Sơn Tây"
    for m in re.finditer(r"(?<!thị )(?<!Thị )(?<!\w)(" + UNIT + r")\s+([^,()?:;]+?)(?=\s*(?:\(|,|\?|;|:| của | và | trước | hiện | sau | có | nay | thuộc |$))",
                         question, flags=re.IGNORECASE):
        name = f"{m[1]} {m[2].strip()}"
        rows = by_old.get(n(name), [])
        if not rows:
            continue
        narrowed = [r for r in rows if r["old_province"] and has(question, r["old_province"])]
        if len(narrowed) > 1:
            narrowed2 = [r for r in narrowed if r["old_district"] and has(question, r["old_district"])]
            narrowed = narrowed2 or narrowed
        found.append((name, narrowed or rows))
    return found


def check(q, ctx) -> list[tuple[str, str, str]]:
    _, _, clauses, by_old, members, emap = ctx
    out: list[tuple[str, str, str]] = []           # (severity, reason, expected)
    gold = q["gold_answer"]["text"]
    gids = q.get("gold_clause_ids") or []
    for g in gids:
        if g not in clauses and g != "TODO_VERIFY_CLAUSE":
            out.append(("LỖI", f"Khoản vàng {g} không có trong data/parsed", ""))
    st = q.get("subtype")

    if st == "district_to_province":
        m = (re.search(r"tỉnh ([^()]+?) cũ", q["question"]) or re.search(r"\(tỉnh ([^()]+?)\)", q["question"])
             or re.search(r", tỉnh ([^.,?()]+)", q["question"]))
        if not m:
            out.append(("CẦN XEM", "Không đọc được tỉnh cũ trong câu hỏi", ""))
        else:
            new = emap.get(n(m[1]))
            if not new:
                out.append(("CẦN XEM", f"Tỉnh cũ '{m[1]}' không có trong entity_map", ""))
            elif not any(has(a, new) for a in q["gold_answer"]["aliases"]) and not has(gold, new):
                out.append(("LỖI", f"Theo entity_map, tỉnh {m[1]} -> {new}, đáp án không nêu {new}", new))
        out.append(("GHI CHÚ", "Việc huyện thuộc tỉnh cũ lấy từ danh mục dvhcvn, không có căn cứ trong kho", ""))
        return out

    found = units_in(q["question"], by_old)
    if not found:
        out.append(("CẦN XEM", "Không tìm thấy đơn vị cũ của câu hỏi trong bảng truy vết", ""))
        return out
    provinces = []
    for name, rows in found:
        codes = {r["new_commune_code"] for r in rows}
        if len(codes) > 1:
            news = sorted({f"{r['new_type']} {r['new_commune']} ({r['new_province']})" for r in rows})
            partial = any(r["partial"] == "True" for r in rows)
            out.append(("CẦN XEM", f"{name}: bảng truy vết cho {len(codes)} đơn vị mới"
                        + (" (sáp nhập một phần)" if partial else " (trùng tên, chưa phân biệt được)"),
                        "; ".join(news)))
        r = rows[0]
        exp_unit, exp_prov = f"{r['new_type']} {r['new_commune']}", r["new_province"]
        provinces.append(exp_prov)
        if len(codes) == 1:
            if q["category"].startswith("D") and st == "before_after_control":
                if "-U" not in r["new_commune_code"]:
                    out.append(("LỖI", f"{name} có trong danh sách sắp xếp (mã {r['new_commune_code']}), không phải đơn vị giữ nguyên",
                                f"{exp_unit}, {exp_prov}"))
            elif not has(gold, exp_unit) and st != "same_province_pair":
                out.append(("LỖI", f"{name}: bảng truy vết ghi nay thuộc {exp_unit}, đáp án không nêu", f"{exp_unit}, {exp_prov}"))
            if not has(gold, exp_prov) and not any(has(a, exp_prov) for a in q["gold_answer"]["aliases"]):
                out.append(("LỖI", f"{name}: tỉnh mới theo bảng truy vết là {exp_prov}, đáp án không nêu", exp_prov))
            if any(x["partial"] == "True" for x in rows):
                out.append(("CẦN XEM", f"{name} chỉ sáp nhập một phần diện tích", f"{exp_unit}, {exp_prov}"))
            cl = basis_to_clause(r["legal_basis"])
            if cl and cl not in gids:
                out.append(("CẦN XEM", f"{name}: căn cứ theo bảng truy vết là {cl}, không có trong gold_clause_ids", cl))
            # independent of the lineage table: read the resolution text itself
            text = clauses.get(cl or "", "")
            if not text:
                out.append(("CẦN XEM", f"{name}: không đọc được văn bản khoản {cl}", ""))
            else:
                old_name = re.sub(r"^" + UNIT + r"\s+", "", r["old_commune"], flags=re.IGNORECASE)
                if not has(text, old_name):
                    out.append(("LỖI", f"Văn bản khoản {cl} không nhắc tên đơn vị cũ '{old_name}'", cl))
                if "-U" not in r["new_commune_code"] and not has(text, r["new_commune"]):
                    out.append(("LỖI", f"Văn bản khoản {cl} không nhắc tên đơn vị mới '{r['new_commune']}'", cl))
            if st in ("town_before_after", "type_change_before_after"):
                partners = {f"{m['old_commune']}" for m in members[r["new_commune_code"]]} - {r["old_commune"]}
                missing = sorted(p for p in partners if not has(gold, p))
                if missing:
                    out.append(("CẦN XEM", f"Đáp án thiếu đơn vị cùng sắp xếp: {', '.join(missing)}", ""))
    if st == "same_province_pair" and len(provinces) == 2:
        same = provinces[0] == provinces[1]
        says_yes = n(gold).startswith("có")
        if same != says_yes:
            out.append(("LỖI", f"Bảng truy vết: {provinces[0]} / {provinces[1]} -> {'cùng' if same else 'khác'} tỉnh, đáp án ngược lại",
                        " / ".join(provinces)))
    elif st == "same_province_pair":
        out.append(("CẦN XEM", f"Chỉ khớp được {len(provinces)}/2 đơn vị với bảng truy vết", ""))
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=ROOT / "Soat_tu_dong_CD_v1.1.xlsx")
    args = ap.parse_args()
    ctx = load()
    cand, v03 = ctx[0], ctx[1]
    seen = defaultdict(list)
    for q in cand:
        seen[n(q["question"])].append(q["id"])
    old_q = {n(q["question"]): q["id"] for q in v03}

    rows = []
    for q in cand:
        if q["category"][0] not in "CD":
            continue
        flags = check(q, ctx)
        if len(seen[n(q["question"])]) > 1:
            flags.append(("LỖI", "Câu hỏi trùng nguyên văn với " + ", ".join(i for i in seen[n(q["question"])] if i != q["id"]), ""))
        if n(q["question"]) in old_q:
            flags.append(("LỖI", f"Trùng nguyên văn với câu {old_q[n(q['question'])]} của v0.3", ""))
        if "  " in q["question"] or re.search(r"\)\s*\(", q["question"]):
            flags.append(("GHI CHÚ", "Văn phong: hai dấu cách hoặc hai ngoặc liền nhau", ""))
        if re.search(r"^(Có|Không)\. [a-zà-ỹ]", q["gold_answer"]["text"]):
            flags.append(("GHI CHÚ", "Văn phong: chữ thường sau dấu chấm trong đáp án", ""))
        worst = min((SEVERITY[f[0]] for f in flags), default=3)
        level = {0: "LỖI", 1: "CẦN XEM", 2: "GHI CHÚ", 3: "KHÔNG THẤY VẤN ĐỀ"}[worst]
        rows.append({"id": q["id"], "nhom": q["category"], "subtype": q["subtype"], "vai_tro": q["item_role"],
                     "muc_do": level,
                     "ly_do": " | ".join(f"[{s}] {r}" for s, r, _ in sorted(flags, key=lambda f: SEVERITY[f[0]])),
                     "ky_vong_tu_bang_truy_vet": " | ".join(e for _, _, e in flags if e),
                     "cau_hoi": q["question"], "dap_an_dung": q["gold_answer"]["text"],
                     "khoan_vang": ", ".join(q.get("gold_clause_ids") or [])})
    order = {"LỖI": 0, "CẦN XEM": 1, "GHI CHÚ": 2, "KHÔNG THẤY VẤN ĐỀ": 3}
    rows.sort(key=lambda r: (order[r["muc_do"]], r["id"]))

    import openpyxl
    from openpyxl.styles import Font, PatternFill
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Soat_CD"
    cols = list(rows[0])
    ws.append(cols)
    fills = {"LỖI": "F8CBAD", "CẦN XEM": "FFE699", "GHI CHÚ": "DDEBF7", "KHÔNG THẤY VẤN ĐỀ": "E2EFDA"}
    for r in rows:
        ws.append([r[c] for c in cols])
        ws.cell(ws.max_row, cols.index("muc_do") + 1).fill = PatternFill("solid", fgColor=fills[r["muc_do"]])
    for c in ws[1]:
        c.font = Font(bold=True)
    for letter, w in zip("ABCDEFGHIJ", (13, 18, 24, 9, 18, 70, 40, 60, 60, 40)):
        ws.column_dimensions[letter].width = w
    ws.freeze_panes = "A2"
    s = wb.create_sheet("Tong_hop")
    s.append(["Mức độ", "Số câu"])
    for lv in order:
        s.append([lv, sum(r["muc_do"] == lv for r in rows)])
    s.append(["Tổng", len(rows)])
    s.append([])
    s.append(["Soát tự động (scripts/precheck_v11_cd.py), chỉ để hỗ trợ; quyết định Đạt/Sửa/Bỏ do người kiểm điền trong file Duyet."])
    wb.save(args.out)
    sys.stdout.reconfigure(encoding="utf-8")
    for lv in order:
        print(f"{lv}: {sum(r['muc_do'] == lv for r in rows)}")
    print("->", args.out)


if __name__ == "__main__":
    main()
