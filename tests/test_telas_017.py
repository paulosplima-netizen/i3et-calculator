"""Tela da E1 (T36 · Sensitivity), aberta sem navegador."""

from __future__ import annotations

import shutil
import sqlite3
import tempfile

import pytest

pytest.importorskip("streamlit", reason="interface nao instalada neste ambiente")
from tests.test_telas_010 import _abrir, projeto  # noqa: E402,F401


@pytest.fixture(scope="module")
def copia(projeto):  # noqa: F811
    d = tempfile.mkdtemp()
    return shutil.copy(projeto[0], d), projeto[1]


def _botao(at, inicio):
    return next(b for b in at.button if b.label.startswith(inicio))


def test_t36_abre_e_pede_o_calculo(copia):
    at = _abrir("T36_Sensitivity", copia)
    assert not at.exception, at.exception
    assert len(at.tabs) == 5
    assert any(b.label.startswith("Calculate") for b in at.button)


def test_t36_tornado_calcula_e_mostra(copia):
    at = _abrir("T36_Sensitivity", copia)
    at = _botao(at, "Calculate").click().run()
    assert not at.exception, at.exception
    c = sqlite3.connect(copia[0])
    n = c.execute("SELECT COUNT(DISTINCT PointHash) FROM C36_SensitivityPoint").fetchone()[0]
    c.close()
    assert n >= 2 * 11 + 1           # base + 11 parâmetros com faixa × 2
    at = _abrir("T36_Sensitivity", copia)        # do cache: sem botão na aba do tornado
    assert not at.exception, at.exception
    assert any("Range of the change" in m.value for m in at.markdown)


def test_t36_salva_cenario_do_usuario(copia):
    at = _abrir("T36_Sensitivity", copia)
    at.text_input(key="t36_nsn").set_value("Rede suja")
    at = at.run()
    c = sqlite3.connect(copia[0])
    c.execute("INSERT INTO D23_UserScenario (IDUS, IDA, DsUS) VALUES ('US-9', 1, 'Rede suja')")
    c.execute("INSERT INTO D24_UserScenarioValue VALUES ('US-9', 'X79', 1.5, 'Ratio')")
    c.commit()
    c.close()
    at = _abrir("T36_Sensitivity", copia)
    assert not at.exception, at.exception
    ms = next(m for m in at.multiselect if m.label == "Scenarios")
    assert "US-9" in ms.value


def test_t41_mostra_o_nome_das_rodadas(copia):
    c = sqlite3.connect(copia[0])
    rid = c.execute("SELECT RunID FROM D09_Run ORDER BY RunSeq LIMIT 1").fetchone()[0]
    c.execute("UPDATE D09_Run SET RunName = 'Caso base' WHERE RunID = ?", (rid,))
    c.commit()
    c.close()
    at = _abrir("T41_Validate_and_freeze", copia)
    assert not at.exception, at.exception
    assert any(t.label == "Run name (optional)" for t in at.text_input)
    at = _abrir("T36_Sensitivity", copia)
    assert not at.exception, at.exception
    assert any("Caso base" in str(o) for s in at.selectbox if s.label == "Run"
               for o in s.options) or any("Caso base" in c.value for c in at.caption)
