"""Telas do B6 (T34, T35, T45), abertas sem navegador."""

from __future__ import annotations

import shutil
import sqlite3
import tempfile

import pytest

pytest.importorskip("streamlit", reason="interface nao instalada neste ambiente")
from tests.test_telas_010 import _abrir, projeto  # noqa: E402,F401


def test_t35_custo_de_ciclo_de_vida(projeto):  # noqa: F811
    at = _abrir("T35_Life_cycle_cost", projeto)
    assert not at.exception, at.exception
    assert len(at.tabs) == 6
    assert any("Horizon 14 years" in c.value for c in at.caption)
    at = at.radio[1].set_value("R$").run() if len(at.radio) > 1 else at
    assert not at.exception, at.exception


def test_t45_abatimento_com_e_sem_carbono(projeto):  # noqa: F811
    at = _abrir("T45_Abatement_cost", projeto)
    assert not at.exception, at.exception
    assert any("Comparator" in c.value for c in at.caption)
    at = at.toggle[0].set_value(True).run()
    assert not at.exception, at.exception


def test_t34_grava_parametro_de_escolha(projeto):  # noqa: F811
    d = tempfile.mkdtemp()
    path = shutil.copy(projeto[0], d)
    at = _abrir("T34_Life_cycle_cost_parameters", (path, projeto[1]))
    assert not at.exception, at.exception
    sel = next(s for s in at.selectbox if "CM_EMISSIONS" in s.label)
    at = sel.set_value("Yes").run()
    at = next(b for b in at.button if b.label == "Save parameters").click().run()
    assert not at.exception, at.exception
    c = sqlite3.connect(path)
    assert c.execute("SELECT ValueText FROM D08_ControlParamValue WHERE IDCP = 'CM_EMISSIONS'"
                     ).fetchone() == ("Yes",)
    c.close()
