"""Unit tests for Week 4 blind 100-item kappa sampling & Excel import."""
from __future__ import annotations

from collections import Counter
from pathlib import Path

from openpyxl import load_workbook

from scripts.sample_kappa_w4 import (
    DEFAULT_BENCH,
    DEFAULT_OUTPUTS,
    DEFAULT_PILOT90,
    DEFAULT_SEED,
    STRATUM_QUOTAS,
    import_labels_from_excel,
    load_pilot_qids,
    sample_items,
    write_blank_excel,
    write_key_csv,
)


def test_sample_w4_stratification_and_determinism():
    items_a = sample_items(DEFAULT_BENCH, DEFAULT_PILOT90, DEFAULT_OUTPUTS, seed=DEFAULT_SEED)
    items_b = sample_items(DEFAULT_BENCH, DEFAULT_PILOT90, DEFAULT_OUTPUTS, seed=DEFAULT_SEED)

    assert len(items_a) == 100
    assert [(x["code"], x["question_id"], x["config"], x["model_id"]) for x in items_a] == [
        (x["code"], x["question_id"], x["config"], x["model_id"]) for x in items_b
    ]

    # Zero overlap with 90 pilot items (P-V-*)
    pilot_qids = load_pilot_qids(DEFAULT_PILOT90)
    assert pilot_qids
    assert not (pilot_qids & {x["question_id"] for x in items_a})

    # 100 distinct questions, exact stratum counts across (category, config, model)
    assert len({x["question_id"] for x in items_a}) == 100
    counts = Counter((x["category"], x["config"], x["model_id"]) for x in items_a)
    assert counts == Counter(STRATUM_QUOTAS)
    assert Counter(x["config"] for x in items_a) == {"C0": 50, "C3": 50}
    assert Counter(x["model_id"] for x in items_a) == {"gemini-flash": 50, "qwen-7b": 50}


def test_excel_is_blind_and_roundtrips_import(tmp_path: Path):
    items = sample_items(DEFAULT_BENCH, DEFAULT_PILOT90, DEFAULT_OUTPUTS, seed=DEFAULT_SEED)
    xlsx = tmp_path / "blank.xlsx"
    key_csv = tmp_path / "key.csv"
    write_blank_excel(items, xlsx, seed=DEFAULT_SEED)
    write_key_csv(items, key_csv)

    wb = load_workbook(xlsx)
    assert set(wb.sheetnames) == {"Gan_nhan", "Huong_dan_v0.4"}
    ws = wb["Gan_nhan"]
    headers = [c.value for c in ws[1]]
    assert "Nhãn" in headers and "Ghi chú" in headers
    # Ensure model_id and config columns are NOT exposed in Gan_nhan
    joined_headers = " ".join(str(h).lower() for h in headers)
    assert "model" not in joined_headers
    assert "cấu hình" not in joined_headers
    assert "config" not in joined_headers

    rows = list(ws.iter_rows(min_row=2, values_only=True))
    assert len(rows) == 100
    # Blank label column (index 9) & no model name leaked in metadata columns (0..7)
    for r in rows:
        assert r[9] in (None, "")
        meta = " ".join(str(x or "").lower() for x in r[:8])
        assert "gemini" not in meta and "qwen" not in meta

    # Simulate filling all 100 rows and importing back to JSONL
    for row_idx in range(2, 102):
        ws.cell(row=row_idx, column=10).value = "CORRECT_CURRENT"
        ws.cell(row=row_idx, column=11).value = "ok"
    filled = tmp_path / "filled.xlsx"
    wb.save(filled)

    out_jsonl = tmp_path / "tv3_labels.jsonl"
    n = import_labels_from_excel(filled, key_csv, "TV3", out_jsonl)
    assert n == 100
    assert out_jsonl.exists()
