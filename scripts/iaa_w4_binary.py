"""Bổ sung κ nhị phân (STALE; STALE|BLENDED = SR⁺; CORRECT_CURRENT) cho vòng κ tuần 4 (100 câu, TV1–TV3).

Đọc nhãn độc lập outputs/iaa_w4/tv1_labels_100.jsonl và tv3_labels_100.jsonl, ghép theo "code".
Kiểm κ 5 nhãn tính lại khớp với file kết quả cũ, rồi thêm khoá mới vào file đó; các khoá cũ giữ nguyên.

Usage:  python scripts/iaa_w4_binary.py [--a ...] [--b ...] [--out results/iaa_w4_kappa_tv1_tv3.json]
"""
from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from eval.compute_iaa import binary_kappa  # noqa: E402
from eval.metrics import cohen_kappa  # noqa: E402
from scripts.iaa_w5 import BINARY, kappa_ci  # noqa: E402

TOL = 1e-6


def load_by_code(path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    for n, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), start=1):
        if not line.strip():
            continue
        r = json.loads(line)
        code, label = r.get("code"), (r.get("label") or "").strip()
        if not code or not label:
            continue
        if code in out and out[code] != label:
            raise ValueError(f"{path}:{n}: {code} có hai nhãn khác nhau")
        out[code] = label
    return out


def paired(a: dict[str, str], b: dict[str, str]) -> tuple[list[str], list[str]]:
    codes = sorted(set(a) & set(b))
    return [a[c] for c in codes], [b[c] for c in codes]


def _r(x: float | None) -> float | None:
    return None if x is None else round(x, 4)


def binary_block(a: Sequence[str], b: Sequence[str], n_boot: int, seed: int) -> dict[str, Any]:
    pos = BINARY["STALE|BLENDED"]
    ci = kappa_ci([x in pos for x in a], [y in pos for y in b], n_boot, seed)
    return {
        "binary_kappa": {name: _r(binary_kappa(a, b, p)) for name, p in BINARY.items()},
        "binary_kappa_srplus_ci95": [_r(ci[0]), _r(ci[1])] if ci else None,
        "binary_kappa_note": f"scripts/iaa_w4_binary.py; bootstrap {n_boot} lần, seed {seed}; nhãn độc lập trước phân xử",
    }


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--a", type=Path, default=ROOT / "outputs/iaa_w4/tv1_labels_100.jsonl")
    ap.add_argument("--b", type=Path, default=ROOT / "outputs/iaa_w4/tv3_labels_100.jsonl")
    ap.add_argument("--out", type=Path, default=ROOT / "results/iaa_w4_kappa_tv1_tv3.json")
    ap.add_argument("--bootstrap", type=int, default=5000)
    ap.add_argument("--seed", type=int, default=20261203)
    args = ap.parse_args(argv)

    a, b = paired(load_by_code(args.a), load_by_code(args.b))
    if not a:
        print("Không có câu chung giữa hai file nhãn.", file=sys.stderr)
        return 1
    res: dict[str, Any] = json.loads(args.out.read_text(encoding="utf-8")) if args.out.exists() else {}
    k5 = cohen_kappa(a, b)
    if res.get("n") not in (None, len(a)):
        print(f"n = {len(a)} khác file cũ ({res['n']}).", file=sys.stderr)
        return 1
    if "kappa" in res and (k5 is None or abs(res["kappa"] - k5) > TOL):
        print(f"κ 5 nhãn tính lại = {k5} khác file cũ ({res['kappa']}).", file=sys.stderr)
        return 1
    res.update(binary_block(a, b, args.bootstrap, args.seed))
    args.out.write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    ci = res["binary_kappa_srplus_ci95"]
    print(f"n = {len(a)}, κ 5 nhãn = {k5:.4f} (khớp file cũ)")
    for name, k in res["binary_kappa"].items():
        print(f"  κ nhị phân {name} vs rest = {k:.4f}" if k is not None else f"  κ nhị phân {name}: n/a")
    if ci:
        print(f"  SR⁺ nhị phân bootstrap 95%: {ci[0]:.4f}–{ci[1]:.4f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
