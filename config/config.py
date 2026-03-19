import os
from dotenv import load_dotenv

load_dotenv()

telegram_bot_token = os.getenv("TELEGRAM_BOT_TOKEN")
db_path = os.getenv("DATABASE_URL")
ollama_api_key = os.getenv("OLLAMA_API_KEY")

DOCS_PATH = "docs/hat.txt"

# Эмбеддинги; переменные в .env
EMBEDDING_BASE_URL = os.getenv("EMBEDDING_URL", "http://localhost:1234/v1")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "local")

# Индексация: батчи и чанкование
EMBEDDING_BATCH_SIZE = int(os.getenv("EMBEDDING_BATCH_SIZE", "100"))
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "500"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "50"))
CHUNK_SEPARATOR = (os.getenv("CHUNK_SEPARATOR"))

# Qdrant
QDRANT_HOST = os.getenv("QDRANT_HOST", "localhost")
QDRANT_PORT = int(os.getenv("QDRANT_PORT", "6333"))
QDRANT_COLLECTION = os.getenv("QDRANT_COLLECTION", "documents")
QDRANT_UPSERT_BATCH_SIZE = int(os.getenv("QDRANT_UPSERT_BATCH_SIZE", "100"))

# Поиск (RAG)
SEARCH_TOP_K = int(os.getenv("SEARCH_TOP_K", "3"))
SCORE_THRESHOLD = float(os.getenv("SCORE_THRESHOLD", "0.5"))
