from qdrant_client import QdrantClient
from config.config import SCORE_THRESHOLD, SEARCH_TOP_K, QDRANT_COLLECTION, QDRANT_HOST, QDRANT_PORT
from .embeddings import get_embeddings

def search(
    query: str,
    top_k: int = SEARCH_TOP_K,
    score_threshold: float = SCORE_THRESHOLD,
    collection: str = QDRANT_COLLECTION,
) -> tuple[list[dict], bool]:
    """
    Поиск по запросу в Qdrant.
    :return: (список чанков с text, chunk_id, score), no_answer (True если нет релевантных)
    """
    client = QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT)

    [query_vector] = get_embeddings([query])
    response = client.query_points(
        collection_name=collection,
        query=query_vector,
        limit=top_k,
        with_payload=True,
    )
    results = response.points if hasattr(response, "points") else []

    out = []
    for r in results:
        payload = r.payload or {}
        out.append({
            "text": payload.get("text", ""),
            "chunk_id": payload.get("chunk_id", r.id),
            "score": r.score
        })

    no_answer = not out or (out and out[0]["score"] < score_threshold)
    top_score = out[0]["score"] if out else None
    print(
        f"[search_qdrant] Найдено {len(out)} чанков, top_score={top_score}, "
        f"no_answer={no_answer}"
    )
    return out, no_answer
  