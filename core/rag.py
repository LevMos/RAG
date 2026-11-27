from __future__ import annotations

from pathlib import Path
from typing import Callable

from core.documents import load_document, split_into_chunks
from core.ollama import OllamaClient
from core.storage import RagStore, SearchResult


QUESTION_CONTEXT_LIMIT = 6
OVERVIEW_CONTEXT_LIMIT = 14
MAX_CONTEXT_CHARS_PER_CHUNK = 700
ProgressCallback = Callable[[int, int, str], None]


class RagService:
    def __init__(self, store: RagStore, client: OllamaClient) -> None:
        self.store = store
        self.client = client

    def ingest(self, path: str | Path, progress: ProgressCallback | None = None) -> tuple[str, int]:
        document = load_document(path)
        chunks = split_into_chunks(document.text)
        if not chunks:
            raise ValueError("Не вдалося створити фрагменти документа.")

        total = len(chunks)
        embeddings = []
        if progress:
            progress(0, total, f"Підготовлено {total} фрагмент(ів): {document.title}")

        for index, chunk in enumerate(chunks, start=1):
            if progress:
                progress(index - 1, total, f"Індексація {document.title}: фрагмент {index}/{total}")
            try:
                embeddings.append(self.client.embed(chunk))
            except Exception as exc:
                raise RuntimeError(
                    f"Не вдалося проіндексувати фрагмент {index} з документа {document.title}: {exc}"
                ) from exc
            if progress:
                progress(index, total, f"Індексація {document.title}: фрагмент {index}/{total}")

        self.store.add_document(str(document.path), document.title, chunks, embeddings)
        return document.title, total

    def answer(self, question: str) -> tuple[str, list[SearchResult]]:
        question = question.strip()
        if not question:
            raise ValueError("Введіть питання.")

        if _is_overview_question(question):
            results = self.store.representative_chunks(limit=OVERVIEW_CONTEXT_LIMIT)
            if not results:
                raise ValueError("Індекс порожній або контекст не знайдено.")
            prompt = self._build_overview_prompt(question, results)
            return self.client.generate(prompt), results

        query_embedding = self.client.embed(question)
        results = self.store.search(query_embedding, limit=QUESTION_CONTEXT_LIMIT)
        if not results:
            raise ValueError("Індекс порожній або релевантний контекст не знайдено.")

        prompt = self._build_question_prompt(question, results)
        return self.client.generate(prompt), results

    @staticmethod
    def _build_question_prompt(question: str, results: list[SearchResult]) -> str:
        context = _format_context(results)
        return f"""
Ти асистент для аналізу технічної документації.
Користувач дав конкретну задачу. Виконай саме її, не обмежуй відповідь описом джерел.
Використай наведений контекст як матеріал для аналізу.
Відповідай українською, структуровано і по суті.
Якщо потрібно, узагальнюй і роби висновки.

Контекст:
{context}

Задача користувача:
{question}

Відповідь:
""".strip()

    @staticmethod
    def _build_overview_prompt(question: str, results: list[SearchResult]) -> str:
        context = _format_context(results)
        return f"""
Ти аналізуєш технічний документ.
Користувач просить виділити основні частини/фрагменти файлу.
Не відповідай фразами про те, що бачиш джерела. Не копіюй випадкові речення.
Зроби саме аналіз документа: знайди тему, мету, структуру, ключові розділи, технічні компоненти, практичні результати і висновки.
Використай весь наведений контекст як матеріал, але відповідь сформуй своїми словами.

Формат відповіді:
1. Про що документ
2. Основні частини документа
3. Ключові технічні моменти
4. Що можна винести з документа

Контекст з різних частин документа:
{context}

Задача користувача:
{question}

Відповідь:
""".strip()


def _is_overview_question(question: str) -> bool:
    normalized = question.lower()
    markers = [
        "основн",
        "головн",
        "ключов",
        "важлив",
        "частин",
        "фрагмент",
        "момент",
        "структур",
        "про що документ",
        "що в документ",
        "summary",
        "summar",
    ]
    return any(marker in normalized for marker in markers)


def _format_context(results: list[SearchResult]) -> str:
    return "\n\n".join(
        f"[{index}] {result.document_title}, фрагмент {result.chunk_index + 1}\n{_shorten(result.text)}"
        for index, result in enumerate(results, start=1)
    )


def _shorten(text: str) -> str:
    compact = " ".join(text.split())
    if len(compact) <= MAX_CONTEXT_CHARS_PER_CHUNK:
        return compact
    return compact[:MAX_CONTEXT_CHARS_PER_CHUNK].rstrip() + "..."
