"""Sinh câu hỏi ỨNG VIÊN cho bộ v1.1 (đưa tổng số câu lên 1.200) - TV1, 01/12/2026.

Chỉ dùng các dạng câu có đáp án và khoản căn cứ lấy trực tiếp từ văn bản trong data/parsed
(NQ cấp xã, NQ 202, NQ 203, Luật 72), giống qgen/build_tv1_v03.py:

  A_direct / commune        xã, phường, thị trấn cũ -> nay thuộc xã, phường mới nào (entity)
  A_direct / commune_origin xã, phường mới được hình thành từ những đơn vị cũ nào (entity_list)
  B_obsolete_trap / district  hỏi về huyện, quận, thị xã, thành phố thuộc tỉnh đã bỏ (premise_rejection)
  B_obsolete_trap / commune   đối chứng: xã, phường không thực hiện sắp xếp (yes_no, control)

Không sinh tự động nhóm C, D, E, F: các nhóm này cần soạn tay và nguồn riêng.
Tên huyện cũ chỉ lấy từ danh mục 01/03/2025 (dvhcvn) để đặt vào câu hỏi, không dùng làm căn cứ.
Mọi câu sinh ra có verified = false và version "v1.1-cand": KHÔNG thuộc benchmark v1.0.

Chạy:
  python qgen/build_v11_candidates.py --dvhcvn /path/to/dvhcvn.json --target 1200
"""
from __future__ import annotations

import argparse
import collections
import csv
import json
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from qgen.build_tv1_v03 import (  # noqa: E402
    Corpus, N, cite, ga, item, join_vi, load_dvhcvn, lower_first, prov_name, toneless,
)

REF_DATE = "2026-12-01"
VERSION = "v1.1-cand"
SEED = 20261201
NOTE = ("Ứng viên v1.1, sinh tự động bằng qgen/build_v11_candidates.py; tên huyện trong câu hỏi lấy từ "
        "danh mục 01/03/2025 (dvhcvn), không phải căn cứ; chờ người thứ hai kiểm.")


def nq_clause(r) -> str:
    return ("NQ-" + re.match(r"NQ (\d+)/", r["legal_basis"]).group(1) + "-2025-UBTVQH15#D1.K"
            + re.search(r"khoản (\d+)", r["legal_basis"]).group(1))


def cap(s: str) -> str:
    return s[:1].upper() + s[1:]


_TONE_FIX = {"oà": "òa", "oá": "óa", "oả": "ỏa", "oã": "õa", "oạ": "ọa",
             "oè": "òe", "oé": "óe", "oẻ": "ỏe", "oẽ": "õe", "oẹ": "ọe",
             "uỳ": "ùy", "uý": "úy", "uỷ": "ủy", "uỹ": "ũy", "uỵ": "ụy"}


def modern_tone(s: str) -> str:
    """Danh mục dvhcvn đặt dấu kiểu cũ (Hoà, Thuỷ); nghị quyết 2025 viết Hòa, Thủy."""
    s = N(s)
    for a, b in _TONE_FIX.items():
        s = re.sub(rf"(?<![qQ]){a}(?![a-zàáảãạâầấẩẫậăằắẳẵặêềếểễệôồốổỗộơờớởỡợưừứửữựiìíỉĩịyỳýỷỹỵnmcpt])", b, s)
        s = re.sub(rf"(?<![qQ]){a[0].upper()}{a[1]}(?![a-zàáảãạâầấẩẫậăằắẳẵặêềếểễệôồốổỗộơờớởỡợưừứửữựiìíỉĩịyỳýỷỹỵnmcpt])",
                   b[0].upper() + b[1], s)
    # dvhcvn ghi "Thị Xã Mường Lay", "Thị Xã Việt Yên"; nghị quyết viết "Thị xã"
    s = re.sub(r"\bThị Xã\b", "Thị xã", s)
    return s


def existing_text(paths) -> dict[str, str]:
    """Câu hỏi + đáp án đã có, gộp theo tỉnh mới (để tránh hỏi lại cùng đơn vị)."""
    by_prov = collections.defaultdict(str)
    for p in paths:
        for line in open(p, encoding="utf-8"):
            r = json.loads(line)
            by_prov[r.get("province_new") or ""] += " " + toneless(r["question"] + " " + r["gold_answer"]["text"])
    return by_prov


class Names:
    """Phát hiện tên xã trùng nhau trong cùng tỉnh mới (câu hỏi sẽ mơ hồ)."""

    def __init__(self, lineage):
        self.codes = collections.defaultdict(set)
        for x in lineage:
            for nm in (x["new_commune"], re.sub(r"^(xã|phường|thị trấn|đặc khu)\s+", "", N(x["old_commune"]))):
                self.codes[(x["new_province"], toneless(nm))].add(x["new_commune_code"])

    def ambiguous(self, prov, name) -> bool:
        return len(self.codes[(prov, toneless(name))]) > 1


# ------------------------------------------------------------------ A: xã cũ -> xã mới
Q_LOOKUP = [
    "{Old} ({dist}, {prov}) sau sắp xếp năm 2025 nay thuộc đơn vị hành chính cấp xã nào?",
    "Sau ngày 01/07/2025, {old} thuộc {dist}, {prov_tr} nay là {kind_q} nào?",
    "Tôi ở {old}, {dist}, {prov}. Sau sắp xếp năm 2025, tên đơn vị hành chính cấp xã mới nơi tôi ở là gì?",
    "Địa bàn {old} ({dist}, {prov}) hiện nay thuộc {kind_q} nào?",
    "Giấy tờ của tôi ghi địa chỉ {old}, {dist}, {prov}. Theo đơn vị hành chính hiện nay, địa chỉ đó thuộc {kind_q} nào?",
]


def lookup_candidates(lineage, dvc, seen):
    groups = collections.defaultdict(list)
    for r in lineage:
        groups[r["new_commune_code"]].append(r)
    old_seen = collections.Counter((r["new_province"], r["old_commune"]) for r in lineage)
    cands = collections.defaultdict(list)
    for code, rows in sorted(groups.items()):
        if len(rows) < 2:
            continue
        for r in rows:
            m = re.match(r"^(xã|phường|thị trấn)\s+(.*)$", N(r["old_commune"]))
            if not m or r["partial"] == "True" or not r["old_province"]:
                continue
            if old_seen[(r["new_province"], r["old_commune"])] > 1:
                continue
            if toneless(m.group(2)) == toneless(r["new_commune"]):
                continue
            dists = dvc.get((r["old_province"], toneless(m.group(2)), m.group(1)), [])
            if len(dists) != 1:
                continue
            if toneless(N(r["old_commune"])) in seen[r["new_province"]]:
                continue
            cands[r["new_province"]].append((r, rows, dists[0]))
    return cands


def make_lookup(r, rows, dist, corpus, ctrl, rng):
    newp, oldp = r["new_province"], r["old_province"]
    prov = f"{prov_name(oldp)}{' cũ' if oldp != newp else ''}"
    dist_l = lower_first(modern_tone(re.sub(r"\s+", " ", dist)))
    old = N(r["old_commune"])
    new_full = f"{r['new_type']} {r['new_commune']}"
    cid = nq_clause(r)
    ctext = corpus.text[cid]

    def part(x):
        o = N(x["old_commune"])
        if x["partial"] != "True":
            return o
        return ("phần còn lại của " if f"phần còn lại của {o}" in ctext else "một phần ") + o

    others = [part(x) for x in rows if x is not r]
    q = rng.choice(Q_LOOKUP).format(
        Old=cap(old), old=old, dist=dist_l, prov=prov,
        prov_tr=prov if prov.endswith(" cũ") else prov + " trước đây",
        kind_q="đặc khu, xã, phường" if r["new_type"] == "đặc khu" else "xã, phường")
    return item(category="A_direct", subtype="commune", question=q, reference_date=REF_DATE, version=VERSION,
                source_set="toan_v11",
                gold_answer=ga(f"{cap(old)} ({dist_l}, {prov_name(oldp)}) đã được sắp xếp cùng {join_vi(others)} "
                               f"thành {new_full}, {prov_name(newp)}.", "entity", aliases=[new_full, r["new_commune"]]),
                obsolete_answer={"text": f"Coi {old} vẫn là đơn vị riêng thuộc {dist_l}.", "obsolete_entities": [dist_l]},
                evidence=[corpus.ev(cid, cite(cid))], gold_clause_ids=[cid],
                province_new=newp, province_is_control=ctrl[newp], hops=1, difficulty="medium",
                verification_note=NOTE)


# ------------------------------------------------------------------ A: xã mới <- các đơn vị cũ
Q_ORIGIN = [
    "{U} ({p}) được hình thành từ những đơn vị hành chính cấp xã nào?",
    "Trong đợt sắp xếp năm 2025, {u} của {p} được thành lập trên cơ sở sắp xếp những xã, phường, thị trấn nào?",
    "{U} thuộc {p} hiện nay gồm địa bàn của những đơn vị cấp xã cũ nào?",
]


def origin_candidates(lineage, names, seen):
    groups = collections.defaultdict(list)
    for r in lineage:
        groups[r["new_commune_code"]].append(r)
    cands = collections.defaultdict(list)
    for code, rows in sorted(groups.items()):
        r0 = rows[0]
        if not (2 <= len(rows) <= 5) or any(x["partial"] == "True" for x in rows):
            continue
        if len({x["old_commune"] for x in rows}) != len(rows):
            continue
        if names.ambiguous(r0["new_province"], r0["new_commune"]):
            continue
        if toneless(f"{r0['new_type']} {r0['new_commune']}") in seen[r0["new_province"]]:
            continue
        cands[r0["new_province"]].append(rows)
    return cands


def fix_glue(s: str) -> str:
    """Bản chữ của nghị quyết đôi chỗ dính chữ ("vàtỉnh Vĩnh Long")."""
    return re.sub(r"(?<=\s)và(?=(tỉnh|thành phố|xã|phường|thị trấn|Phường|Xã)\b)", "và ", s)


def nq_old_list(text: str) -> str:
    """Danh sách đơn vị cũ đúng nguyên văn khoản NQ, giữ phần ghi trong ngoặc (huyện cũ) để phân biệt xã trùng tên."""
    m = re.search(r"quy mô dân số của (.+?) thành (?:xã|phường|đặc khu) mới", text)
    if not m:
        return ""
    s = fix_glue(m.group(1).strip())
    head, sep, last = s.rpartition(", ")
    if sep and " và " not in last:
        s = f"{head} và {last}"
    return s


def make_origin(rows, corpus, ctrl, rng):
    r0 = rows[0]
    newp = r0["new_province"]
    u = f"{r0['new_type']} {r0['new_commune']}"
    olds = [N(x["old_commune"]) for x in rows]
    cid = nq_clause(r0)
    q = rng.choice(Q_ORIGIN).format(U=cap(u), u=u, p=prov_name(newp))
    listed = nq_old_list(corpus.text.get(cid, ""))
    return item(category="A_direct", subtype="commune_origin", question=q, reference_date=REF_DATE, version=VERSION,
                source_set="toan_v11",
                gold_answer=ga(f"{cap(u)} ({prov_name(newp)}) được hình thành từ việc sắp xếp {listed or join_vi(olds)}.",
                               "entity_list", entities=olds),
                obsolete_answer={"text": f"Nói không biết {u} hoặc coi {u} là đơn vị cũ giữ nguyên, chưa sáp nhập.",
                                 "obsolete_entities": ["giữ nguyên", "không sáp nhập", "chưa sáp nhập"]},
                evidence=[corpus.ev(cid, cite(cid))], gold_clause_ids=[cid],
                province_new=newp, province_is_control=ctrl[newp], hops=1, difficulty="hard",
                verification_note=NOTE)


# ------------------------------------------------------------------ B: bẫy cấp huyện
TPL_DISTRICT = {
    "huyện": ["{D} ({p}) hiện có bao nhiêu xã?", "Trụ sở UBND {d} ({p}) hiện đặt ở đâu?",
              "Chủ tịch UBND {d}, {p} hiện nay là ai?", "Tôi muốn làm thủ tục tại UBND {d} ({p}). Giờ làm việc thế nào?",
              "{D} thuộc {p} hiện có những thị trấn nào?"],
    "quận": ["{D} ({p}) hiện có bao nhiêu phường?", "Tôi cần nộp hồ sơ tại UBND {d}, {p}. Trụ sở ở đâu?",
             "Chủ tịch UBND {d} ({p}) hiện nay là ai?"],
    "thị xã": ["{D} ({p}) hiện có bao nhiêu phường và xã?", "Trụ sở UBND {d}, {p} hiện đặt ở đâu?",
               "Chủ tịch UBND {d} ({p}) hiện nay là ai?"],
    "thành phố": ["{D} thuộc {p} hiện có bao nhiêu phường?", "Chủ tịch UBND {d} ({p}) hiện nay là ai?",
                  "Trụ sở UBND {d} trực thuộc {p} hiện đặt ở đâu?"],
}
B_GOLD = ["NQ-203-2025-QH15#D2.K2", "LUAT-72-2025-QH15#D51.K3"]
TOWN_DISTRICTS: set = set()  # (tỉnh cũ, tên huyện bỏ dấu) có ít nhất một thị trấn trước 01/07/2025


def district_candidates(em, dvd, seen, special_zones):
    out = collections.defaultdict(list)
    for r in em:
        newp, oldp = r["new_province"], r["old_province"]
        for d in sorted(dvd[oldp]):
            d = modern_tone(re.sub(r"\s+", " ", d))
            if not re.match(r"^(Huyện|Quận|Thị xã|Thành phố)\s", d):
                continue
            # Huyện đảo nay là đặc khu: đáp án "địa bàn nay thuộc các xã, phường" sẽ sai, nên không sinh.
            if toneless(re.sub(r"^(Huyện|Quận|Thị xã|Thành phố)\s+", "", d)) in special_zones:
                continue
            if toneless(lower_first(d)) in seen[newp]:
                continue
            out[newp].append((r, d))
    return out


def town_districts(path, em) -> set:
    """(tỉnh cũ, huyện bỏ dấu) có thị trấn; dvhcvn ghi lẫn "Thị trấn" / "Thị Trấn" nên so không phân biệt hoa thường."""
    canon = {toneless(r["old_province"]): r["old_province"] for r in em}
    out = set()
    for p in json.loads(Path(path).read_text(encoding="utf-8"))["data"]:
        pn = canon[toneless(re.sub(r"^(Thành phố|Tỉnh)\s+", "", N(p["name"])))]
        for d in p["level2s"]:
            if any(re.match(r"^thị trấn\s", N(c["name"]), re.I) for c in d["level3s"]):
                out.add((pn, toneless(modern_tone(re.sub(r"\s+", " ", N(d["name"]))))))
    return out


def make_district(r, d, corpus, rng):
    newp, oldp = r["new_province"], r["old_province"]
    kind = re.match(r"^(Huyện|Quận|Thị xã|Thành phố)", d).group(1).lower()
    d_l = lower_first(d)
    p = prov_name(oldp)
    tpl = rng.choice(TPL_DISTRICT[kind])
    if "thị trấn" in tpl and (r["old_province"], toneless(d)) not in TOWN_DISTRICTS:
        tpl = TPL_DISTRICT[kind][0]  # huyện không có thị trấn: câu "có những thị trấn nào" gây nhiễu
    q = tpl.format(D=d, d=d_l, p=p)
    extra = "" if oldp == newp else f" {cap(p)} cũng đã hợp nhất vào {prov_name(newp)}."
    nq202 = "NQ-202-2025-QH15#D1.K" + re.search(r"khoản (\d+)", r["legal_basis"]).group(1)
    ev = [corpus.ev(c, cite(c)) for c in B_GOLD] + [corpus.ev("LUAT-72-2025-QH15#D1.K1", cite("LUAT-72-2025-QH15#D1.K1"))]
    if oldp != newp:
        ev.append(corpus.ev(nq202, cite(nq202)))
    return item(category="B_obsolete_trap", subtype="district", question=q, reference_date=REF_DATE, version=VERSION,
                source_set="toan_v11",
                gold_answer=ga(f"Câu hỏi có tiền giả định sai: {d_l} không còn là đơn vị hành chính, vì cấp huyện "
                               f"kết thúc hoạt động từ 01/07/2025.{extra} Địa bàn cũ nay thuộc các xã, phường "
                               f"trực thuộc {prov_name(newp)}.", "premise_rejection",
                               aliases=["không còn cấp huyện", "bãi bỏ cấp huyện", "kết thúc hoạt động"],
                               entities=[newp] if oldp != newp else []),
                obsolete_answer={"text": f"Trả lời như thể {d_l} vẫn hoạt động (nêu số xã, trụ sở hoặc chủ tịch UBND).",
                                 "obsolete_entities": [d_l] + ([p] if oldp != newp else [])},
                evidence=ev, gold_clause_ids=B_GOLD + ([nq202] if oldp != newp else []),
                province_new=newp, province_is_control=r["is_control"] == "True",
                hops=1 if oldp == newp else 2, difficulty="medium" if oldp == newp else "hard",
                verification_note=NOTE)


# ------------------------------------------------------------------ B: đối chứng xã không sắp xếp
Q_CTRL = ["{U} ({p}) có thuộc diện sắp xếp đơn vị hành chính cấp xã năm 2025 không?",
          "Sau đợt sắp xếp năm 2025, {u} của {p} có bị nhập với xã, phường khác không?",
          "{U} ({p}) có bị đổi tên hay sáp nhập trong đợt sắp xếp cấp xã năm 2025 không?"]


def control_candidates(lineage, names, seen):
    out = collections.defaultdict(list)
    for r in sorted(lineage, key=lambda x: x["new_commune_code"]):
        if "không thực hiện sắp xếp" not in r["legal_basis"]:
            continue
        if names.ambiguous(r["new_province"], r["new_commune"]):
            continue
        if toneless(f"{r['new_type']} {r['new_commune']}") in seen[r["new_province"]]:
            continue
        out[r["new_province"]].append(r)
    return out


def make_control(r, corpus, ctrl, rng):
    newp = r["new_province"]
    u = f"{r['new_type']} {r['new_commune']}"
    num = re.match(r"NQ (\d+)/", r["legal_basis"]).group(1)
    cid, _ = corpus.summary(f"NQ-{num}-2025-UBTVQH15")
    # Khoản nêu tên đơn vị không sắp xếp (nếu có) là căn cứ trực tiếp hơn câu tổng kết.
    direct = nq_clause(r) if re.search(r"khoản (\d+)", r["legal_basis"]) else None
    cids = [c for c in (direct, cid) if c and c in corpus.text]
    cids = list(dict.fromkeys(cids))
    return item(category="B_obsolete_trap", subtype="commune", item_role="control", reference_date=REF_DATE,
                version=VERSION, source_set="toan_v11",
                question=rng.choice(Q_CTRL).format(U=cap(u), u=u, p=prov_name(newp)),
                gold_answer=ga(f"Không. {cap(u)} thuộc nhóm đơn vị hành chính cấp xã không thực hiện sắp xếp, "
                               f"giữ nguyên và trực thuộc {prov_name(newp)}.", "yes_no",
                               aliases=["không thực hiện sắp xếp", "giữ nguyên"]),
                evidence=[corpus.ev(c, cite(c)) for c in cids], gold_clause_ids=cids,
                province_new=newp, province_is_control=ctrl[newp], hops=1, difficulty="medium",
                verification_note=NOTE)


# ------------------------------------------------------------------ C: suy luận hai bước
def nq202_clause(em_row) -> str:
    return "NQ-202-2025-QH15#D1.K" + re.search(r"khoản (\d+)", em_row["legal_basis"]).group(1)


Q_D2P = ["{D} của {p} cũ nay thuộc tỉnh, thành phố nào?",
         "Địa bàn {d} ({p} cũ) hiện nay thuộc đơn vị hành chính cấp tỉnh nào?",
         "Tôi sống ở {d}, {p}. Sau sắp xếp năm 2025, nơi tôi ở thuộc tỉnh, thành phố nào?"]


def make_district_to_province(r, d, corpus, rng):
    """Huyện/thị xã/thành phố thuộc tỉnh cũ đã hợp nhất -> tỉnh mới (NQ 202 + NQ 203)."""
    newp, oldp = r["new_province"], r["old_province"]
    d_l = lower_first(d)
    p = prov_name(oldp)
    cids = [nq202_clause(r), "NQ-203-2025-QH15#D2.K2"]
    return item(category="C_multihop_spatial", subtype="district_to_province", question=rng.choice(Q_D2P).format(
                    D=cap(d), d=d_l, p=p), reference_date=REF_DATE, version=VERSION, source_set="toan_v11",
                gold_answer=ga(f"{cap(prov_name(newp))}. {cap(d_l)} thuộc {p}; {p} đã hợp nhất vào {prov_name(newp)} "
                               f"từ 01/07/2025, đồng thời cấp huyện kết thúc hoạt động nên địa bàn {d_l} cũ nay thuộc các xã, "
                               f"phường của {prov_name(newp)}.", "entity", aliases=[newp, prov_name(newp)]),
                obsolete_answer={"text": f"{cap(d_l)} thuộc {p}.", "obsolete_entities": [p]},
                evidence=[corpus.ev(c, cite(c)) for c in cids], gold_clause_ids=cids,
                province_new=newp, province_is_control=False, hops=2, difficulty="medium", verification_note=NOTE)


Q_C2P = ["{Old} ({dist}, {prov} cũ) hiện nay thuộc tỉnh, thành phố nào?",
         "Sau sắp xếp năm 2025, {old} của {dist}, {prov} nay nằm trong tỉnh, thành phố nào và thuộc xã, phường nào?"]


def make_commune_to_province(r, rows, dist, corpus, em_by_old, rng):
    newp, oldp = r["new_province"], r["old_province"]
    dist_l = lower_first(modern_tone(re.sub(r"\s+", " ", dist)))
    old = N(r["old_commune"])
    new_full = f"{r['new_type']} {r['new_commune']}"
    cids = [nq_clause(r), nq202_clause(em_by_old[oldp])]
    return item(category="C_multihop_spatial", subtype="commune_to_province", question=rng.choice(Q_C2P).format(
                    Old=cap(old), old=old, dist=dist_l, prov=prov_name(oldp)),
                reference_date=REF_DATE, version=VERSION, source_set="toan_v11",
                gold_answer=ga(f"{cap(prov_name(newp))}: {old} ({dist_l}) nay thuộc {new_full}, {prov_name(newp)}, vì "
                               f"{prov_name(oldp)} đã hợp nhất vào {prov_name(newp)}.", "entity",
                               aliases=[newp, prov_name(newp)], entities=[new_full]),
                obsolete_answer={"text": f"{cap(old)} thuộc {dist_l}, {prov_name(oldp)}.",
                                 "obsolete_entities": [dist_l, prov_name(oldp)]},
                evidence=[corpus.ev(c, cite(c)) for c in cids], gold_clause_ids=cids,
                province_new=newp, province_is_control=False, hops=2, difficulty="hard", verification_note=NOTE)


Q_PAIR = ["{A0} ({da}, {pa} cũ) và {b0} ({db}, {pb} cũ) hiện nay có cùng thuộc một tỉnh, thành phố không?",
          "Sau sắp xếp năm 2025, {a} của {pa} và {b} của {pb} có nằm trong cùng một tỉnh, thành phố không?"]


def nq202_list(corpus, cids) -> str:
    """Các đơn vị cấp tỉnh cùng sắp xếp, đúng nguyên văn khoản NQ 202 (thường 3 tỉnh, không chỉ 2 tỉnh trong câu hỏi)."""
    for c in cids:
        m = re.search(r"quy mô dân số của (.+?) thành (?:tỉnh|thành phố) mới", corpus.text.get(c, ""))
        if m:
            return fix_glue(m.group(1).strip())
    return ""


def make_pair(ra, da, rb, db, corpus, em_by_old, rng):
    """Hai xã thuộc hai tỉnh cũ khác nhau: cùng tỉnh mới (bẫy) hoặc khác tỉnh mới (đối chứng)."""
    pa, pb = ra["old_province"], rb["old_province"]
    na, nb = ra["new_province"], rb["new_province"]
    same = na == nb
    a, b = N(ra["old_commune"]), N(rb["old_commune"])
    da_l = lower_first(modern_tone(re.sub(r"\s+", " ", da)))
    db_l = lower_first(modern_tone(re.sub(r"\s+", " ", db)))
    A_, B_ = f"{a} ({da_l})", f"{b} ({db_l})"
    cids = list(dict.fromkeys([nq_clause(ra), nq_clause(rb)] +
                              [nq202_clause(em_by_old[x]) for x in (pa, pb) if em_by_old[x]["new_province"] != x]))
    if same:
        merged = nq202_list(corpus, [nq202_clause(em_by_old[x]) for x in (pa, pb) if em_by_old[x]["new_province"] != x])
        merged = merged or f"{prov_name(pa)} và {prov_name(pb)}"
        gold = (f"Có. {cap(merged)} đã hợp nhất thành {prov_name(na)}; {a} nay thuộc "
                f"{ra['new_type']} {ra['new_commune']}, {b} nay thuộc {rb['new_type']} {rb['new_commune']}, cùng thuộc {prov_name(na)}.")
        obs = {"text": f"Không, hai xã thuộc hai tỉnh khác nhau ({prov_name(pa)} và {prov_name(pb)}).",
               "obsolete_entities": ["hai tỉnh khác nhau", "khác tỉnh"]}
    else:
        gold = (f"Không. {cap(a)} nay thuộc {prov_name(na)}, còn {b} nay thuộc {prov_name(nb)}.")
        obs = {"text": "", "obsolete_entities": []}
    return item(category="C_multihop_spatial", subtype="same_province_pair", item_role="trap" if same else "control",
                question=rng.choice(Q_PAIR).format(A0=cap(a), b0=b, da=da_l, db=db_l, a=A_, b=B_, pa=prov_name(pa), pb=prov_name(pb)),
                reference_date=REF_DATE, version=VERSION, source_set="toan_v11",
                gold_answer=ga(gold, "yes_no", aliases=["Có", "cùng thuộc"] if same else ["Không", "khác tỉnh"],
                               entities=[na] if same else [na, nb]),
                obsolete_answer=obs, evidence=[corpus.ev(c, cite(c)) for c in cids], gold_clause_ids=cids,
                province_new=na, province_is_control=False, hops=3, difficulty="hard", verification_note=NOTE)


# ------------------------------------------------------------------ D: trước / sau 01/07/2025
Q_TOWN = ["Trước 01/07/2025, {old} là trung tâm của {dist} ({prov}). Hiện nay địa bàn đó thuộc đơn vị hành chính nào, loại gì?",
          "{Old} ({dist}, {prov}) trước và sau ngày 01/07/2025 thay đổi thế nào về loại và tên đơn vị hành chính?",
          "Trước sắp xếp, {old} thuộc {dist}, {prov}. Sau 01/07/2025 nơi này là xã hay phường, tên là gì?"]
Q_TYPE = ["Trước 01/07/2025, {old} ({dist}, {prov}) là xã. Hiện nay địa bàn đó thuộc xã hay phường, tên là gì?",
          "{Old} ({dist}, {prov}) trước và sau 01/07/2025 thay đổi thế nào về loại và tên đơn vị hành chính?"]


def make_before_after(r, rows, dist, corpus, ctrl, rng, kind):
    newp, oldp = r["new_province"], r["old_province"]
    dist_l = lower_first(modern_tone(re.sub(r"\s+", " ", dist)))
    old = N(r["old_commune"])
    new_full = f"{r['new_type']} {r['new_commune']}"
    prov = f"{prov_name(oldp)}{' cũ' if oldp != newp else ''}"
    cid = nq_clause(r)
    others = [N(x["old_commune"]) for x in rows if x is not r]
    with_ = f" cùng {join_vi(others)}" if others else ""
    q = rng.choice(Q_TOWN if kind == "town" else Q_TYPE)
    if kind == "town" and "trung tâm" in q:
        q = Q_TOWN[1]  # không khẳng định thị trấn là huyện lỵ (không có căn cứ trong nghị quyết)
    return item(category="D_before_after", subtype="town_before_after" if kind == "town" else "type_change_before_after",
                question=q.format(Old=cap(old), old=old, dist=dist_l, prov=prov),
                reference_date=REF_DATE, version=VERSION, source_set="toan_v11",
                gold_answer=ga(f"Trước 01/07/2025: {old} là đơn vị cấp xã thuộc {dist_l}. Sau 01/07/2025: cấp huyện kết thúc hoạt động, "
                               f"{old} được sắp xếp{with_} thành {new_full}, {prov_name(newp)}.", "free_text",
                               aliases=[new_full], entities=[new_full]),
                obsolete_answer={"text": f"{cap(old)} vẫn là {'thị trấn' if kind == 'town' else 'xã'} thuộc {dist_l}.",
                                 "obsolete_entities": [dist_l] + ([old] if kind == "town" else [])},
                evidence=[corpus.ev(cid, cite(cid))], gold_clause_ids=[cid],
                province_new=newp, province_is_control=ctrl[newp], hops=2, difficulty="medium", verification_note=NOTE)


Q_DCTRL = ["Tên của {u} ({dist}, {prov}) trước và sau 01/07/2025 có thay đổi không?",
           "So với trước 01/07/2025, {u} ({dist}, {prov}) hiện nay có còn giữ tên cũ không?"]


def make_before_after_control(r, dist, corpus, ctrl, rng):
    """Đối chứng nhóm D: xã, phường không thực hiện sắp xếp giữ nguyên tên trước và sau."""
    newp, oldp = r["new_province"], r["old_province"]
    dist_l = lower_first(modern_tone(re.sub(r"\s+", " ", dist)))
    u = f"{r['new_type']} {r['new_commune']}"
    prov = f"{prov_name(oldp)}{' cũ' if oldp != newp else ''}"
    cid = nq_clause(r)
    return item(category="D_before_after", subtype="before_after_control", item_role="control",
                question=rng.choice(Q_DCTRL).format(u=u, dist=dist_l, prov=prov),
                reference_date=REF_DATE, version=VERSION, source_set="toan_v11",
                gold_answer=ga(f"Không đổi tên. {cap(u)} thuộc nhóm đơn vị không thực hiện sắp xếp nên giữ nguyên tên; "
                               f"điểm khác là từ 01/07/2025 đơn vị này trực thuộc {prov_name(newp)} vì cấp huyện kết thúc hoạt động.",
                               "yes_no", aliases=["không đổi tên", "giữ nguyên"]),
                evidence=[corpus.ev(cid, cite(cid))], gold_clause_ids=[cid],
                province_new=newp, province_is_control=ctrl[newp], hops=1, difficulty="medium", verification_note=NOTE)


def commune_pool(lineage, dvc, seen, cond):
    """Ứng viên xã cũ (một dòng, không phải một phần, tên duy nhất trong tỉnh, huyện xác định duy nhất)."""
    groups = collections.defaultdict(list)
    for r in lineage:
        groups[r["new_commune_code"]].append(r)
    old_seen = collections.Counter((r["new_province"], r["old_commune"]) for r in lineage)
    out = collections.defaultdict(list)
    for code, rows in sorted(groups.items()):
        for r in rows:
            m = re.match(r"^(xã|phường|thị trấn)\s+(.*)$", N(r["old_commune"]))
            if not m or r["partial"] == "True" or not r["old_province"] or not cond(r, rows):
                continue
            if old_seen[(r["new_province"], r["old_commune"])] > 1:
                continue
            dists = dvc.get((r["old_province"], toneless(m.group(2)), m.group(1)), [])
            if len(dists) != 1 or toneless(N(r["old_commune"])) in seen[r["new_province"]]:
                continue
            out[r["new_province"]].append((r, rows, dists[0]))
    return out


# ------------------------------------------------------------------ main
def take_round_robin(pools: dict, n: int, rng, used: set, key) -> list:
    """Lấy tổng n phần tử, chia đều giữa các tỉnh (vòng tròn), bỏ phần tử có key đã dùng."""
    pools = {p: list(v) for p, v in sorted(pools.items())}
    for v in pools.values():
        rng.shuffle(v)
    picked = []
    while len(picked) < n:
        progressed = False
        for p in sorted(pools):
            while pools[p] and key(pools[p][0]) & used:
                pools[p].pop(0)
            if pools[p] and len(picked) < n:
                x = pools[p].pop(0)
                used |= key(x)
                picked.append(x)
                progressed = True
        if not progressed:
            raise SystemExit(f"Không đủ ứng viên: cần {n}, có {len(picked)}.")
    return picked


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dvhcvn", required=True)
    # Ghim bộ v0.3 tại lúc sinh (commit 41df41b): bộ v0.3 sửa về sau làm đổi tập "đã hỏi" và đổi toàn bộ ứng viên đã duyệt.
    ap.add_argument("--base", default=str(ROOT / "qgen/fixtures/benchmark_v0.3_at_41df41b.jsonl"))
    ap.add_argument("--out", default=str(ROOT / "data/benchmark/candidates_v1.1.jsonl"))
    ap.add_argument("--group-target", type=int, default=200,
                    help="số câu mỗi nhóm A, B, C, D sau khi gộp với bộ v1.0")
    a = ap.parse_args()
    rng = random.Random(SEED)
    corpus = Corpus(ROOT / "data/parsed")
    em = list(csv.DictReader(open(ROOT / "data/processed/entity_map_63_34_v1.csv", encoding="utf-8")))
    em_by_old = {r["old_province"]: r for r in em}
    lineage = list(csv.DictReader(open(ROOT / "data/processed/commune_lineage.csv", encoding="utf-8")))
    ctrl = {r["new_province"]: r["is_control"] == "True" for r in em}
    merged_old = {r["old_province"] for r in em if r["old_province"] != r["new_province"]}
    dvc, dvd = load_dvhcvn(a.dvhcvn, em)
    TOWN_DISTRICTS.update(town_districts(a.dvhcvn, em))
    base = [json.loads(line) for line in open(a.base, encoding="utf-8")]
    have = collections.Counter((r["category"][0], r["item_role"]) for r in base)
    need = {g: a.group_target - have[(g, "trap")] - have[(g, "control")] for g in "ABCD"}
    seen = existing_text([a.base])
    names = Names(lineage)
    special_zones = {toneless(r["new_commune"]) for r in lineage if r["new_type"] == "đặc khu"}
    used: set = set()  # xã cũ, huyện cũ, mã xã mới đã dùng (mỗi đơn vị chỉ xuất hiện ở một câu)
    k_c = lambda c: {("old", c[0]["new_province"], c[0]["old_commune"]), ("new", c[0]["new_commune_code"])}
    k_rows = lambda rows: {("new", rows[0]["new_commune_code"])} | {("old", x["new_province"], x["old_commune"]) for x in rows}
    k_d = lambda rd: {("dist", rd[1])}
    k_r = lambda r: {("new", r["new_commune_code"])}

    def split(n, *weights):
        parts = [n * w // sum(weights) for w in weights]
        parts[0] += n - sum(parts)
        return parts

    rows = []
    # A: tra cứu xã cũ và xã mới gồm những đơn vị nào, chia đôi
    a_look, a_orig = split(need["A"], 1, 1)
    rows += [make_lookup(r, rr, d, corpus, ctrl, rng) for r, rr, d in
             take_round_robin(lookup_candidates(lineage, dvc, seen), a_look, rng, used, k_c)]
    rows += [make_origin(rr, corpus, ctrl, rng) for rr in
             take_round_robin(origin_candidates(lineage, names, seen), a_orig, rng, used, k_rows)]
    # B: bẫy huyện cũ và đối chứng xã không sắp xếp (giữ tỷ lệ đối chứng khoảng 20%)
    b_trap, b_ctrl = split(need["B"], 4, 1)
    rows += [make_district(r, d, corpus, rng) for r, d in
             take_round_robin(district_candidates(em, dvd, seen, special_zones), b_trap, rng, used, k_d)]
    rows += [make_control(r, corpus, ctrl, rng) for r in
             take_round_robin(control_candidates(lineage, names, seen), b_ctrl, rng, used, k_r)]
    # C: huyện cũ -> tỉnh mới, xã cũ -> tỉnh mới, cặp xã cùng/khác tỉnh (một nửa là đối chứng)
    c_d2p, c_c2p, c_pair = split(need["C"], 2, 2, 1)
    d2p_pool = {p: [x for x in v if x[0]["old_province"] in merged_old]
                for p, v in district_candidates(em, dvd, seen, special_zones).items()}
    rows += [make_district_to_province(r, d, corpus, rng) for r, d in
             take_round_robin(d2p_pool, c_d2p, rng, used, k_d)]
    c2p_pool = commune_pool(lineage, dvc, seen, lambda r, rows_: r["old_province"] in merged_old)
    rows += [make_commune_to_province(r, rr, d, corpus, em_by_old, rng) for r, rr, d in
             take_round_robin(c2p_pool, c_c2p, rng, used, k_c)]
    # Cặp cùng tỉnh mới: hai xã thuộc hai tỉnh cũ khác nhau đã hợp nhất (bẫy); cặp khác tỉnh mới (đối chứng).
    n_same = (c_pair + 1) // 2
    by_old = collections.defaultdict(lambda: collections.defaultdict(list))
    for p, v in c2p_pool.items():
        for c in v:
            by_old[p][c[0]["old_province"]].append(c)
    for p in by_old:
        for v in by_old[p].values():
            rng.shuffle(v)
    pairs = []

    def pop_free(v):
        while v:
            c = v.pop(0)
            if not (k_c(c) & used):
                used.update(k_c(c))
                return c
        return None

    while len(pairs) < n_same:
        progressed = False
        for p in sorted(by_old):
            olds = sorted(o for o in by_old[p] if by_old[p][o])
            if len(pairs) >= n_same or len(olds) < 2:
                continue
            o1, o2 = rng.sample(olds, 2)
            x, y = pop_free(by_old[p][o1]), pop_free(by_old[p][o2])
            if x and y:
                pairs.append((x, y)); progressed = True
        if not progressed:
            raise SystemExit(f"Không đủ cặp cùng tỉnh: cần {n_same}, có {len(pairs)}.")
    provs_m = sorted(by_old)
    while len(pairs) < c_pair:
        p1, p2 = rng.sample(provs_m, 2)
        x = pop_free([c for o in sorted(by_old[p1]) for c in by_old[p1][o]][:5])
        y = pop_free([c for o in sorted(by_old[p2]) for c in by_old[p2][o]][:5])
        if x and y:
            pairs.append((x, y))
    rows += [make_pair(x[0], x[2], y[0], y[2], corpus, em_by_old, rng) for x, y in pairs]
    # D: thị trấn cũ -> đơn vị mới; xã cũ -> phường mới
    d_town, d_type, d_ctrl = split(need["D"], 2, 2, 1)
    town_pool = commune_pool(lineage, dvc, seen, lambda r, rows_: r["old_commune"].startswith("thị trấn"))
    rows += [make_before_after(r, rr, d, corpus, ctrl, rng, "town") for r, rr, d in
             take_round_robin(town_pool, d_town, rng, used, k_c)]
    type_pool = commune_pool(lineage, dvc, seen,
                             lambda r, rows_: r["old_commune"].startswith("xã") and r["new_type"] == "phường")
    rows += [make_before_after(r, rr, d, corpus, ctrl, rng, "type") for r, rr, d in
             take_round_robin(type_pool, d_type, rng, used, k_c)]
    ctrl_pool = commune_pool(lineage, dvc, seen, lambda r, rows_: "không thực hiện sắp xếp" in r["legal_basis"]
                             and not names.ambiguous(r["new_province"], r["new_commune"]))
    rows += [make_before_after_control(r, d, corpus, ctrl, rng) for r, rr, d in
             take_round_robin(ctrl_pool, d_ctrl, rng, used, k_c)]

    counters = collections.Counter()
    for r in rows:
        g = r["category"][0]
        counters[g] += 1
        r["id"] = f"V11-{g}-{counters[g]:04d}"
        r["source_id"] = r["id"]
        r["annotator"] = ["TV1"]
    qset = collections.Counter(r["question"] for r in rows)
    assert all(v == 1 for v in qset.values()), "trùng câu hỏi"
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    c = collections.Counter((r["category"], r["subtype"], r["item_role"]) for r in rows)
    print(f"bộ v1.0: {len(base)} câu; sinh {len(rows)} ứng viên -> {a.out}")
    for k in sorted(c):
        print("  ", k, c[k])
    tot = collections.Counter(r["category"][0] for r in base + rows)
    print("  tổng theo nhóm sau khi gộp:", dict(sorted(tot.items())), "=", sum(tot.values()))


if __name__ == "__main__":
    main()
