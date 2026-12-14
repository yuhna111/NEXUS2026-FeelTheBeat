from scripts.c3_sample_w6 import kappa


def test_kappa_perfect_and_chance():
    assert kappa(["A", "B", "A"], ["A", "B", "A"]) == 1.0
    assert abs(kappa(["A", "A", "B", "B"], ["A", "B", "A", "B"])) < 1e-9


def test_kappa_all_same_label_is_nan():
    k = kappa(["A", "A"], ["A", "A"])
    assert k != k
