"""T01 mostra o hash da base de referência mesmo sem projeto aberto."""
from streamlit.testing.v1 import AppTest

from ui import state


def test_reference_hash_lido_da_base():
    h = state.reference_hash()
    assert h and len(h) == 64


def test_t01_mostra_hash_sem_projeto(tmp_path, monkeypatch):
    monkeypatch.setenv("I3ET_PROJECTS_DIR", str(tmp_path))
    at = AppTest.from_file("pages/T01_Home.py", default_timeout=60).run()
    metricas = {m.label: m.value for m in at.metric}
    assert metricas["Parameter hash"] == state.reference_hash()[:16]
