from app.services.retrieval import reciprocal_rank_fusion

def test_rrf_rewards_documents_ranked_high_in_both_lists():
    scores=reciprocal_rank_fusion([['doc_a','doc_b','doc_c'],['doc_b','doc_a','doc_c']],k=60)
    assert scores['doc_a'] > scores['doc_c']
    assert scores['doc_b'] > scores['doc_c']

def test_rrf_formula_matches_manual_calculation():
    assert abs(reciprocal_rank_fusion([['doc_x']],k=60)['doc_x']-(1/61))<1e-9
