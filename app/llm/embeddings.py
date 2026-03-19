"""Получение эмбеддингов через OpenAI-совместимый API."""
from __future__ import annotations

import ollama


def get_embeddings(texts):
    """
    Возвращает эмбеддинги для списка текстов.

    :params:
        :texts: список строк
    """
    try:
        for i, d in enumerate(texts):
            response = ollama.embed(model="qwen3-embedding:4b", input=texts)
            embeddings = response["embeddings"]
            return embeddings
    except Exception as e:
        err_str = str(e).lower()
        raise RuntimeError(f"Embeddings API: {e}") from e