"""Caminhos comuns do gerador do catálogo de telas (docs/14)."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
WORK = os.environ.get("I3ET_DOCSCREENS_WORK") or os.path.join(HERE, "_work")
TRACE = os.path.join(WORK, "sqltrace.log")
os.makedirs(WORK, exist_ok=True)
