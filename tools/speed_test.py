from __future__ import annotations

import time
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from core.ollama import OllamaClient


PROMPT = """
Контекст: Документ описує локальну систему моніторингу серверів. У ньому є компоненти Agent Service, Monitoring API, SQLite Storage, Desktop Dashboard і Alert Manager.
Питання: Що тут описано?
Відповідь українською коротко:
""".strip()


def main() -> None:
    for model in ["qwen2.5:0.5b", "qwen2.5:1.5b", "llama3.1:8b"]:
        client = OllamaClient("http://localhost:11434", model, "nomic-embed-text")
        start = time.time()
        answer = client.generate(PROMPT)
        print(f"{model}: {time.time() - start:.2f}s")
        print(answer)
        print()


if __name__ == "__main__":
    main()
