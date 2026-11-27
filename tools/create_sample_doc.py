from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.shared import Pt


def create_sample_doc(path: Path) -> None:
    doc = Document()
    doc.add_heading("Технічна документація: Система моніторингу серверів", level=1)

    doc.add_paragraph(
        "Цей документ описує локальну систему моніторингу серверів, яка збирає метрики, "
        "перевіряє стан сервісів і сповіщає адміністратора про критичні події."
    )

    doc.add_heading("1. Призначення системи", level=2)
    doc.add_paragraph(
        "Система призначена для контролю доступності серверів, використання процесора, "
        "оперативної пам'яті, дискового простору та стану ключових служб."
    )

    doc.add_heading("2. Архітектура", level=2)
    for item in [
        "Agent Service - локальний агент, який збирає метрики кожні 30 секунд.",
        "Monitoring API - центральний HTTP API, який приймає метрики від агентів.",
        "SQLite Storage - локальна база даних для історії метрик і подій.",
        "Desktop Dashboard - графічний інтерфейс для перегляду стану серверів.",
        "Alert Manager - модуль правил для створення попереджень.",
    ]:
        doc.add_paragraph(item, style="List Bullet")

    doc.add_heading("3. Системні вимоги", level=2)
    table = doc.add_table(rows=1, cols=2)
    table.style = "Table Grid"
    table.rows[0].cells[0].text = "Компонент"
    table.rows[0].cells[1].text = "Мінімальна вимога"
    for component, requirement in [
        ("Операційна система", "Windows 10/11 або Ubuntu 22.04"),
        ("Процесор", "2 ядра x86_64"),
        ("Оперативна пам'ять", "4 GB"),
        ("Диск", "10 GB вільного місця"),
        ("Мережа", "TCP-порт 8080 між агентом і API"),
    ]:
        row = table.add_row().cells
        row[0].text = component
        row[1].text = requirement

    doc.add_heading("4. Налаштування агента", level=2)
    doc.add_paragraph("Файл agent.yaml містить параметри server_id, api_url, interval_seconds і token.")

    doc.add_heading("5. Правила сповіщень", level=2)
    doc.add_paragraph(
        "Alert Manager створює warning, якщо CPU перевищує 80% протягом 5 хвилин. "
        "Critical створюється, якщо CPU перевищує 95%, дисковий простір менший за 5%, "
        "або сервіс не відповідає більше 60 секунд."
    )

    for paragraph in doc.paragraphs:
        for run in paragraph.runs:
            run.font.name = "Calibri"
            run.font.size = Pt(11)

    doc.save(path)


if __name__ == "__main__":
    create_sample_doc(Path("sample_technical_documentation.docx"))
