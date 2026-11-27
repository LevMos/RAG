from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path

from docx import Document
from pypdf import PdfReader


SUPPORTED_EXTENSIONS = {".txt", ".md", ".pdf", ".docx"}
MAX_CHUNK_CHARS = 1800


@dataclass(frozen=True)
class LoadedDocument:
    path: Path
    title: str
    text: str


def load_document(path: str | Path) -> LoadedDocument:
    file_path = Path(path)
    suffix = file_path.suffix.lower()

    if suffix not in SUPPORTED_EXTENSIONS:
        supported = ", ".join(sorted(SUPPORTED_EXTENSIONS))
        raise ValueError(f"Непідтримуваний формат файлу. Доступні: {supported}")

    if suffix in {".txt", ".md"}:
        text = file_path.read_text(encoding="utf-8", errors="ignore")
    elif suffix == ".pdf":
        text = _read_pdf(file_path)
    else:
        text = _read_docx(file_path)

    cleaned = clean_text(text)
    if not cleaned:
        raise ValueError("Документ не містить тексту для аналізу.")

    return LoadedDocument(path=file_path, title=file_path.name, text=cleaned)


def clean_text(text: str) -> str:
    normalized = unicodedata.normalize("NFKC", text)
    without_controls = "".join(
        char if char in "\n\t" or unicodedata.category(char)[0] != "C" else " "
        for char in normalized
    )
    lines = []
    for line in without_controls.splitlines():
        compact = re.sub(r"\s+", " ", line).strip()
        if compact:
            lines.append(compact)
    return "\n".join(lines)


def split_into_chunks(text: str, chunk_size: int = 260, overlap: int = 45) -> list[str]:
    words = text.split()
    if not words:
        return []

    chunks: list[str] = []
    start = 0
    while start < len(words):
        end = min(start + chunk_size, len(words))
        chunk = " ".join(words[start:end]).strip()
        if len(chunk) >= 20:
            chunks.extend(_split_oversized_chunk(chunk))
        if end == len(words):
            break
        start = max(end - overlap, start + 1)

    return chunks


def _split_oversized_chunk(chunk: str) -> list[str]:
    if len(chunk) <= MAX_CHUNK_CHARS:
        return [chunk]

    parts = []
    start = 0
    while start < len(chunk):
        end = min(start + MAX_CHUNK_CHARS, len(chunk))
        parts.append(chunk[start:end].strip())
        start = end
    return [part for part in parts if part]


def _read_pdf(path: Path) -> str:
    reader = PdfReader(str(path))
    pages = []
    for index, page in enumerate(reader.pages, start=1):
        try:
            pages.append(page.extract_text() or "")
        except Exception as exc:
            pages.append(f"[Сторінку {index} не вдалося прочитати: {exc}]")
    return "\n".join(pages)


def _read_docx(path: Path) -> str:
    document = Document(str(path))
    paragraphs = [paragraph.text for paragraph in document.paragraphs]
    table_cells: list[str] = []
    for table in document.tables:
        for row in table.rows:
            table_cells.extend(cell.text for cell in row.cells)
    return "\n".join(paragraphs + table_cells)
