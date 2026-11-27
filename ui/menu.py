from __future__ import annotations

from PySide6.QtGui import QAction
from PySide6.QtWidgets import QMainWindow


def build_main_menu(
    window: QMainWindow,
    add_documents,
    export_docx,
    open_settings,
) -> None:
    file_menu = window.menuBar().addMenu("Файл")

    add_action = QAction("Додати документацію", window)
    add_action.triggered.connect(add_documents)
    file_menu.addAction(add_action)

    export_action = QAction("Експорт відповіді у Word", window)
    export_action.triggered.connect(export_docx)
    file_menu.addAction(export_action)

    file_menu.addSeparator()

    settings_action = QAction("Налаштування Ollama", window)
    settings_action.triggered.connect(open_settings)
    file_menu.addAction(settings_action)

    file_menu.addSeparator()

    exit_action = QAction("Вийти", window)
    exit_action.triggered.connect(window.close)
    file_menu.addAction(exit_action)
