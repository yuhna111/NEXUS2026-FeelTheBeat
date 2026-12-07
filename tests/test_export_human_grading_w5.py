from scripts.export_human_grading_w5 import ANNOTATORS, assign


def _items(n):
    return [{"question_id": f"Q{i}", "model_id": "m", "config": "C0"} for i in range(n)]


def test_assign_overlap_two_distinct_annotators_and_balanced():
    items = _items(300)
    batches = assign(items, seed=1, overlap=0.1)
    assert sum(len(it["annotators"]) == 2 for it in items) == 30
    assert all(len(set(it["annotators"])) == len(it["annotators"]) for it in items)
    assert sum(len(b) for b in batches.values()) == 330
    sizes = [len(batches[a]) for a in ANNOTATORS]
    assert max(sizes) - min(sizes) <= 30
    assert len({it["code"] for it in items}) == 300


def test_assign_is_deterministic():
    a, b = _items(50), _items(50)
    assign(a, seed=7, overlap=0.1)
    assign(b, seed=7, overlap=0.1)
    assert [(x["question_id"], x["code"], x["annotators"]) for x in a] == [(x["question_id"], x["code"], x["annotators"]) for x in b]
