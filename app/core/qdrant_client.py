from qdrant_client import QdrantClient
from qdrant_client.http import models as qm
from app.core.config import get_settings
settings=get_settings(); qdrant_client=QdrantClient(host=settings.qdrant_host, port=settings.qdrant_port)
def ensure_collection():
    names=[c.name for c in qdrant_client.get_collections().collections]
    if settings.qdrant_collection in names: return
    qdrant_client.create_collection(collection_name=settings.qdrant_collection,vectors_config={"dense": qm.VectorParams(size=settings.dense_dim,distance=qm.Distance.COSINE)},sparse_vectors_config={"sparse": qm.SparseVectorParams(index=qm.SparseIndexParams(on_disk=False))})
