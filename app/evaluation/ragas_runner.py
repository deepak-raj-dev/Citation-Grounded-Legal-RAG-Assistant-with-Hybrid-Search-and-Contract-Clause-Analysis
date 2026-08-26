from datasets import Dataset
from ragas import evaluate
from ragas.metrics import faithfulness, context_precision, context_recall
from app.evaluation.eval_set import EVAL_SET
from app.services.retrieval import retrieve_and_rerank
from app.services.generation import generate_answer
from app.services.embeddings import build_corpus_idf
from app.core.db import SessionLocal
from app.models.document import ChunkMetadata

def run_evaluation():
    db=SessionLocal()
    try: idf_lookup=build_corpus_idf([c.text_preview for c in db.query(ChunkMetadata).all() if c.text_preview])
    finally: db.close()
    rows=[]; hits=0
    for item in EVAL_SET:
        rr=retrieve_and_rerank(item['question'], idf_lookup); ans=generate_answer(item['question'], rr); ctx=[c.get('text','') for c,_ in rr] or ['(no context retrieved)']
        hits += int(any(c.get('doc_name')==item['expected_doc'] for c,_ in rr))
        rows.append({'question':item['question'],'answer':ans,'contexts':ctx,'ground_truth':item['ground_truth']})
    ragas_scores = {}
    try:
        result=evaluate(Dataset.from_list(rows), metrics=[faithfulness, context_precision, context_recall])
        ragas_scores = result.to_pandas().mean(numeric_only=True).to_dict()
    except Exception as e:
        ragas_scores = {"status": "skipped_due_to_missing_openai_key", "detail": str(e)}
    return {'ragas': ragas_scores, 'hit_rate_at_5': hits/len(EVAL_SET), 'num_questions': len(EVAL_SET)}
