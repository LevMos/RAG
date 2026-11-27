from __future__ import annotations

from typing import Any, Callable

from PySide6.QtCore import QObject, QThread, Signal, Slot

from ui.workers import Worker


class TaskRunner(QObject):
    busy_changed = Signal(bool)
    failed = Signal(str)
    progress_changed = Signal(int, int, str)
    status_changed = Signal(str)

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._busy = False
        self.active_thread: QThread | None = None
        self.active_worker: Worker | None = None
        self.finished_callback: Callable[[Any], None] | None = None

    def is_busy(self) -> bool:
        return self._busy

    def run(
        self,
        task: Callable[[], Any],
        started: str,
        finished: Callable[[Any], None],
    ) -> bool:
        if self.is_busy():
            return False

        self._busy = True
        self.finished_callback = finished
        self.busy_changed.emit(True)
        self.status_changed.emit(started)

        thread = QThread(self)
        worker = Worker(task)
        self.active_worker = worker
        worker.moveToThread(thread)

        thread.started.connect(worker.run)
        worker.progress.connect(self.progress_changed)
        worker.finished.connect(self._handle_finished)
        worker.finished.connect(thread.quit)
        worker.finished.connect(worker.deleteLater)
        worker.failed.connect(self._handle_failed)
        worker.failed.connect(thread.quit)
        worker.failed.connect(worker.deleteLater)
        thread.finished.connect(self._cleanup_thread)
        thread.finished.connect(thread.deleteLater)

        self.active_thread = thread
        thread.start()
        return True

    @Slot(object)
    def _handle_finished(self, result: object) -> None:
        if self.finished_callback is not None:
            self.finished_callback(result)
        self.finished_callback = None

    @Slot(str)
    def _handle_failed(self, message: str) -> None:
        self.failed.emit(message)
        self.finished_callback = None

    @Slot()
    def _cleanup_thread(self) -> None:
        self._busy = False
        self.active_thread = None
        self.active_worker = None
        self.busy_changed.emit(False)
