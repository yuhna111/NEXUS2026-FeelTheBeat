import json

import pytest

from scripts.iaa_w4_binary import binary_block, load_by_code, main, paired


def _write(path, rows):
    path.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n\n", encoding="utf-8")


def _row(code, label, ann="TV1"):
    return {"code": code, "label": label, "annotator": ann, "question_id": "A-0001", "model_id": "m_C0"}


@pytest.fixture
def files(tmp_path):
    a, b = tmp_path / "tv1.jsonl", tmp_path / "tv3.jsonl"
    _write(a, [_row("K1", "STALE"), _row("K2", "BLENDED"), _row("K3", "CORRECT_CURRENT"),
               _row("K4", "OTHER_ERROR"), _row("K5", "")])
    _write(b, [_row("K1", "STALE", "TV3"), _row("K2", "STALE", "TV3"), _row("K3", "CORRECT_CURRENT", "TV3"),
               _row("K4", "CORRECT_CURRENT", "TV3"), _row("K9", "STALE", "TV3")])
    return a, b


def test_load_and_pair(files):
    a, b = (load_by_code(p) for p in files)
    assert "K5" not in a
    x, y = paired(a, b)
    assert x == ["STALE", "BLENDED", "CORRECT_CURRENT", "OTHER_ERROR"]
    assert y == ["STALE", "STALE", "CORRECT_CURRENT", "CORRECT_CURRENT"]


def test_conflicting_label_raises(tmp_path):
    p = tmp_path / "x.jsonl"
    _write(p, [_row("K1", "STALE"), _row("K1", "BLENDED")])
    with pytest.raises(ValueError):
        load_by_code(p)


def test_binary_block_srplus_counts_blended():
    a = ["STALE", "BLENDED", "CORRECT_CURRENT", "OTHER_ERROR"]
    b = ["STALE", "STALE", "CORRECT_CURRENT", "CORRECT_CURRENT"]
    res = binary_block(a, b, n_boot=200, seed=1)
    assert res["binary_kappa"]["STALE|BLENDED"] == 1.0
    assert res["binary_kappa"]["STALE"] == 0.5
    lo, hi = res["binary_kappa_srplus_ci95"]
    assert lo <= hi


def test_main_preserves_old_keys(files, tmp_path):
    out = tmp_path / "res.json"
    out.write_text(json.dumps({"n": 4, "kappa": 0.3333333333, "stale_kappa": 0.5, "seed": 1}), encoding="utf-8")
    assert main(["--a", str(files[0]), "--b", str(files[1]), "--out", str(out), "--bootstrap", "100"]) == 0
    res = json.loads(out.read_text(encoding="utf-8"))
    assert res["stale_kappa"] == 0.5 and res["seed"] == 1
    assert res["binary_kappa"]["STALE|BLENDED"] == 1.0


def test_main_refuses_kappa_mismatch(files, tmp_path):
    out = tmp_path / "res.json"
    out.write_text(json.dumps({"n": 4, "kappa": 0.9}), encoding="utf-8")
    assert main(["--a", str(files[0]), "--b", str(files[1]), "--out", str(out)]) == 1
    assert "binary_kappa" not in json.loads(out.read_text(encoding="utf-8"))


def test_main_empty_overlap(tmp_path):
    a, b = tmp_path / "a.jsonl", tmp_path / "b.jsonl"
    _write(a, [_row("K1", "STALE")])
    _write(b, [_row("K2", "STALE")])
    assert main(["--a", str(a), "--b", str(b), "--out", str(tmp_path / "o.json")]) == 1
