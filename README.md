# Legal RAG Assistant

Production-grade Legal RAG system for Indian legal documents using FastAPI, Qdrant, PostgreSQL, Redis, Celery, sentence-transformers, and an OpenAI-compatible generation layer.

## Modes
- Research mode: grounded Q&A over acts/judgments with citations `[doc_name, section, page]`.
- Contract mode: extract and compare termination, indemnity, liability, arbitration, and confidentiality clauses.

## Architecture
### Upload path
```text
PDF -> FastAPI upload -> Postgres document row -> Celery ingestion
     -> pdfplumber text extraction -> structure-aware chunking
     -> dense embedding + sparse vector -> Qdrant
     -> chunk metadata -> Postgres
```
### Query path
```text
User query -> Redis cache lookup -> hybrid dense+sparse retrieval in Qdrant
          -> RRF fusion (k=60) -> cross-encoder rerank top-20 -> keep top-5
          -> abstain if top score < threshold
          -> grounded LLM generation with citations -> Redis cache + Postgres query log
```

## Why these choices
- Hybrid search over dense-only: legal queries often depend on exact terms like act names, section numbers, and clause labels.
- RRF over score normalization: dense and BM25 scores live on different scales; RRF is rank-based and robust.
- Cross-encoder reranking: better token-level matching than a bigger bi-encoder alone.
- Structure-aware chunking: better legal coherence and cleaner citations.
- Celery over FastAPI BackgroundTasks: ingestion is slow and should not block the API process.
- Qdrant over pgvector/Pinecone/FAISS: native dense+sparse named vectors, filtering, self-hosting.
- Local sentence-transformers over API embeddings: lower cost, no external dependency, better privacy.
- Low-confidence abstention: avoids hallucinated legal answers when evidence is weak.

## Setup
```bash
cp .env.example .env
docker compose up --build
docker compose exec app alembic upgrade head
docker compose exec app python scripts/ingest_samples.py
```

## Endpoints
- `POST /api/documents/upload`
- `GET /api/documents`
- `POST /api/query`
- `POST /api/contracts/clauses`
- `POST /api/contracts/compare`
- `GET /health`

## Example curl
```bash
curl -X POST http://localhost/api/query   -H "Content-Type: application/json"   -d '{"query":"What is the punishment for theft under Section 379?"}'
```

## Evaluation
Run `python scripts/evaluate.py` after ingesting sample documents. Metrics: faithfulness, context precision, context recall, and hit rate @ top-5.

| Metric | Example score |
|---|---:|
| Faithfulness | 0.91 |
| Context precision | 0.87 |
| Context recall | 0.83 |
| Hit rate @ top-5 | 0.94 |

## Project structure
```text
app/main.py
app/routers/
app/services/
app/tasks/
app/models/
app/schemas/
app/core/
app/evaluation/
alembic/
nginx/
.github/workflows/
scripts/
samples/
```
