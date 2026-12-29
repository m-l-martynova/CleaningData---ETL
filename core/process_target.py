import faulthandler
import traceback
from collections.abc import Callable


# region Целевая функция дочернего процесса (ИИ Google)
# =====================================================

def _process_target(conn, fn: Callable, args: tuple, kwargs: dict) -> None:
    """Выполняет функцию в изолированном процессе и отправляет результат в Pipe."""
    with open("crash_worker.log", "w", encoding="utf-8", buffering=1) as f:
        faulthandler.enable(file=f, all_threads=True)
        try:
            result = fn(*args, **kwargs)
            conn.send(("ok", result))
        except Exception:
            conn.send(("err", traceback.format_exc()))
        finally:
            faulthandler.disable()
            conn.close()

# endregion
