"""
Индексация документов в Qdrant: тексты -> чанки -> эмбеддинги -> запись в коллекцию.
"""
from __future__ import annotations

import time

from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from tqdm import tqdm

from chunking import chunk_file

from config.config import (
    DOCS_PATH,
    EMBEDDING_BATCH_SIZE,
    QDRANT_COLLECTION,
    QDRANT_HOST,
    QDRANT_PORT,
    QDRANT_UPSERT_BATCH_SIZE,
)

from embeddings import get_embeddings


def index_chunks(
    chunks: list[dict],
    collection: str = QDRANT_COLLECTION,
    host: str | None = None,
    port: int | None = None,
) -> None:
    """
    Удаляет старую коллекцию, создаёт новую, получает эмбеддинги для чанков, записывает точки в Qdrant.

    :params:
        :chunks: список чанков
        :collection: имя коллекции
        :host: Qdrant хост
        :port: Qdrant порт
    """
    host = host or QDRANT_HOST
    port = port or QDRANT_PORT
    client = QdrantClient(host=host, port=port)

    if not chunks:
        return

    texts = [c["text"] for c in chunks]
    all_vectors = []
    num_batches = (len(texts) + EMBEDDING_BATCH_SIZE - 1) // EMBEDDING_BATCH_SIZE
    for i in tqdm(range(0, len(texts), EMBEDDING_BATCH_SIZE), desc="Эмбеддинги", unit="батч", total=num_batches):
        batch = texts[i : i + EMBEDDING_BATCH_SIZE]
        vectors = get_embeddings(batch)
        all_vectors.extend(vectors)

    vector_size = len(all_vectors[0])
    tqdm.write(f"Размерность вектора: {vector_size}")

    collections = client.get_collections().collections
    if any(c.name == collection for c in collections):
        tqdm.write(f"Удаление старой коллекции {collection!r}...")
        client.delete_collection(collection)
    client.create_collection(
        collection_name=collection,
        vectors_config=VectorParams(size=vector_size, distance=Distance.COSINE),
    )

    points = [
        PointStruct(
            id=c["chunk_id"],
            vector=all_vectors[i],
            payload={
                "text": c["text"],
                "chunk_id": c["chunk_id"],
                **({"source": c["source"]} if c.get("source") else {}),
            },
        )
        for i, c in enumerate(chunks)
    ]
    print(points)
    max_retries = 3
    for start in tqdm(
        range(0, len(points), QDRANT_UPSERT_BATCH_SIZE),
        desc="Запись в Qdrant",
        unit="батч",
    ):
        batch_points = points[start : start + QDRANT_UPSERT_BATCH_SIZE]
        for attempt in range(max_retries):
            try:
                client.upsert(collection_name=collection, points=batch_points)
                break
            except Exception as e:
                if attempt < max_retries - 1:
                    time.sleep(2 ** (attempt + 1))
                else:
                    raise RuntimeError(f"Qdrant upsert после {max_retries} попыток: {e}") from e
        
    tqdm.write(f"Построена веркторая база {collection}")



if __name__ == "__main__":
    ch = chunk_file(DOCS_PATH)
    print(f"Загружено чанков из docs: {len(ch)}")
    ind = index_chunks(chunks=ch, host=QDRANT_HOST, port=QDRANT_PORT)
