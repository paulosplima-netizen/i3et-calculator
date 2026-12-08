"""Telas do B5 (T32, T33), abertas sem navegador."""

from __future__ import annotations

import shutil
import sqlite3
import tempfile

import pytest

pytest.importorskip("streamlit", reason="interface nao instalada neste ambiente")
from tests.test_telas_010 import _abrir, projeto  # noqa: E402,F401
from tests.test_telas_013 import exibido  # noqa: E402


def test_t33_abre_sem_projeto_com_45_materiais():
    at = _abrir("T33_Lightweight_materials")
    assert not at.exception, at.exception
    subst = exibido(at.dataframe[0])
    assert len(subst) == 15 and "HSLA" in set(subst["Code"])
    assert "45 materials" in " ".join(c.value for c in at.caption)


def test_t32_abre_e_liga_a_reducao(projeto):  # noqa: F811
    d = tempfile.mkdtemp()
    path = shutil.copy(projeto[0], d)
    at = _abrir("T32_Lightweighting", (path, projeto[1]))
    assert not at.exception, at.exception
    assert at.toggle[0].value is False
    at = at.toggle[0].set_value(True).run()
    assert not at.exception, at.exception
    c = sqlite3.connect(path)
    assert c.execute("SELECT MAX(LightweightingOn) FROM D06_Analysis").fetchone()[0] == 1
    c.close()
    assert any("Steel replaced" in m.label and m.value == "50.0%" for m in at.metric)


def test_t04_consulta_os_valores_congelados_de_uma_rodada(projeto):  # noqa: F811
    at = _abrir("T04_Selected_parameters", projeto)
    assert not at.exception, at.exception
    sel = next(s for s in at.selectbox if s.label == "Run")
    assert sel.options[0].startswith("None · current values")
    rid = sel.options[1].split()[2]          # "S1 · <RunID> · frozen values (read only)"
    at = sel.set_value(rid).run()
    assert not at.exception, at.exception
    assert any("read only" in c.value for c in at.caption)
    assert len(at.dataframe) == 1


def test_t03_sem_perfil_e_em_dois_blocos(projeto):  # noqa: F811
    at = _abrir("T03_Project_configuration", projeto)
    assert not at.exception, at.exception
    assert not any(s.label == "Parameter profile" for s in at.selectbox)
    textos = " ".join(m.value for m in at.markdown)
    assert "Fixed for this analysis" in textos and "Starting values" in textos
