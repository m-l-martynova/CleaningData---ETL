import traceback

######################
# Функция для потока #
######################
def _process_target(conn, fn, args, kwargs):
    try:
        result = fn(*args, **kwargs)
        conn.send(("ok", result))
    except Exception:
        conn.send(("err", traceback.format_exc()))
    finally:
        conn.close()
