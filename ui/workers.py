from __future__ import annotations

import inspect
from typing import Any, Callable

from PySide6.QtCore import QObject, Signal


ProgressCallback = Callable[[int, int, str], None]


class Worker(QObject):
    finished = Signal(object)
    failed = Signal(str)
    progress = Signal(int, int, str)

    def __init__(self, task: Callable[..., Any]) -> None:
        super().__init__()
        self.task = task

    def run(self) -> None:
        try:
            if _expects_progress_callback(self.task):
                self.finished.emit(self.task(self.progress.emit))
            else:
                self.finished.emit(self.task())
        except Exception as exc:
            self.failed.emit(str(exc))


def _expects_progress_callback(task: Callable[..., Any]) -> bool:
    try:
        signature = inspect.signature(task)
    except (TypeError, ValueError):
        return False
    return len(signature.parameters) > 0
