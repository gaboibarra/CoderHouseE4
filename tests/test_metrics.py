import pytest
from metrics import precision_recall_at_k, summarize


def test_full_recall_single_relevant():
    p, r = precision_recall_at_k(["a", "b", "c", "d", "e"], {"a"})
    assert p == 0.2 and r == 1


def test_no_hits():
    assert precision_recall_at_k(["a", "b"], {"z"}) == (0, 0)


def test_two_relevant():
    assert precision_recall_at_k(["a", "b", "c", "d", "e"], {"b", "d"}) == (0.4, 1)


def test_recall_unique_sources_even_if_multiple_chunks():
    assert precision_recall_at_k(["a", "a", "b", "c", "d"], {"a", "b"}) == (0.6, 1)


def test_empty_gold_rejected():
    with pytest.raises(ValueError):
        precision_recall_at_k(["a"], set())


def test_macro():
    result = summarize([{"precision_at_5": 0.2, "recall_at_5": 1.0},
                        {"precision_at_5": 0.4, "recall_at_5": 0.5}])
    assert result["precision_at_5_macro"] == 0.3
    assert result["recall_at_5_macro"] == 0.75
