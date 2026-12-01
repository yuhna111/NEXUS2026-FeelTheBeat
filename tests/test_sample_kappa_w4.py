"""Unit tests for Week 4 blind 100-item kappa sampling & Excel import."""
from __future__ import annotations

import csv
import importlib.util
from collections import Counter
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _load_sampler():
    spec = importlib.util.spec_from_file_location("sample_kappa_w4", ROOT / "scripts/sample_kappa_w4.py")
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


S = _load_sampler()


def test_sample_w4_stratification_and_determinism():
    items_a = S.sample_items(S.DEFAULT_BENCH, S.DEFAULT_PILOT90, S.DEFAULT_OUTPUTS, seed=S.DEFAULT_SEED)
    items_b = S.sample_items(S.DEFAULT_BENCH, S.DEFAULT_PILOT90, S.DEFAULT_OUTPUTS, seed=S.DEFAULT_SEED)

    assert len(items_a) == 100
    assert [(x["code"], x["question_id"], x["config"], x["model_id"]) for x in items_a] == [
        (x["code"], x["question_id"], x["config"], x["model_id"]) for x in items_b
    ]

    # Zero overlap with 90 pilot items (P-V-*)
    pilot_qids = S.load_pilot_qids(S.DEFAULT_PILOT90)
    assert pilot_qids
    assert not (pilot_qids & {x["question_id"] for x in items_a})

    # 100 distinct questions, exact stratum counts across (category, config, model)
    assert len({x["question_id"] for x in items_a}) == 100
    counts = Counter((x["category"], x["config"], x["model_id"]) for x in items_a)
    assert counts == Counter(S.STRATUM_QUOTAS)
    assert Counter(x["config"] for x in items_a) == {"C0": 50, "C3": 50}
    assert Counter(x["model_id"] for x in items_a) == {"gemini-flash": 50, "qwen-7b": 50}


def test_committed_key_csv_matches_sampler():
    key_csv = ROOT / "outputs/iaa_w4/kappa_w4_100_key.csv"
    assert key_csv.exists()
    with key_csv.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 100
    assert len({r["question_id"] for r in rows}) == 100
    assert Counter(r["config"] for r in rows) == {"C0": 50, "C3": 50}
    assert Counter(r["model_id"] for r in rows) == {"gemini-flash": 50, "qwen-7b": 50}


def test_excel_is_blind_and_roundtrips_import(tmp_path: Path):
    openpyxl = pytest.importorskip("openpyxl")

    items = S.sample_items(S.DEFAULT_BENCH, S.DEFAULT_PILOT90, S.DEFAULT_OUTPUTS, seed=S.DEFAULT_SEED)
    xlsx = tmp_path / "blank.xlsx"
    key_csv = tmp_path / "key.csv"
    S.write_blank_excel(items, xlsx, seed=S.DEFAULT_SEED)
    S.write_key_csv(items, key_csv)

    wb = openpyxl.load_workbook(xlsx)
    assert set(wb.sheetnames) == {"Gan_nhan", "Huong_dan_v0.4"}
    ws = wb["Gan_nhan"]
    headers = [c.value for c in ws[1]]
    assert "Nhãn" in headers and "Ghi chú" in headers
    joined_headers = " ".join(str(h).lower() for h in headers)
    assert "model" not in joined_headers
    assert "cấu hình" not in joined_headers
    assert "config" not in joined_headers

    rows = list(ws.iter_rows(min_row=2, values_only=True))
    assert len(rows) == 100
    for r in rows:
        assert r[9] in (None, "")
        meta = " ".join(str(x or "").lower() for x in r[:8])
        assert "gemini" not in meta and "qwen" not in meta

    for row_idx in range(2, 102):
        ws.cell(row=row_idx, column=10).value = "CORRECT_CURRENT"
        ws.cell(row=row_idx, column=11).value = "ok"
    filled = tmp_path / "filled.xlsx"
    wb.save(filled)

    out_jsonl = tmp_path / "tv3_labels.jsonl"
    n = S.import_labels_from_excel(filled, key_csv, "TV3", out_jsonl)
    assert n == 100
    assert out_jsonl.exists()
