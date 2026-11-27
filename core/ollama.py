from __future__ import annotations

import requests
from requests import HTTPError, Timeout


CHECK_TIMEOUT = 10
EMBED_TIMEOUT = 300
GENERATE_TIMEOUT = 900


class OllamaClient:
    def __init__(self, base_url: str, chat_model: str, embedding_model: str) -> None:
        self.base_url = base_url.rstrip("/")
        self.chat_model = chat_model.strip()
        self.embedding_model = embedding_model.strip()

    def check(self) -> None:
        response = requests.get(f"{self.base_url}/api/tags", timeout=CHECK_TIMEOUT)
        response.raise_for_status()

    def embed(self, text: str) -> list[float]:
        prompt = text[:1800]
        try:
            return self._embed_new_api(prompt)
        except HTTPError:
            return self._embed_legacy_api(prompt)

    def generate(self, prompt: str) -> str:
        try:
            response = requests.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.chat_model,
                    "prompt": prompt,
                    "stream": False,
                    "keep_alive": "10m",
                    "options": {
                        "temperature": 0.1,
                        "num_ctx": 4096,
                        "num_predict": 380,
                    },
                },
                timeout=GENERATE_TIMEOUT,
            )
        except Timeout as exc:
            raise TimeoutError("Ollama не встигла згенерувати відповідь. Спробуйте легшу модель.") from exc

        response.raise_for_status()
        data = response.json()
        answer = data.get("response", "")
        if not answer:
            raise RuntimeError("Ollama не повернула відповідь.")
        return str(answer).strip()

    def _embed_new_api(self, prompt: str) -> list[float]:
        response = requests.post(
            f"{self.base_url}/api/embed",
            json={"model": self.embedding_model, "input": prompt},
            timeout=EMBED_TIMEOUT,
        )
        response.raise_for_status()
        data = response.json()
        embeddings = data.get("embeddings")
        if isinstance(embeddings, list) and embeddings and isinstance(embeddings[0], list):
            return [float(value) for value in embeddings[0]]
        raise RuntimeError("Ollama не повернула embedding.")

    def _embed_legacy_api(self, prompt: str) -> list[float]:
        response = requests.post(
            f"{self.base_url}/api/embeddings",
            json={"model": self.embedding_model, "prompt": prompt},
            timeout=EMBED_TIMEOUT,
        )
        try:
            response.raise_for_status()
        except HTTPError as exc:
            message = response.text.strip() or str(exc)
            raise RuntimeError(f"Ollama не змогла створити embedding: {message}") from exc

        data = response.json()
        embedding = data.get("embedding")
        if not isinstance(embedding, list):
            raise RuntimeError("Ollama не повернула embedding.")
        return [float(value) for value in embedding]
