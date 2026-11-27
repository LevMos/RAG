from __future__ import annotations

from core.storage import SearchResult


MAX_CONTEXT_PREVIEW = 420


def format_context(results: list[SearchResult]) -> str:
    blocks = []
    for index, result in enumerate(results, start=1):
        preview = _compact(result.text)
        score = "" if result.score >= 0.999 else f" | score={result.score:.3f}"
        blocks.append(
            f"{index}. {result.document_title} | фрагмент {result.chunk_index + 1}{score}\n"
            f"{preview}"
        )
    return "\n\n".join(blocks)


def _compact(text: str) -> str:
    compact = " ".join(text.split())
    if len(compact) <= MAX_CONTEXT_PREVIEW:
        return compact
    return compact[:MAX_CONTEXT_PREVIEW].rstrip() + "..."
