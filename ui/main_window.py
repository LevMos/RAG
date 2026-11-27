from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QClipboard
from PySide6.QtWidgets import QApplication, QFileDialog, QMainWindow, QMessageBox, QProgressDialog

from config import (
    APP_TITLE,
    DB_PATH,
    DEFAULT_CHAT_MODEL,
    DEFAULT_EMBEDDING_MODEL,
    DEFAULT_OLLAMA_URL,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
)
from core.documents import SUPPORTED_EXTENSIONS
from core.ollama import OllamaClient
from core.rag import RagService
from core.storage import RagStore
from services.context_formatter import format_context
from services.exporter import save_answer_as_docx, save_answer_as_txt
from ui.layout import build_main_layout, build_status_bar
from ui.menu import build_main_menu
from ui.settings_dialog import OllamaSettings, SettingsDialog
from ui.styles import APP_STYLESHEET
from ui.task_runner import TaskRunner


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle(APP_TITLE)
        self.resize(WINDOW_WIDTH, WINDOW_HEIGHT)
        self.setStyleSheet(APP_STYLESHEET)

        self.ollama_settings = OllamaSettings(
            url=DEFAULT_OLLAMA_URL,
            chat_model=DEFAULT_CHAT_MODEL,
            embedding_model=DEFAULT_EMBEDDING_MODEL,
        )
        self.store = RagStore(DB_PATH)
        self.current_answer = ""
        self.current_context = ""
        self.progress_dialog: QProgressDialog | None = None

        self.widgets = build_main_layout()
        self.task_runner = TaskRunner(self)

        self.setCentralWidget(self.widgets.root)
        self.setStatusBar(build_status_bar())
        build_main_menu(self, self.add_documents, self.save_answer_docx, self.open_settings)

        self._connect_signals()
        self._connect_task_runner()
        self.refresh_documents()
        self._set_busy(False)

    def client(self) -> OllamaClient:
        return OllamaClient(
            self.ollama_settings.url,
            self.ollama_settings.chat_model,
            self.ollama_settings.embedding_model,
        )

    def service(self) -> RagService:
        return RagService(self.store, self.client())

    def refresh_documents(self) -> None:
        documents = self.store.list_documents()
        self.widgets.documents_list.clear()
        self.widgets.documents_count_label.setText(f"{len(documents)} файл(ів)")
        for _, title, path, chunk_count in documents:
            self.widgets.documents_list.addItem(f"{title}\n{chunk_count} фрагм. | {path}")

    def add_documents(self) -> None:
        files, _ = QFileDialog.getOpenFileNames(
            self,
            "Оберіть технічну документацію",
            "",
            "Документи (*.txt *.md *.pdf *.docx)",
        )
        if not files:
            return

        unsupported = [file for file in files if Path(file).suffix.lower() not in SUPPORTED_EXTENSIONS]
        if unsupported:
            QMessageBox.warning(self, "Формат", "Деякі файли мають непідтримуваний формат.")
            return

        self._open_progress_dialog("Індексація документації", f"Підготовка {len(files)} файл(ів)...")

        def task(progress_callback) -> list[tuple[str, int]]:
            service = self.service()
            service.client.check()
            results = []
            for file_index, file in enumerate(files, start=1):
                def file_progress(current: int, total: int, message: str) -> None:
                    prefix = f"Файл {file_index}/{len(files)}"
                    progress_callback(current, total, f"{prefix}: {message}")

                results.append(service.ingest(file, progress=file_progress))
            return results

        self._run_task(
            task,
            started=f"Індексація {len(files)} файл(ів)...",
            finished=self._after_ingest,
        )

    def ask_question(self) -> None:
        question = self.widgets.question_input.toPlainText().strip()

        def task() -> tuple[str, str]:
            answer, results = self.service().answer(question)
            return answer, format_context(results)

        self._run_task(task, started="Формую відповідь...", finished=self._after_answer)

    def check_ollama(self) -> None:
        self._run_task(
            lambda: self.client().check(),
            started="Перевіряю Ollama...",
            finished=lambda _: self._info("Ollama відповідає."),
        )

    def clear_index(self) -> None:
        answer = QMessageBox.question(
            self,
            "Очистити індекс",
            "Видалити всі проіндексовані документи з локальної бази?",
        )
        if answer != QMessageBox.Yes:
            return

        self.store.clear()
        self.refresh_documents()
        self.statusBar().showMessage("Індекс очищено.", 5000)

    def copy_answer(self) -> None:
        if not self.current_answer:
            self._info("Немає відповіді для копіювання.")
            return

        QApplication.clipboard().setText(self.current_answer, QClipboard.Clipboard)
        self.statusBar().showMessage("Відповідь скопійовано.", 5000)

    def save_answer_txt(self) -> None:
        if not self.current_answer:
            self._info("Немає відповіді для збереження.")
            return

        file_path, _ = QFileDialog.getSaveFileName(self, "Зберегти відповідь", "answer.txt", "Text (*.txt)")
        if not file_path:
            return

        save_answer_as_txt(file_path, self.current_answer)
        self.statusBar().showMessage(f"Збережено: {file_path}", 7000)

    def save_answer_docx(self) -> None:
        if not self.current_answer:
            self._info("Немає відповіді для експорту.")
            return

        file_path, _ = QFileDialog.getSaveFileName(self, "Створити Word файл", "answer.docx", "Word (*.docx)")
        if not file_path:
            return

        save_answer_as_docx(file_path, self.current_answer, self.current_context)
        self.statusBar().showMessage(f"Word файл створено: {file_path}", 7000)

    def open_settings(self) -> None:
        dialog = SettingsDialog(self.ollama_settings, self)
        if dialog.exec():
            self.ollama_settings = dialog.settings()
            self.statusBar().showMessage("Налаштування Ollama оновлено.", 5000)

    def _connect_signals(self) -> None:
        self.widgets.add_docs_button.clicked.connect(self.add_documents)
        self.widgets.clear_button.clicked.connect(self.clear_index)
        self.widgets.check_button.clicked.connect(self.check_ollama)
        self.widgets.settings_button.clicked.connect(self.open_settings)
        self.widgets.ask_button.clicked.connect(self.ask_question)
        self.widgets.copy_button.clicked.connect(self.copy_answer)
        self.widgets.save_txt_button.clicked.connect(self.save_answer_txt)
        self.widgets.save_docx_button.clicked.connect(self.save_answer_docx)

    def _connect_task_runner(self) -> None:
        self.task_runner.busy_changed.connect(self._set_busy)
        self.task_runner.failed.connect(self._show_error)
        self.task_runner.progress_changed.connect(self._update_progress_dialog)
        self.task_runner.status_changed.connect(self.statusBar().showMessage)

    def _after_ingest(self, result: list[tuple[str, int]]) -> None:
        self._close_progress_dialog()
        self.refresh_documents()
        summary = "; ".join(f"{title}: {count} фрагм." for title, count in result)
        self.statusBar().showMessage(f"Індексація завершена. {summary}", 9000)

    def _after_answer(self, result: tuple[str, str]) -> None:
        answer, context = result
        self.current_answer = answer
        self.current_context = context
        self.widgets.answer_view.setPlainText(answer)
        self.widgets.context_view.setPlainText(context)
        self.statusBar().showMessage("Відповідь готова.", 7000)

    def _run_task(self, task, started: str, finished) -> None:
        started_ok = self.task_runner.run(task, started=started, finished=finished)
        if not started_ok:
            self._close_progress_dialog()
            self._info("Дочекайтесь завершення поточної операції.")

    def _open_progress_dialog(self, title: str, label: str) -> None:
        self.progress_dialog = QProgressDialog(label, "", 0, 0, self)
        self.progress_dialog.setWindowTitle(title)
        self.progress_dialog.setWindowModality(Qt.WindowModal)
        self.progress_dialog.setCancelButton(None)
        self.progress_dialog.setMinimumDuration(0)
        self.progress_dialog.setAutoClose(False)
        self.progress_dialog.setAutoReset(False)
        self.progress_dialog.show()

    def _update_progress_dialog(self, current: int, total: int, message: str) -> None:
        if self.progress_dialog is None:
            return
        self.progress_dialog.setLabelText(message)
        if total > 0:
            self.progress_dialog.setRange(0, total)
            self.progress_dialog.setValue(current)
        else:
            self.progress_dialog.setRange(0, 0)
        self.statusBar().showMessage(message)

    def _close_progress_dialog(self) -> None:
        if self.progress_dialog is not None:
            self.progress_dialog.close()
            self.progress_dialog.deleteLater()
            self.progress_dialog = None

    def _set_busy(self, busy: bool) -> None:
        for widget in self.widgets.busy_widgets:
            widget.setEnabled(not busy)

    def _show_error(self, message: str) -> None:
        self._close_progress_dialog()
        short_message = message.splitlines()[0] if message else "Невідома помилка."
        self.statusBar().showMessage(short_message, 9000)
        QMessageBox.critical(self, "Помилка", short_message)

    def _info(self, message: str) -> None:
        QMessageBox.information(self, APP_TITLE, message)
