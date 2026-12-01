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


def make_origin(rows, corpus, ctrl, rng):
    r0 = rows[0]
    newp = r0["new_province"]
    u = f"{r0['new_type']} {r0['new_commune']}"
    olds = [N(x["old_commune"]) for x in rows]
    cid = nq_clause(r0)
    q = rng.choice(Q_ORIGIN).format(U=cap(u), u=u, p=prov_name(newp))
    return item(category="A_direct", subtype="commune_origin", question=q, reference_date=REF_DATE, version=VERSION,
                source_set="toan_v11",
                gold_answer=ga(f"{cap(u)} ({prov_name(newp)}) được hình thành từ việc sắp xếp {join_vi(olds)}.",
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


def make_district(r, d, corpus, rng):
    newp, oldp = r["new_province"], r["old_province"]
    kind = re.match(r"^(Huyện|Quận|Thị xã|Thành phố)", d).group(1).lower()
    d_l = lower_first(d)
    p = prov_name(oldp)
    q = rng.choice(TPL_DISTRICT[kind]).format(D=d, d=d_l, p=p)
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


# ------------------------------------------------------------------ main
def take_round_robin(pools: dict, quota: dict, rng) -> list:
    """Lấy mỗi tỉnh tối đa quota[tỉnh] phần tử, xáo trong từng tỉnh, thứ tự ổn định theo seed."""
    picked = []
    for prov in sorted(pools):
        pool = list(pools[prov])
        rng.shuffle(pool)
        picked.extend(pool[:quota.get(prov, 0)])
    return picked


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dvhcvn", required=True)
    ap.add_argument("--target", type=int, default=1200, help="tổng số câu mong muốn kể cả bộ v1.0")
    ap.add_argument("--base", default=str(ROOT / "data/benchmark/benchmark_v0.3.jsonl"))
    ap.add_argument("--out", default=str(ROOT / "data/benchmark/candidates_v1.1.jsonl"))
    ap.add_argument("--per-prov", default="origin=4,district=7,control=3",
                    help="số câu mỗi tỉnh cho từng dạng; phần còn lại là câu tra cứu xã cũ")
    a = ap.parse_args()
    rng = random.Random(SEED)
    corpus = Corpus(ROOT / "data/parsed")
    em = list(csv.DictReader(open(ROOT / "data/processed/entity_map_63_34_v1.csv", encoding="utf-8")))
    lineage = list(csv.DictReader(open(ROOT / "data/processed/commune_lineage.csv", encoding="utf-8")))
    ctrl = {r["new_province"]: r["is_control"] == "True" for r in em}
    dvc, dvd = load_dvhcvn(a.dvhcvn, em)
    base_n = sum(1 for _ in open(a.base, encoding="utf-8"))
    need = a.target - base_n
    seen = existing_text([a.base])
    names = Names(lineage)
    per = {k: int(v) for k, v in (x.split("=") for x in a.per_prov.split(","))}
    provs = sorted(ctrl)

    # Ba dạng có hạn mức mỗi tỉnh; dạng tra cứu xã cũ lấp phần còn lại, chia đều giữa các tỉnh.
    origin = take_round_robin(origin_candidates(lineage, names, seen), {p: per["origin"] for p in provs}, rng)
    special_zones = {toneless(r["new_commune"]) for r in lineage if r["new_type"] == "đặc khu"}
    distr = take_round_robin(district_candidates(em, dvd, seen, special_zones), {p: per["district"] for p in provs}, rng)
    ctrls = take_round_robin(control_candidates(lineage, names, seen), {p: per["control"] for p in provs}, rng)
    # Một đơn vị đã hỏi ở dạng "xã mới gồm những đơn vị nào" thì không hỏi lại ở dạng tra cứu.
    used_codes = {rows[0]["new_commune_code"] for rows in origin}
    lk_pools = lookup_candidates(lineage, dvc, seen)
    lk_pools = {p: [c for c in v if c[0]["new_commune_code"] not in used_codes] for p, v in lk_pools.items()}
    # Mỗi xã mới tối đa 1 câu tra cứu để phủ rộng địa bàn.
    for p, v in lk_pools.items():
        rng.shuffle(v)
        one = {}
        for c in v:
            one.setdefault(c[0]["new_commune_code"], c)
        lk_pools[p] = sorted(one.values(), key=lambda c: (c[0]["new_commune_code"], c[0]["old_commune"]))
    n_lookup = need - len(origin) - len(distr) - len(ctrls)
    if n_lookup < 0:
        raise SystemExit(f"Hạn mức các dạng khác vượt mục tiêu ({-n_lookup} câu); giảm --per-prov.")
    quota, left = collections.Counter(), n_lookup
    while left:
        progressed = False
        for p in provs:
            if left and quota[p] < len(lk_pools.get(p, [])):
                quota[p] += 1
                left -= 1
                progressed = True
        if not progressed:
            raise SystemExit(f"Không đủ ứng viên tra cứu: thiếu {left} câu.")
    lookups = take_round_robin(lk_pools, quota, rng)

    rows = ([make_lookup(r, rr, d, corpus, ctrl, rng) for r, rr, d in lookups]
            + [make_origin(rr, corpus, ctrl, rng) for rr in origin]
            + [make_district(r, d, corpus, rng) for r, d in distr]
            + [make_control(r, corpus, ctrl, rng) for r in ctrls])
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
    print(f"bộ v1.0: {base_n} câu; sinh {len(rows)} ứng viên -> {a.out} (tổng {base_n + len(rows)})")
    for k in sorted(c):
        print("  ", k, c[k])
    print("  số tỉnh có câu:", len({r['province_new'] for r in rows}))


if __name__ == "__main__":
    main()
