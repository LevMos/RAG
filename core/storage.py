from __future__ import annotations

import json
import math
import sqlite3
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator


@dataclass(frozen=True)
class SearchResult:
    document_title: str
    chunk_index: int
    text: str
    score: float


class RagStore:
    def __init__(self, db_path: str | Path) -> None:
        self.db_path = Path(db_path)
        self._ensure_schema()

    def add_document(self, path: str, title: str, chunks: list[str], embeddings: list[list[float]]) -> int:
        if len(chunks) != len(embeddings):
            raise ValueError("Кількість фрагментів і embeddings не збігається.")

        with self._connect() as connection:
            cursor = connection.execute(
                "INSERT INTO documents(path, title) VALUES(?, ?)",
                (path, title),
            )
            document_id = int(cursor.lastrowid)
            connection.executemany(
                """
                INSERT INTO chunks(document_id, chunk_index, text, embedding)
                VALUES(?, ?, ?, ?)
                """,
                [
                    (document_id, index, chunk, json.dumps(embedding))
                    for index, (chunk, embedding) in enumerate(zip(chunks, embeddings))
                ],
            )
        return document_id

    def list_documents(self) -> list[tuple[int, str, str, int]]:
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT d.id, d.title, d.path, COUNT(c.id)
                FROM documents d
                LEFT JOIN chunks c ON c.document_id = d.id
                GROUP BY d.id
                ORDER BY d.created_at DESC
                """
            ).fetchall()
        return [(int(row[0]), str(row[1]), str(row[2]), int(row[3])) for row in rows]

    def clear(self) -> None:
        with self._connect() as connection:
            connection.execute("DELETE FROM chunks")
            connection.execute("DELETE FROM documents")

    def representative_chunks(self, limit: int = 8) -> list[SearchResult]:
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT d.id, d.title, c.chunk_index, c.text
                FROM chunks c
                JOIN documents d ON d.id = c.document_id
                ORDER BY d.created_at DESC, d.id DESC, c.chunk_index ASC
                """
            ).fetchall()

        grouped: dict[int, list[tuple[str, int, str]]] = {}
        for document_id, title, chunk_index, text in rows:
            if not _is_low_value_chunk(str(text)):
                grouped.setdefault(int(document_id), []).append((str(title), int(chunk_index), str(text)))

        results: list[SearchResult] = []
        for chunks in grouped.values():
            for title, chunk_index, text in _sample_evenly(chunks, limit):
                results.append(SearchResult(title, chunk_index, text, 1.0))
                if len(results) >= limit:
                    return results
        return results

    def search(self, query_embedding: list[float], limit: int = 5) -> list[SearchResult]:
        query_norm = _norm(query_embedding)
        if query_norm == 0:
            return []

        results: list[SearchResult] = []
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT d.title, c.chunk_index, c.text, c.embedding
                FROM chunks c
                JOIN documents d ON d.id = c.document_id
                """
            ).fetchall()

        for title, chunk_index, text, embedding_json in rows:
            vector = [float(value) for value in json.loads(embedding_json)]
            vector_norm = _norm(vector)
            if vector_norm == 0:
                continue
            score = _dot(query_embedding, vector) / (query_norm * vector_norm)
            results.append(SearchResult(str(title), int(chunk_index), str(text), score))

        results.sort(key=lambda item: item.score, reverse=True)
        return results[:limit]

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        connection = sqlite3.connect(self.db_path)
        connection.execute("PRAGMA foreign_keys = ON")
        try:
            yield connection
            connection.commit()
        finally:
            connection.close()

    def _ensure_schema(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS documents (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    path TEXT NOT NULL,
                    title TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS chunks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    document_id INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
                    chunk_index INTEGER NOT NULL,
                    text TEXT NOT NULL,
                    embedding TEXT NOT NULL
                )
                """
            )


def _sample_evenly(items: list[tuple[str, int, str]], limit: int) -> list[tuple[str, int, str]]:
    if len(items) <= limit:
        return items
    if limit <= 1:
        return [items[0]]

    step = (len(items) - 1) / (limit - 1)
    indexes = []
    for index in range(limit):
        sampled = round(index * step)
        if sampled not in indexes:
            indexes.append(sampled)
    return [items[index] for index in indexes]


def _is_low_value_chunk(text: str) -> bool:
    compact = " ".join(text.split())
    lowered = compact.lower()
    if len(compact) < 120:
        return True
    if "міністерство освіти" in lowered and "університет" in lowered:
        return True
    if "список використаних джерел" in lowered or "references" in lowered:
        return True
    if compact.count("http://") + compact.count("https://") >= 3:
        return True
    return False


def _dot(left: list[float], right: list[float]) -> float:
    return sum(a * b for a, b in zip(left, right))


def _norm(vector: list[float]) -> float:
    return math.sqrt(sum(value * value for value in vector))
