from app.services.generation import is_confident, ABSTAIN_MESSAGE, generate_answer
from app.core.config import get_settings
settings=get_settings()
def test_is_confident_true_above_threshold(): assert is_confident([({'text':'x'}, settings.rerank_score_threshold+0.5)]) is True
def test_is_confident_false_below_threshold(): assert is_confident([({'text':'x'}, settings.rerank_score_threshold-0.05)]) is False
def test_generate_answer_abstains_without_calling_llm(): assert generate_answer('q',[({'text':'weak'},0.0)]) == ABSTAIN_MESSAGE
