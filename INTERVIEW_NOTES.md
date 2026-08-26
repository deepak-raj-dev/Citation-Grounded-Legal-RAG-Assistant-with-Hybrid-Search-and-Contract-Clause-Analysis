# Interview Notes

1. **RAG vs fine-tuning**: RAG keeps knowledge external, updatable, and citable. Fine-tuning is costlier to update and does not naturally provide source grounding.
2. **Chunking choice**: legal text has natural section/clause structure, so preserving it improves retrieval quality and citations.
3. **Hybrid search**: dense retrieval finds semantic matches; sparse retrieval catches exact section numbers and act names.
4. **RRF math**: score of a document is `sum(1 / (k + rank))` across ranked lists; this avoids brittle score normalization.
5. **Reranking**: cross-encoder compares query and chunk jointly, improving precision on the final shortlist.
6. **Faithfulness**: checks whether generated claims are actually supported by retrieved context.
7. **Context precision**: measures how much of retrieved context is relevant.
8. **Context recall**: measures whether retrieval captured enough information to answer fully.
9. **Hallucination control**: strict prompt + low-temperature generation + low-confidence abstention gate.
10. **Why Celery**: ingestion is CPU-heavy and long-running, so it belongs outside the request-response cycle.
11. **Why Qdrant**: strong hybrid vector support with metadata filtering in one self-hosted system.
12. **Failure modes**: weak extraction from PDFs, missed retrieval, bad threshold tuning, and chunk boundary fragmentation.
