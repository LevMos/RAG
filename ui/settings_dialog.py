from __future__ import annotations

from dataclasses import dataclass

from PySide6.QtWidgets import QDialog, QDialogButtonBox, QFormLayout, QLineEdit, QVBoxLayout


@dataclass(frozen=True)
class OllamaSettings:
    url: str
    chat_model: str
    embedding_model: str


class SettingsDialog(QDialog):
    def __init__(self, settings: OllamaSettings, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Налаштування Ollama")
        self.setMinimumWidth(420)

        self.url_input = QLineEdit(settings.url)
        self.chat_model_input = QLineEdit(settings.chat_model)
        self.embedding_model_input = QLineEdit(settings.embedding_model)

        form = QFormLayout()
        form.addRow("URL", self.url_input)
        form.addRow("LLM модель", self.chat_model_input)
        form.addRow("Embedding модель", self.embedding_model_input)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(buttons)

    def settings(self) -> OllamaSettings:
        return OllamaSettings(
            url=self.url_input.text().strip(),
            chat_model=self.chat_model_input.text().strip(),
            embedding_model=self.embedding_model_input.text().strip(),
        )
