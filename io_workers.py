import math
import multiprocessing as mp
import threading
import time
import traceback
from collections.abc import Callable
from typing import Any

from PySide6.QtCore import QObject, QThread, Signal


# region Целевая функция дочернего процесса
# =========================================

def _process_target(conn, fn: Callable, args: tuple, kwargs: dict) -> None:
    """Выполняет функцию в изолированном процессе и отправляет результат в Pipe."""
    try:
        result = fn(*args, **kwargs)
        conn.send(("ok", result))
    except Exception:
        conn.send(("err", traceback.format_exc()))
    finally:
        conn.close()

# endregion


# region Класс фонового воркера
# =============================

class WorkerThread(QThread):
    """Управляет дочерним процессом загрузки/выгрузки файлов и симулирует прогресс (ИИ Google)."""

    finished_signal = Signal(dict)
    error_signal = Signal(str)
    progress_changed = Signal(int)

    def __init__(
        self,
        fn: Callable,
        *args: Any,
        file_size_mb: float = 0.0,
        speed_mb_s: float = 20.0,
        parent: QObject | None = None,
        **kwargs: Any,
    ) -> None:
        super().__init__(parent)
        self.setObjectName(f"Worker_{fn.__name__}")
        self.fn = fn
        self.args = args
        self.kwargs = kwargs
        self.file_size_mb = file_size_mb
        self.speed_mb_s = speed_mb_s

        self._stop_event = threading.Event()
        self._proc_lock = threading.Lock()
        self._process: mp.Process | None = None

    def stop_gracefully(self) -> None:
        """Мгновенно прерывает дочерний процесс без блокировки главного потока UI."""
        self._stop_event.set()
        with self._proc_lock:
            if self._process is not None and self._process.is_alive():
                self._process.terminate()

    def run(self) -> None:
        self.progress_changed.emit(0)
        parent_conn, child_conn = mp.Pipe(duplex=False)

        with self._proc_lock:
            if self._stop_event.is_set():
                parent_conn.close()
                child_conn.close()
                return
            self._process = mp.Process(
                target=_process_target,
                args=(child_conn, self.fn, self.args, self.kwargs),
            )
            self._process.start()

        # Обязательно закрываем дочерний конец канала в родительском процессе
        child_conn.close()

        estimated_seconds = max(0.4, self.file_size_mb / self.speed_mb_s)
        start_time = time.time()
        got_result = False
        status, payload = None, None
        exit_code = None

        try:
            while not self._stop_event.is_set():
                if parent_conn.poll(0.1):
                    status, payload = parent_conn.recv()
                    got_result = True
                    break

                with self._proc_lock:
                    alive = self._process is not None and self._process.is_alive()

                if not alive:
                    # Страховка на случай, если данные пришли в микросекунду перед закрытием
                    if parent_conn.poll(0):
                        status, payload = parent_conn.recv()
                        got_result = True
                    break

                if self.file_size_mb > 0 and not self._stop_event.is_set():
                    elapsed = time.time() - start_time
                    progress_ratio = 1.0 - math.exp(-1.6 * (elapsed / estimated_seconds))
                    current_percent = int(progress_ratio * 95)
                    self.progress_changed.emit(min(current_percent, 95))
        except (EOFError, BrokenPipeError):
            pass
        finally:
            parent_conn.close()
            with self._proc_lock:
                if self._process is not None:
                    self._process.join(timeout=0.5)
                    exit_code = self._process.exitcode

        if self._stop_event.is_set():
            return

        if got_result:
            if status == "ok":
                self.progress_changed.emit(95)
                self.finished_signal.emit(payload if payload is not None else {})
            else:
                self.error_signal.emit(payload)
        else:
            if exit_code == -9:
                msg = "Процесс был принудительно завершен системой из-за нехватки оперативной памяти (OOM)."
            elif exit_code in (-11, 3221225477, -1073741819):
                msg = f"Критическая ошибка памяти при чтении/записи файла (код {exit_code}). Попробуйте другой движок."
            elif exit_code is not None and exit_code != 0:
                msg = (
                    f"Рабочий процесс неожиданно завершился (код ошибки: {exit_code}). "
                    f"Возможно, не хватило оперативной памяти или файл поврежден."
                )
            else:
                msg = "Рабочий процесс неожиданно завершился без ответа."

            self.error_signal.emit(msg)

# endregion
