from __future__ import annotations

from pathlib import Path

from docx import Document


def save_answer_as_txt(path: str | Path, answer: str) -> None:
    Path(path).write_text(answer, encoding="utf-8")


def save_answer_as_docx(path: str | Path, answer: str, context: str = "") -> None:
    document_path = _ensure_docx_suffix(Path(path))

    document = Document()
    document.add_heading("Відповідь RAG чат-бота", level=1)
    for paragraph in answer.splitlines():
        document.add_paragraph(paragraph)

    if context:
        document.add_heading("Використаний контекст", level=2)
        for paragraph in context.splitlines():
            document.add_paragraph(paragraph)

    document.save(str(document_path))


def _ensure_docx_suffix(path: Path) -> Path:
    if path.suffix.lower() == ".docx":
        return path
    return path.with_suffix(".docx")
