"""Registra cada comando SQL do aplicativo, com a hora, para o catálogo de telas (docs/14).
Ative com PYTHONPATH=tools/doc_screens/trace ao rodar o streamlit."""
import os
import sqlite3
import time

_orig = sqlite3.connect
_path = os.environ.get("I3ET_SQLTRACE") or os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "_work", "sqltrace.log")
os.makedirs(os.path.dirname(_path), exist_ok=True)
_log = open(_path, "a", buffering=1, encoding="utf-8")


def connect(*a, **k):
    c = _orig(*a, **k)
    try:
        c.set_trace_callback(lambda s: _log.write(f"{time.time():.3f}\t{' '.join(s.split())[:400]}\n"))
    except Exception:
        pass
    return c


sqlite3.connect = connect
