from __future__ import annotations

from dataclasses import dataclass

from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QPlainTextEdit,
    QPushButton,
    QStatusBar,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)


@dataclass
class MainWindowWidgets:
    root: QWidget
    add_docs_button: QPushButton
    clear_button: QPushButton
    check_button: QPushButton
    settings_button: QPushButton
    documents_list: QListWidget
    documents_count_label: QLabel
    question_input: QPlainTextEdit
    ask_button: QPushButton
    answer_view: QTextBrowser
    context_view: QTextBrowser
    copy_button: QPushButton
    save_txt_button: QPushButton
    save_docx_button: QPushButton

    @property
    def busy_widgets(self) -> tuple[QWidget, ...]:
        return (
            self.add_docs_button,
            self.clear_button,
            self.check_button,
            self.settings_button,
            self.ask_button,
            self.copy_button,
            self.save_txt_button,
            self.save_docx_button,
        )


def build_main_layout() -> MainWindowWidgets:
    root = QWidget()
    root.setObjectName("appRoot")
    root_layout = QHBoxLayout(root)
    root_layout.setContentsMargins(0, 0, 0, 0)
    root_layout.setSpacing(0)

    sidebar = QFrame()
    sidebar.setObjectName("sidebar")
    sidebar.setFixedWidth(310)
    sidebar_layout = QVBoxLayout(sidebar)
    sidebar_layout.setContentsMargins(22, 24, 22, 20)
    sidebar_layout.setSpacing(12)

    app_label = QLabel("DocuMind RAG")
    app_label.setObjectName("brandTitle")
    subtitle_label = QLabel("Локальний аналіз технічної документації")
    subtitle_label.setObjectName("brandSubtitle")

    add_docs_button = QPushButton("+ Додати документацію")
    add_docs_button.setObjectName("primaryButton")
    check_button = QPushButton("Перевірити Ollama")
    settings_button = QPushButton("Налаштування")
    clear_button = QPushButton("Очистити індекс")

    documents_header = QLabel("Документи")
    documents_header.setObjectName("sidebarSectionTitle")
    documents_count_label = QLabel("0 файл(ів)")
    documents_count_label.setObjectName("sidebarMutedText")
    documents_list = QListWidget()
    documents_list.setObjectName("documentsList")

    sidebar_layout.addWidget(app_label)
    sidebar_layout.addWidget(subtitle_label)
    sidebar_layout.addSpacing(14)
    sidebar_layout.addWidget(add_docs_button)
    sidebar_layout.addWidget(check_button)
    sidebar_layout.addWidget(settings_button)
    sidebar_layout.addWidget(clear_button)
    sidebar_layout.addSpacing(12)
    sidebar_layout.addWidget(documents_header)
    sidebar_layout.addWidget(documents_count_label)
    sidebar_layout.addWidget(documents_list, 1)

    workspace = QFrame()
    workspace.setObjectName("workspace")
    workspace_layout = QVBoxLayout(workspace)
    workspace_layout.setContentsMargins(34, 26, 34, 24)
    workspace_layout.setSpacing(16)

    header = QVBoxLayout()
    header.setSpacing(4)
    title = QLabel("Асистент документації")
    title.setObjectName("pageTitle")
    subtitle = QLabel("Завантаж файли, постав задачу, отримай аналіз документа без ручного ліміту джерел.")
    subtitle.setObjectName("pageSubtitle")
    header.addWidget(title)
    header.addWidget(subtitle)

    composer = QFrame()
    composer.setObjectName("composer")
    composer_layout = QHBoxLayout(composer)
    composer_layout.setContentsMargins(14, 12, 12, 12)
    composer_layout.setSpacing(12)

    question_input = QPlainTextEdit()
    question_input.setObjectName("questionInput")
    question_input.setPlaceholderText("Наприклад: виділи всі основні частини файлу")
    question_input.setFixedHeight(78)

    ask_button = QPushButton("Запитати")
    ask_button.setObjectName("askButton")
    ask_button.setFixedWidth(118)
    composer_layout.addWidget(question_input, 1)
    composer_layout.addWidget(ask_button)

    answer_panel = QFrame()
    answer_panel.setObjectName("contentPanel")
    answer_layout = QVBoxLayout(answer_panel)
    answer_layout.setContentsMargins(16, 14, 16, 14)
    answer_layout.setSpacing(10)

    answer_header = QHBoxLayout()
    answer_label = QLabel("Відповідь")
    answer_label.setObjectName("sectionTitle")
    copy_button = QPushButton("Копіювати")
    save_txt_button = QPushButton("TXT")
    save_docx_button = QPushButton("Word")
    answer_header.addWidget(answer_label)
    answer_header.addStretch(1)
    answer_header.addWidget(copy_button)
    answer_header.addWidget(save_txt_button)
    answer_header.addWidget(save_docx_button)

    answer_view = QTextBrowser()
    answer_view.setObjectName("answerView")
    answer_view.setOpenExternalLinks(False)
    answer_view.setPlaceholderText("Тут з'явиться відповідь.")
    answer_view.setFont(QFont("Segoe UI", 10))

    answer_layout.addLayout(answer_header)
    answer_layout.addWidget(answer_view, 1)

    context_panel = QFrame()
    context_panel.setObjectName("contentPanel")
    context_layout = QVBoxLayout(context_panel)
    context_layout.setContentsMargins(16, 12, 16, 12)
    context_layout.setSpacing(8)

    context_label = QLabel("Використаний контекст")
    context_label.setObjectName("sectionTitle")
    context_view = QTextBrowser()
    context_view.setObjectName("contextView")
    context_view.setPlaceholderText("Тут будуть показані фрагменти, які програма автоматично взяла для аналізу.")
    context_view.setMaximumHeight(150)

    context_layout.addWidget(context_label)
    context_layout.addWidget(context_view)

    workspace_layout.addLayout(header)
    workspace_layout.addWidget(composer)
    workspace_layout.addWidget(answer_panel, 1)
    workspace_layout.addWidget(context_panel)

    root_layout.addWidget(sidebar)
    root_layout.addWidget(workspace, 1)

    return MainWindowWidgets(
        root=root,
        add_docs_button=add_docs_button,
        clear_button=clear_button,
        check_button=check_button,
        settings_button=settings_button,
        documents_list=documents_list,
        documents_count_label=documents_count_label,
        question_input=question_input,
        ask_button=ask_button,
        answer_view=answer_view,
        context_view=context_view,
        copy_button=copy_button,
        save_txt_button=save_txt_button,
        save_docx_button=save_docx_button,
    )


def build_status_bar() -> QStatusBar:
    status_bar = QStatusBar()
    status_bar.setObjectName("statusBar")
    return status_bar
