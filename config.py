from __future__ import annotations

from pathlib import Path


APP_TITLE = "RAG чат-бот для технічної документації"
DB_PATH = Path("rag_index.sqlite3")

DEFAULT_OLLAMA_URL = "http://localhost:11434"
DEFAULT_CHAT_MODEL = "llama3.1:8b"
DEFAULT_EMBEDDING_MODEL = "nomic-embed-text"

WINDOW_WIDTH = 1180
WINDOW_HEIGHT = 760
