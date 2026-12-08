import json

import pytest

from scripts.iaa_w5 import kappa_ci, load_labels, main, overlap_pairs, summarize


def _write(path, rows):
    path.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n\n", encoding="utf-8")


def _row(code, ann, label):
    return {"code": code, "annotator": ann, "label": label, "question_id": "Q", "model_id": "m", "config": "C0"}


@pytest.fixture
def labels_dir(tmp_path):
    _write(tmp_path / "TV1.jsonl", [_row("H1", "TV1", "STALE"), _row("H2", "TV1", "BLENDED"),
                                     _row("H3", "TV1", "CORRECT_CURRENT"), _row("H9", "TV1", "STALE")])
    _write(tmp_path / "TV2.jsonl", [_row("H1", "TV2", "STALE"), _row("H4", "TV2", "OTHER_ERROR")])
    _write(tmp_path / "TV3.jsonl", [_row("H2", "TV3", "STALE"), _row("H3", "TV3", "CORRECT_CURRENT"),
                                     _row("H4", "TV3", "ABSTAIN"), _row("H5", "TV3", "")])
    return tmp_path


def test_load_and_overlap(labels_dir):
    labels = load_labels(labels_dir)
    assert "H5" not in labels
    pairs = overlap_pairs(labels)
    assert [p[0] for p in pairs] == ["H1", "H2", "H3", "H4"]
    assert pairs[3] == ("H4", "TV2", "TV3", "OTHER_ERROR", "ABSTAIN")


def test_conflicting_duplicate_label_raises(tmp_path):
    _write(tmp_path / "TV1.jsonl", [_row("H1", "TV1", "STALE"), _row("H1", "TV1", "BLENDED")])
    with pytest.raises(ValueError):
        load_labels(tmp_path)


def test_summarize_counts_and_binary(labels_dir):
    res = summarize(overlap_pairs(load_labels(labels_dir)), n_boot=200)
    assert res["n"] == 4 and res["agree"] == 2
    assert res["binary_kappa"]["STALE|BLENDED"] == 1.0
    assert {r["annotators"]: r["n"] for r in res["by_annotator_pair"]} == {"TV1+TV2": 1, "TV1+TV3": 2, "TV2+TV3": 1}
    assert {d["code"] for d in res["disagreements"]} == {"H2", "H4"}


def test_known_kappa_value():
    a = ["STALE"] * 20 + ["CORRECT_CURRENT"] * 20
    b = ["STALE"] * 15 + ["CORRECT_CURRENT"] * 5 + ["STALE"] * 5 + ["CORRECT_CURRENT"] * 15
    pairs = [(f"H{i}", "TV1", "TV3", x, y) for i, (x, y) in enumerate(zip(a, b))]
    assert summarize(pairs, n_boot=0)["kappa"] == pytest.approx(0.5)


def test_kappa_ci_deterministic_and_bounds():
    a = ["STALE", "BLENDED", "CORRECT_CURRENT", "STALE"] * 10
    b = ["STALE", "STALE", "CORRECT_CURRENT", "OTHER_ERROR"] * 10
    lo, hi = kappa_ci(a, b, n_boot=300, seed=1)
    assert -1.0 <= lo <= hi <= 1.0
    assert kappa_ci(a, b, n_boot=300, seed=1) == (lo, hi)


def test_kappa_ci_empty():
    assert kappa_ci([], [], n_boot=100) is None
    assert kappa_ci(["STALE"], ["STALE"], n_boot=0) is None


def test_main_writes_json(labels_dir, tmp_path):
    out = tmp_path / "out" / "iaa.json"
    assert main(["--labels-dir", str(labels_dir), "--out", str(out), "--bootstrap", "50"]) == 0
    assert json.loads(out.read_text(encoding="utf-8"))["n"] == 4


def test_main_no_overlap(tmp_path):
    _write(tmp_path / "TV1.jsonl", [_row("H1", "TV1", "STALE")])
    assert main(["--labels-dir", str(tmp_path), "--out", str(tmp_path / "x.json")]) == 1
