import json

from scripts.judge_w5_summary import load_judge_rows, summarize


def _write(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")


def _human(labels):
    return {k: {"label": v, "all": [v]} for k, v in labels.items()}


def test_perfect_judge_gives_kappa_one_and_zero_bias(tmp_path):
    d = tmp_path / "mistral-nemo-12b"
    _write(d / "tv1_v0.3/C0/qwen-7b.jsonl", [
        {"question_id": "A-1", "label": "STALE", "source": "llm_judge"},
        {"question_id": "A-2", "label": "CORRECT_CURRENT", "source": "llm_judge"},
        {"question_id": "A-3", "label": "BLENDED", "source": "llm_judge"},
        {"question_id": "A-4", "label": "CORRECT_CURRENT", "source": "auto"},
    ])
    _write(d / "tv1_v0.3/C2/qwen-7b.jsonl", [
        {"question_id": "A-1", "label": "STALE", "source": "llm_judge"},
        {"question_id": "A-2", "label": "NEEDS_JUDGE", "source": "llm_judge"},
    ])
    human = _human({("A-1", "qwen-7b", "C0"): "STALE", ("A-2", "qwen-7b", "C0"): "CORRECT_CURRENT",
                    ("A-3", "qwen-7b", "C0"): "BLENDED"})
    res = summarize(load_judge_rows(d), human, n_boot=50)

    assert res["agreement"]["all"]["n"] == 3
    assert res["agreement"]["all"]["kappa5"]["kappa"] == 1.0
    c0 = next(r for r in res["rates"] if r["config"] == "C0")
    assert c0["judge_SRplus"] == 0.5 and c0["bias_SRplus_pp"] == 0.0
    c2 = next(r for r in res["rates"] if r["config"] == "C2")
    # nhãn không đọc được: cận dưới không lỗi thời, cận trên lỗi thời
    assert c2["judge_n_unparsed"] == 1
    assert c2["judge_SRplus"] == 0.5 and c2["judge_SRplus_upper"] == 1.0
    assert "bias_SRplus_pp" not in c2


def test_disagreeing_judge_is_counted_in_confusion(tmp_path):
    d = tmp_path / "j"
    _write(d / "pilot_80_v0.3/C4/gemini-flash.jsonl", [
        {"question_id": "P-1", "label": "CORRECT_CURRENT", "source": "llm_judge"},
        {"question_id": "P-2", "label": "STALE", "source": "llm_judge"},
    ])
    human = _human({("P-1", "gemini-flash", "C4"): "STALE", ("P-2", "gemini-flash", "C4"): "STALE"})
    res = summarize(load_judge_rows(d), human, n_boot=20)
    assert res["agreement"]["all"]["agree"] == 1
    assert res["confusion_human_to_judge"] == {"STALE->CORRECT_CURRENT": 1, "STALE->STALE": 1}
    c4 = res["rates"][0]
    assert c4["human_SRplus"] == 1.0 and c4["bias_SRplus_pp"] == -50.0


def test_paired_mcnemar_matches_questions_across_configs(tmp_path):
    d = tmp_path / "j"
    _write(d / "tv1_v0.3/C0/qwen-7b.jsonl", [
        {"question_id": "A-1", "label": "STALE", "source": "auto"},
        {"question_id": "A-2", "label": "BLENDED", "source": "llm_judge"},
        {"question_id": "A-3", "label": "CORRECT_CURRENT", "source": "auto"},
    ])
    _write(d / "tv1_v0.3/C2/qwen-7b.jsonl", [
        {"question_id": "A-1", "label": "CORRECT_CURRENT", "source": "auto"},
        {"question_id": "A-2", "label": "STALE", "source": "llm_judge"},
        {"question_id": "A-3", "label": "STALE", "source": "llm_judge"},
    ])
    res = summarize(load_judge_rows(d), {}, n_boot=10)
    (p,) = res["paired_SRplus"]
    assert (p["from"], p["to"], p["n"]) == ("C0", "C2", 3)
    assert p["stale_only_from"] == 1 and p["stale_only_to"] == 1
    assert p["p_mcnemar"] == 1.0
