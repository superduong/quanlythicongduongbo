"""Qdrant vector store for RAG."""

from uuid import UUID

from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams

from rcpm_common.config import get_settings

VECTOR_SIZE = 1536


def get_qdrant() -> QdrantClient:
    settings = get_settings()
    return QdrantClient(url=settings.qdrant_url, api_key=settings.qdrant_api_key or None)


def collection_name(project_id: UUID, doc_type: str) -> str:
    return f"{doc_type}_{str(project_id).replace('-', '_')}"


def ensure_collection(client: QdrantClient, name: str) -> None:
    collections = [c.name for c in client.get_collections().collections]
    if name not in collections:
        client.create_collection(
            collection_name=name,
            vectors_config=VectorParams(size=VECTOR_SIZE, distance=Distance.COSINE),
        )


async def upsert_documents(
    project_id: UUID,
    doc_type: str,
    documents: list[dict],
    embeddings: list[list[float]],
) -> int:
    client = get_qdrant()
    coll = collection_name(project_id, doc_type)
    ensure_collection(client, coll)

    points = [
        PointStruct(
            id=hash(f"{doc['id']}") % (2**63),
            vector=emb,
            payload={"text": doc["text"], "metadata": doc.get("metadata", {})},
        )
        for doc, emb in zip(documents, embeddings)
    ]
    client.upsert(collection_name=coll, points=points)
    return len(points)


def search(project_id: UUID, doc_type: str, query_vector: list[float], limit: int = 5) -> list[dict]:
    client = get_qdrant()
    coll = collection_name(project_id, doc_type)
    try:
        results = client.search(collection_name=coll, query_vector=query_vector, limit=limit)
        return [{"text": r.payload.get("text"), "score": r.score, "metadata": r.payload.get("metadata")} for r in results]
    except Exception:
        return []
