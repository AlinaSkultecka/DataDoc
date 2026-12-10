import pytest
from src.evaluation.evaluation import precision_at_k, hit_rate_at_k, reciprocal_rank, article_coverage

@pytest.mark.parametrize("values,expected", [([],0), ([True,False,True],2/3), ([False],0)])
def test_precision(values, expected):
    assert precision_at_k(values) == pytest.approx(expected)

@pytest.mark.parametrize("retrieved,expected,hit,rank,coverage", [
    ([],["A"],0,0,0), (["X","A","A"],["A","B"],1,0.5,0.5),
    (["A","B"],["A","A","B"],1,1,1), (["A"],[],0,0,0)])
def test_article_metrics(retrieved, expected, hit, rank, coverage):
    assert hit_rate_at_k(retrieved, expected) == hit
    assert reciprocal_rank(retrieved, expected) == rank
    assert article_coverage(retrieved, expected) == coverage
