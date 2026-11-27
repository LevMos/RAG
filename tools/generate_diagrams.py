from __future__ import annotations

import math
import os
from dataclasses import dataclass
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QFontDatabase, QGuiApplication, QImage, QPainter, QPainterPath, QPen, QPolygonF


OUTPUT_DIR = Path("docs/diagrams")
WIDTH = 1600
HEIGHT = 950
FONT_FAMILY = "Arial"


@dataclass(frozen=True)
class Box:
    key: str
    title: str
    x: int
    y: int
    w: int
    h: int
    fill: str = "#ffffff"
    stroke: str = "#4f46e5"

    @property
    def rect(self) -> QRectF:
        return QRectF(self.x, self.y, self.w, self.h)

    @property
    def left(self) -> QPointF:
        return QPointF(self.x, self.y + self.h / 2)

    @property
    def right(self) -> QPointF:
        return QPointF(self.x + self.w, self.y + self.h / 2)

    @property
    def top(self) -> QPointF:
        return QPointF(self.x + self.w / 2, self.y)

    @property
    def bottom(self) -> QPointF:
        return QPointF(self.x + self.w / 2, self.y + self.h)


class Diagram:
    def __init__(self, title: str, filename: str, width: int = WIDTH, height: int = HEIGHT) -> None:
        self.title = title
        self.filename = filename
        self.width = width
        self.height = height
        self.boxes: dict[str, Box] = {}
        self.paths: list[list[QPointF]] = []

    def add_box(self, box: Box) -> None:
        self.boxes[box.key] = box

    def connect(self, points: list[QPointF]) -> None:
        self.paths.append(points)

    def render(self) -> None:
        image = QImage(self.width, self.height, QImage.Format_ARGB32)
        image.fill(QColor("#f5f3ff"))

        painter = QPainter(image)
        painter.setRenderHint(QPainter.Antialiasing)

        self._draw_title(painter)
        self._draw_paths(painter)
        self._draw_boxes(painter)

        painter.end()
        image.save(str(OUTPUT_DIR / self.filename))

    def _draw_title(self, painter: QPainter) -> None:
        painter.setPen(QColor("#1e1b4b"))
        painter.setFont(QFont(FONT_FAMILY, 26, QFont.Bold))
        painter.drawText(QRectF(60, 32, self.width - 120, 60), Qt.AlignLeft | Qt.AlignVCenter, self.title)

    def _draw_boxes(self, painter: QPainter) -> None:
        for box in self.boxes.values():
            painter.setPen(QPen(QColor(box.stroke), 3))
            painter.setBrush(QColor(box.fill))
            painter.drawRoundedRect(box.rect, 16, 16)

            painter.setPen(QColor("#1e1b4b"))
            text_rect = box.rect.adjusted(10, 8, -10, -8)
            if "\n" in box.title:
                self._draw_class_text(painter, text_rect, box.title)
            else:
                painter.setFont(QFont(FONT_FAMILY, 16, QFont.Bold))
                painter.drawText(text_rect, Qt.AlignCenter | Qt.TextWordWrap, box.title)

    def _draw_class_text(self, painter: QPainter, rect: QRectF, text: str) -> None:
        lines = text.splitlines()
        header = lines[0]
        body = "\n".join(lines[1:])

        header_rect = QRectF(rect.x(), rect.y(), rect.width(), 28)
        painter.setFont(QFont(FONT_FAMILY, 15, QFont.Bold))
        painter.drawText(header_rect, Qt.AlignCenter | Qt.AlignVCenter, header)

        body_rect = QRectF(rect.x(), rect.y() + 32, rect.width(), rect.height() - 32)
        painter.setFont(QFont(FONT_FAMILY, 12, QFont.Normal))
        painter.drawText(body_rect, Qt.AlignLeft | Qt.AlignTop | Qt.TextWordWrap, body)

    def _draw_paths(self, painter: QPainter) -> None:
        pen = QPen(QColor("#64748b"), 4)
        pen.setCapStyle(Qt.RoundCap)
        pen.setJoinStyle(Qt.RoundJoin)
        painter.setPen(pen)
        painter.setBrush(Qt.NoBrush)

        for points in self.paths:
            painter.setBrush(Qt.NoBrush)
            path = QPainterPath(points[0])
            for point in points[1:]:
                path.lineTo(point)
            painter.drawPath(path)
            _draw_arrow(painter, points[-2], points[-1])


def _draw_arrow(painter: QPainter, start: QPointF, end: QPointF) -> None:
    angle = math.atan2(end.y() - start.y(), end.x() - start.x())
    size = 13
    p1 = QPointF(end.x() - size * math.cos(angle - math.pi / 6), end.y() - size * math.sin(angle - math.pi / 6))
    p2 = QPointF(end.x() - size * math.cos(angle + math.pi / 6), end.y() - size * math.sin(angle + math.pi / 6))
    painter.setBrush(QColor("#64748b"))
    painter.drawPolygon(QPolygonF([end, p1, p2]))


def midpoint(a: QPointF, b: QPointF) -> QPointF:
    return QPointF((a.x() + b.x()) / 2, (a.y() + b.y()) / 2)


def horizontal(diagram: Diagram, left: Box, right: Box) -> None:
    diagram.connect([left.right, right.left])


def vertical(diagram: Diagram, top: Box, bottom: Box) -> None:
    diagram.connect([top.bottom, bottom.top])


def elbow(diagram: Diagram, start: QPointF, end: QPointF, via_x: int | None = None, via_y: int | None = None) -> None:
    if via_x is not None:
        diagram.connect([start, QPointF(via_x, start.y()), QPointF(via_x, end.y()), end])
    elif via_y is not None:
        diagram.connect([start, QPointF(start.x(), via_y), QPointF(end.x(), via_y), end])
    else:
        mid = midpoint(start, end)
        diagram.connect([start, QPointF(mid.x(), start.y()), QPointF(mid.x(), end.y()), end])


def build_system_architecture() -> Diagram:
    d = Diagram("Загальна архітектура системи", "system_architecture.png")
    boxes = [
        Box("user", "Користувач", 60, 405, 210, 96, "#ffffff"),
        Box("ui", "PySide6 GUI", 350, 405, 230, 96, "#ede9fe"),
        Box("rag", "RAG Service", 690, 405, 230, 96, "#ffffff"),
        Box("docs", "Document Processor", 1030, 170, 290, 96, "#ffffff"),
        Box("db", "SQLite Index", 1030, 405, 290, 96, "#eef2ff"),
        Box("ollama", "Ollama API", 1030, 640, 290, 96, "#ffffff"),
        Box("llm", "Local LLM", 1380, 560, 170, 86, "#ffffff"),
        Box("emb", "Embedding Model", 1380, 730, 170, 86, "#ffffff"),
        Box("export", "Export Service", 690, 650, 230, 96, "#ffffff"),
    ]
    for box in boxes:
        d.add_box(box)
    horizontal(d, d.boxes["user"], d.boxes["ui"])
    horizontal(d, d.boxes["ui"], d.boxes["rag"])
    elbow(d, d.boxes["rag"].right, d.boxes["docs"].left, via_x=970)
    horizontal(d, d.boxes["rag"], d.boxes["db"])
    elbow(d, d.boxes["rag"].right, d.boxes["ollama"].left, via_x=970)
    elbow(d, d.boxes["ollama"].right, d.boxes["llm"].left, via_x=1350)
    elbow(d, d.boxes["ollama"].right, d.boxes["emb"].left, via_x=1350)
    elbow(d, d.boxes["ui"].bottom, d.boxes["export"].left, via_y=600)
    return d


def build_indexing_pipeline() -> Diagram:
    d = Diagram("Процес індексації документації", "indexing_pipeline.png")
    labels = [
        ("file", "PDF / DOCX / TXT / MD"),
        ("extract", "Вилучення тексту"),
        ("clean", "Очищення тексту"),
        ("chunk", "Фрагментація"),
        ("embed", "Створення embeddings"),
        ("store", "Збереження в SQLite"),
        ("ready", "Готовий індекс"),
    ]
    x = 60
    for key, title in labels:
        d.add_box(Box(key, title, x, 410, 185, 100, "#ffffff"))
        x += 220
    for left, right in zip(labels, labels[1:]):
        horizontal(d, d.boxes[left[0]], d.boxes[right[0]])
    return d


def build_answer_generation() -> Diagram:
    d = Diagram("Процес формування відповіді", "answer_generation.png")
    top = [
        Box("question", "Запит користувача", 80, 250, 240, 95),
        Box("qembed", "Embedding запиту", 430, 250, 240, 95),
        Box("search", "Пошук контексту", 780, 250, 240, 95),
        Box("prompt", "Формування prompt", 1130, 250, 260, 95),
    ]
    bottom = [
        Box("db", "SQLite Index", 780, 560, 240, 95, "#eef2ff"),
        Box("ollama", "Ollama API", 1130, 560, 260, 95),
        Box("answer", "Відповідь користувачу", 430, 560, 240, 95, "#ede9fe"),
    ]
    for box in top + bottom:
        d.add_box(box)
    horizontal(d, d.boxes["question"], d.boxes["qembed"])
    horizontal(d, d.boxes["qembed"], d.boxes["search"])
    horizontal(d, d.boxes["search"], d.boxes["prompt"])
    vertical(d, d.boxes["search"], d.boxes["db"])
    vertical(d, d.boxes["prompt"], d.boxes["ollama"])
    elbow(d, d.boxes["ollama"].left, d.boxes["answer"].right, via_y=607)
    return d


def build_module_structure() -> Diagram:
    d = Diagram("Структура програмних модулів", "module_structure.png")
    boxes = [
        Box("app", "app.py", 675, 130, 250, 90, "#ede9fe"),
        Box("config", "config.py", 140, 320, 230, 90),
        Box("ui", "ui", 500, 320, 230, 90),
        Box("core", "core", 870, 320, 230, 90),
        Box("services", "services", 1230, 320, 230, 90),
        Box("tools", "tools", 500, 600, 230, 90),
        Box("ollama", "Ollama / SQLite", 870, 600, 230, 90),
    ]
    for box in boxes:
        d.add_box(box)
    vertical(d, d.boxes["app"], d.boxes["ui"])
    elbow(d, d.boxes["app"].bottom, d.boxes["config"].top, via_y=260)
    elbow(d, d.boxes["app"].bottom, d.boxes["core"].top, via_y=260)
    elbow(d, d.boxes["ui"].right, d.boxes["services"].left, via_y=365)
    horizontal(d, d.boxes["ui"], d.boxes["core"])
    elbow(d, d.boxes["tools"].right, d.boxes["core"].bottom, via_y=645)
    vertical(d, d.boxes["core"], d.boxes["ollama"])
    return d


def build_database_schema() -> Diagram:
    d = Diagram("Схема бази даних SQLite", "database_schema.png")
    d.add_box(Box("documents", "documents\nid\npath\ntitle\ncreated_at", 350, 300, 330, 250, "#ffffff"))
    d.add_box(Box("chunks", "chunks\nid\ndocument_id\nchunk_index\ntext\nembedding", 920, 275, 330, 300, "#eef2ff"))
    horizontal(d, d.boxes["documents"], d.boxes["chunks"])
    return d


def build_user_workflow() -> Diagram:
    d = Diagram("Користувацький сценарій роботи", "user_workflow.png")
    labels = [
        ("start", "Запуск застосунку"),
        ("add", "Додавання документації"),
        ("wait", "Очікування індексації"),
        ("ask", "Введення питання"),
        ("view", "Перегляд відповіді"),
        ("save", "Збереження результату"),
    ]
    x = 95
    for key, title in labels:
        d.add_box(Box(key, title, x, 410, 200, 100, "#ffffff"))
        x += 245
    for left, right in zip(labels, labels[1:]):
        horizontal(d, d.boxes[left[0]], d.boxes[right[0]])
    return d


def build_class_diagram() -> Diagram:
    d = Diagram("Діаграма класів", "class_diagram.png", height=1200)
    boxes = [
        Box(
            "main",
            "MainWindow\n"
            "- ollama_settings\n- store\n- current_answer\n- current_context\n- progress_dialog\n- widgets\n- task_runner\n"
            "+ add_documents()\n+ ask_question()\n+ check_ollama()\n+ clear_index()\n"
            "+ copy_answer()\n+ save_answer_txt()\n+ save_answer_docx()\n+ open_settings()",
            50,
            130,
            360,
            345,
            "#ede9fe",
        ),
        Box(
            "settings",
            "OllamaSettings\n- url\n- chat_model\n- embedding_model",
            50,
            590,
            360,
            115,
        ),
        Box(
            "runner",
            "TaskRunner\n- active_thread\n- active_worker\n- finished_callback\n- _busy\n+ run()\n+ is_busy()",
            500,
            130,
            300,
            180,
        ),
        Box(
            "worker",
            "Worker\n- task\n+ run()\n+ finished\n+ failed\n+ progress",
            880,
            130,
            270,
            165,
        ),
        Box(
            "exporter",
            "Exporter\n+ export_txt()\n+ export_docx()\n+ copy_to_clipboard()",
            1230,
            130,
            300,
            135,
        ),
        Box(
            "rag",
            "RagService\n- store\n- client\n+ ingest()\n+ answer()\n+ _answer_from_results()\n+ _is_overview_question()\n+ _build_prompt()",
            500,
            430,
            330,
            215,
            "#ffffff",
        ),
        Box(
            "store",
            "RagStore\n- db_path\n+ add_document()\n+ list_documents()\n+ clear()\n+ search()\n+ representative_chunks()\n+ _connect()\n+ _ensure_schema()",
            880,
            410,
            330,
            250,
            "#eef2ff",
        ),
        Box(
            "client",
            "OllamaClient\n- base_url\n- chat_model\n- embedding_model\n+ check()\n+ embed()\n+ generate()\n+ _embed_modern()\n+ _embed_legacy()",
            1250,
            410,
            300,
            230,
            "#ffffff",
        ),
        Box(
            "loaded",
            "LoadedDocument\n- path\n- title\n- text",
            500,
            790,
            300,
            115,
            "#ffffff",
        ),
        Box(
            "result",
            "SearchResult\n- document_title\n- chunk_index\n- text\n- score",
            880,
            790,
            330,
            125,
            "#ffffff",
        ),
    ]
    for box in boxes:
        d.add_box(box)
    horizontal(d, d.boxes["main"], d.boxes["runner"])
    horizontal(d, d.boxes["runner"], d.boxes["worker"])
    horizontal(d, d.boxes["worker"], d.boxes["exporter"])
    elbow(d, d.boxes["main"].right, d.boxes["rag"].left, via_x=455)
    vertical(d, d.boxes["main"], d.boxes["settings"])
    horizontal(d, d.boxes["rag"], d.boxes["store"])
    horizontal(d, d.boxes["store"], d.boxes["client"])
    vertical(d, d.boxes["rag"], d.boxes["loaded"])
    vertical(d, d.boxes["store"], d.boxes["result"])
    return d


def build_interaction_diagram() -> Diagram:
    d = Diagram("Діаграма взаємодії компонентів", "interaction_diagram.png")
    boxes = [
        Box("user", "1\nКористувач", 70, 270, 210, 110),
        Box("window", "2\nMainWindow", 390, 270, 230, 110, "#ede9fe"),
        Box("runner", "3\nTaskRunner", 730, 270, 230, 110),
        Box("rag", "4\nRagService", 1070, 270, 230, 110),
        Box("store", "5\nRagStore", 1070, 570, 230, 110, "#eef2ff"),
        Box("client", "6\nOllamaClient", 730, 570, 230, 110),
        Box("api", "7\nOllama API", 390, 570, 230, 110),
        Box("answer", "8\nВідображення відповіді", 70, 570, 210, 110, "#ede9fe"),
    ]
    for box in boxes:
        d.add_box(box)
    horizontal(d, d.boxes["user"], d.boxes["window"])
    horizontal(d, d.boxes["window"], d.boxes["runner"])
    horizontal(d, d.boxes["runner"], d.boxes["rag"])
    vertical(d, d.boxes["rag"], d.boxes["store"])
    horizontal(d, d.boxes["store"], d.boxes["client"])
    horizontal(d, d.boxes["client"], d.boxes["api"])
    horizontal(d, d.boxes["api"], d.boxes["answer"])
    elbow(d, d.boxes["answer"].top, d.boxes["window"].bottom, via_x=180)
    return d


def build_component_interaction_diagram() -> Diagram:
    d = Diagram("Взаємодія компонентів RAG-системи", "component_interaction_diagram.png")
    boxes = [
        Box("user", "1\nКористувач", 50, 390, 190, 100, "#ffffff"),
        Box("ui", "2\nГрафічний інтерфейс\nMainWindow", 310, 390, 230, 100, "#ede9fe"),
        Box("runner", "3\nФонове виконання\nTaskRunner / Worker", 610, 390, 260, 100, "#ffffff"),
        Box("rag", "4\nRAG-сервіс\nкоординація сценарію", 950, 390, 270, 100, "#ffffff"),
        Box("answer", "10\nВідображення\nвідповіді", 1320, 390, 220, 100, "#ede9fe"),
        Box("docs", "5\nОбробка документа\nчитання, очищення,\nфрагментація", 900, 150, 300, 130, "#ffffff"),
        Box("store", "6\nSQLite-сховище\nдокументи,\nфрагменти,\nembeddings", 1260, 150, 280, 130, "#eef2ff"),
        Box("client", "7\nOllamaClient\nHTTP-запити", 900, 660, 300, 110, "#ffffff"),
        Box("api", "8\nOllama API", 1260, 660, 280, 100, "#ffffff"),
        Box("models", "9\nЛокальні моделі\nLLM та embedding", 1260, 820, 280, 100, "#ffffff"),
        Box("export", "11\nЕкспорт результату\nTXT / DOCX", 310, 660, 230, 110, "#ffffff"),
    ]
    for box in boxes:
        d.add_box(box)

    horizontal(d, d.boxes["user"], d.boxes["ui"])
    horizontal(d, d.boxes["ui"], d.boxes["runner"])
    horizontal(d, d.boxes["runner"], d.boxes["rag"])
    horizontal(d, d.boxes["rag"], d.boxes["answer"])
    elbow(d, d.boxes["rag"].top, d.boxes["docs"].bottom, via_y=335)
    horizontal(d, d.boxes["docs"], d.boxes["store"])
    elbow(d, d.boxes["rag"].bottom, d.boxes["client"].top, via_y=575)
    horizontal(d, d.boxes["client"], d.boxes["api"])
    vertical(d, d.boxes["api"], d.boxes["models"])
    vertical(d, d.boxes["ui"], d.boxes["export"])
    return d


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    app = QGuiApplication([])
    _load_font()
    for builder in [
        build_system_architecture,
        build_indexing_pipeline,
        build_answer_generation,
        build_module_structure,
        build_database_schema,
        build_user_workflow,
        build_class_diagram,
        build_interaction_diagram,
        build_component_interaction_diagram,
    ]:
        builder().render()
    app.quit()


def _load_font() -> None:
    global FONT_FAMILY
    candidates = [
        Path("C:/Windows/Fonts/arial.ttf"),
        Path("C:/Windows/Fonts/calibri.ttf"),
        Path("C:/Windows/Fonts/segoeui.ttf"),
        Path("C:/Windows/Fonts/tahoma.ttf"),
    ]
    for candidate in candidates:
        if not candidate.exists():
            continue
        font_id = QFontDatabase.addApplicationFont(str(candidate))
        families = QFontDatabase.applicationFontFamilies(font_id)
        if families:
            FONT_FAMILY = families[0]
            return


if __name__ == "__main__":
    main()
