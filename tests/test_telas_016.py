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


def test_t04_indice_das_entradas(projeto):  # noqa: F811
    """Ajuste do teste do B6 (08/12/2026): filtro por módulo, "also on" e quadro das
    entradas em forma de tabela."""
    from ui import param_index as pi
    from ui import state
    c = sqlite3.connect(projeto[0])
    onde = pi.also_on(c, state.REPO)
    assert "T34" in onde["LCC_CARBON_TIMING"] and "T30" in onde["X53"]
    t = pi.other_inputs(c, 1)
    assert {"T13", "T15", "T46", "T33"} <= set(t["Screen"])
    assert t.loc[t["Screen"] == "T13", "Choice of this analysis"].iloc[0].startswith("1 · ")
    c.close()
    at = _abrir("T04_Selected_parameters", projeto)
    assert not at.exception, at.exception
    at = next(s for s in at.selectbox if s.label == "Module").set_value("M6").run()
    assert not at.exception, at.exception
    assert any("Other inputs" in m.value for m in at.markdown)


def test_t03_rotulo_dos_parametros_de_massa(projeto):  # noqa: F811
    at = _abrir("T03_Project_configuration", projeto)
    assert not at.exception, at.exception
    sel = next(s for s in at.selectbox if s.label == "Mass parameters")
    assert sel.options[0].startswith("1 · Original")
