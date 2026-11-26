######################
# Функция для потока #
######################
def _process_target(conn, fn, args, kwargs):
    try:
        result = fn(*args, **kwargs)
        conn.send(("ok", result))
    except Exception as e:
        conn.send(("err", str(e)))
    finally:
        conn.close()
