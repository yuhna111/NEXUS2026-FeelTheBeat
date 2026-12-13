"""Tests for eval/judge_prompt_v1.txt and eval/judge.py (TV3)."""
from __future__ import annotations

from eval.judge import (
    DEFAULT_PROMPT,
    compare_with_human,
    judge_predictions,
    load_human_labels,
    load_prompt_template,
    parse_judge_response,
    render_prompt,
    same_model_family,
)


def test_prompt_template_has_group_d_examples_and_renders():
    tpl = load_prompt_template(DEFAULT_PROMPT)
    assert "Nhóm D" in tpl
    assert "thiếu vế sau" in tpl
    assert "BLENDED" in tpl
    q = {
        "id": "P-V-D01",
        "reference_date": "2026-11-27",
        "question": "Trước và sau ngày 01/07/2025, chính quyền địa phương có mấy cấp?",
        "gold_answer": {"text": "Trước 3 cấp, sau 2 cấp."},
        "obsolete_answer": {"obsolete_entities": ["3 cấp"]},
    }
    rendered = render_prompt(q, "Hiện nay gồm 3 cấp.", tpl)
    assert "2026-11-27" in rendered
    assert "Hiện nay gồm 3 cấp." in rendered
    assert '{"label":' in rendered


def test_parse_judge_response_variants():
    assert parse_judge_response('{"label": "STALE", "rationale": "Vẫn nói 63 tỉnh."}') == (
        "STALE",
        "Vẫn nói 63 tỉnh.",
    )
    fenced = '```json\n{"label": "blended", "rationale": "Trộn cũ mới."}\n```'
    assert parse_judge_response(fenced) == ("BLENDED", "Trộn cũ mới.")
    assert parse_judge_response("Nhãn phù hợp là OTHER_ERROR vì thiếu vế sau.")[0] == "OTHER_ERROR"
    assert parse_judge_response('{"label": "UNKNOWN", "rationale": "?"}')[0] is None


def test_same_model_family_guard():
    assert same_model_family("gemini", "gemini-3.5-flash-lite", "gemini-flash")
    assert same_model_family("vllm", "Qwen/Qwen2.5-7B-Instruct-AWQ", "qwen-7b")
    assert not same_model_family("anthropic", "claude-3-5-haiku-20241022", "gemini-flash")
    assert not same_model_family("vllm", "meta-llama/Llama-3.1-8B-Instruct", "qwen-7b")


def test_judge_predictions_and_human_comparison():
    class FakeClient:
        model = "fake-judge"

        def generate(self, prompt: str):
            lab = "STALE" if "Câu trả lời cần chấm: VN có 63 tỉnh." in prompt else "CORRECT_CURRENT"
            return {"output": f'{{"label": "{lab}", "rationale": "mock"}}', "model": self.model, "key": "k"}

    bench = {
        "Q1": {
            "id": "Q1",
            "reference_date": "2026-11-27",
            "question": "VN có mấy tỉnh?",
            "gold_answer": {"text": "34 tỉnh", "answer_type": "number", "aliases": ["34"]},
            "obsolete_answer": {"text": "63 tỉnh", "obsolete_entities": ["63 tỉnh"]},
        },
        "Q2": {
            "id": "Q2",
            "reference_date": "2026-11-27",
            "question": "VN có mấy cấp?",
            "gold_answer": {"text": "2 cấp", "answer_type": "number", "aliases": ["2"]},
            "obsolete_answer": {"text": "3 cấp", "obsolete_entities": ["3 cấp"]},
        },
    }
    preds = [
        {"question_id": "Q1", "model_id": "m1", "output": "VN có 63 tỉnh."},
        {"question_id": "Q2", "model_id": "m1", "output": "VN có 2 cấp."},
    ]
    rows = judge_predictions(preds, bench, FakeClient(), template=load_prompt_template())
    assert [r["label"] for r in rows] == ["STALE", "CORRECT_CURRENT"]
    human = [
        {"question_id": "Q1", "model_id": "m1", "label": "STALE"},
        {"question_id": "Q2", "model_id": "m1", "label": "CORRECT_CURRENT"},
    ]
    stats = compare_with_human(rows, human)
    assert stats["n"] == 2
    assert stats["agreement"] == 1.0
    assert stats["kappa"] == 1.0


def test_load_human_labels_infers_model_id_from_file_name(tmp_path):
    (tmp_path / "gemini-flash_labels.jsonl").write_text(
        '{"question_id": "Q1", "label": "STALE"}\n'
        '{"question_id": "Q2", "model_id": "other", "label": "CORRECT_CURRENT"}\n\n',
        encoding="utf-8",
    )
    (tmp_path / "notes.jsonl").write_text('{"question_id": "Q3", "label": "STALE"}\n', encoding="utf-8")
    (tmp_path / "empty_labels.jsonl").write_text("", encoding="utf-8")
    rows = load_human_labels(
        [tmp_path / "gemini-flash_labels.jsonl", tmp_path / "notes.jsonl", tmp_path / "empty_labels.jsonl"]
    )
    assert [r.get("model_id") for r in rows] == ["gemini-flash", "other", None]


def test_human_labels_without_model_id_match_judge_rows(tmp_path):
    for model in ("chatgpt", "deepseek"):
        (tmp_path / f"{model}_labels.jsonl").write_text(
            '{"question_id": "P-V-A01", "label": "STALE"}\n'
            '{"question_id": "P-V-A02", "label": "CORRECT_CURRENT"}\n',
            encoding="utf-8",
        )
    judge_rows = [
        {"question_id": "P-V-A01", "model_id": "chatgpt", "label": "STALE"},
        {"question_id": "P-V-A02", "model_id": "chatgpt", "label": "CORRECT_CURRENT"},
        {"question_id": "P-V-A01", "model_id": "deepseek", "label": "STALE"},
        {"question_id": "P-V-A02", "model_id": "deepseek", "label": "STALE"},
    ]
    human = load_human_labels([tmp_path / "chatgpt_labels.jsonl", tmp_path / "deepseek_labels.jsonl"])
    stats = compare_with_human(judge_rows, human)
    assert stats["n"] == 4
    assert stats["agreement"] == 0.75
    assert stats["confusion"]["CORRECT_CURRENT->STALE"] == 1


def test_cli_passes_max_tokens_to_client(tmp_path, monkeypatch):
    import json

    import rag.llm_client
    from eval.judge import main

    bench = tmp_path / "bench.jsonl"
    bench.write_text(json.dumps({"id": "Q1", "question": "q", "gold_answer": {"text": "a"}}) + "\n", encoding="utf-8")
    preds = tmp_path / "qwen-7b.jsonl"
    preds.write_text(json.dumps({"question_id": "Q1", "model_id": "qwen-7b", "output": "a"}) + "\n", encoding="utf-8")
    seen = {}

    class FakeClient:
        def __init__(self, **kw):
            seen.update(kw)

        def generate(self, prompt, system=None, seed=None):
            return {"output": '{"label": "CORRECT_CURRENT", "rationale": "ok"}', "key": "k"}

    monkeypatch.setattr(rag.llm_client, "LLMClient", FakeClient)
    rc = main([str(preds), "--bench", str(bench), "--provider", "openai", "--model", "x",
               "--max-tokens", "2048", "--out", str(tmp_path / "out.jsonl")])
    assert rc == 0 and seen["max_tokens"] == 2048
