"""Telas do B4 (T26 a T31), abertas sem navegador sobre um projeto com uma rodada EC que já
tem a fase de uso (fixture `projeto` de test_telas_010)."""

from __future__ import annotations

import pytest

pytest.importorskip("streamlit", reason="interface nao instalada neste ambiente")
from tests.test_telas_010 import _abrir, projeto  # noqa: E402,F401

TELAS = ["T26_Fuels_blends", "T27_Fuel_emission_factors", "T28_Daily_distance_utility_factor",
         "T29_Load_point_shifting", "T30_Battery_degradation", "T31_Use_phase_life_cycle"]


@pytest.mark.parametrize("tela", TELAS)
def test_abre_com_projeto(tela, projeto):  # noqa: F811
    at = _abrir(tela, projeto)
    assert not at.exception, at.exception


@pytest.mark.parametrize("tela", TELAS[:5])
def test_dados_abrem_sem_projeto(tela):
    at = _abrir(tela)
    assert not at.exception, at.exception


def test_t28_mostra_o_uf_da_planilha_sem_projeto():
    at = _abrir("T28_Daily_distance_utility_factor")
    valores = {m.label: m.value for m in at.metric}
    assert valores["Utility factor · charging adjusted"] == "74.18%"


def test_t31_tem_seis_motorizacoes_e_cinco_cenarios(projeto):  # noqa: F811
    at = _abrir("T31_Use_phase_life_cycle", projeto)
    assert len(at.dataframe[0].value) == 6
    assert len(at.selectbox[2].options) == 5


# ---------------------------------------------------------------------------------------
# Ajustes do teste do autor (07/12/2026)
# ---------------------------------------------------------------------------------------
from tests.test_telas_013 import exibido  # noqa: E402


def test_t26_catalogo_sem_rolagem_e_rotulos_dinamicos():
    at = _abrir("T26_Fuels_blends")
    df = at.dataframe[0]
    assert len(df.value) == 11 and df.proto.height >= 12 * 35
    assert list(exibido(df)["Scenario"].replace("", None).dropna()) == [
        "Ethanol E100", "Gasoline E30", "Gasoline A", "Diesel B15", "Gas VMB B0"]


def test_t29_mostra_a_figura_do_lps():
    at = _abrir("T29_Load_point_shifting")
    assert not at.exception
    assert not any("LPS_METHOD" in c.value for c in at.caption)
    assert any("operating point" in c.value for c in at.caption)


def test_t31_milhares_e_curva_tracejada(projeto):  # noqa: F811
    at = _abrir("T31_Use_phase_life_cycle", projeto)
    at = at.radio[0].set_value("kg CO₂e/vehicle").run()
    total = list(exibido(at.dataframe[0])["Total"])
    assert all("," in t for t in total)                 # 13,192.3
    import json
    spec = next(e for e in (json.loads(g.proto.spec) for g in at.get("arrow_vega_lite_chart"))
                if "layer" in e)
    marcas = [c["mark"] for c in spec["layer"]]
    assert {"type": "line", "strokeDash": [5, 4], "strokeWidth": 1.5} in marcas
    assert any(m.get("type") == "point" for m in marcas)


def test_t03_freeze_and_run_e_veiculos_em_ordem(projeto):  # noqa: F811
    at = _abrir("T03_Project_configuration", projeto)
    assert any(b.label == "Freeze and run" for b in at.button)
    at = at.radio[0].set_value("FC").run()
    ms = at.multiselect[0]
    nomes = [o.split(" · ")[0] for o in ms.options]
    assert nomes == sorted(nomes, key=str.lower)
    assert "BYD DOLPHIN MINI · BEV" in ms.options


def test_t04_configuracao_editavel(projeto):  # noqa: F811
    import shutil
    import sqlite3
    import tempfile

    from core import control_params as cp
    d = tempfile.mkdtemp()
    path = shutil.copy(projeto[0], d)
    c = sqlite3.connect(path)
    ida = c.execute("SELECT MAX(IDA) FROM D06_Analysis").fetchone()[0]
    cp.set_config(c, ida, "X27", "NBR_16567")
    cp.set_config(c, ida, "X31", "WLTC")
    cp.set_config(c, ida, "X90", "BR23")
    cp.set_config(c, ida, "X19", "Gasoline E30")
    ef = cp.effective_values(c, ida, "Expert")
    assert (ef["X27"].text, ef["X31"].text, ef["X19"].text) == \
        ("NBR_16567", "WLTC", "Gasoline E30")
    assert c.execute("SELECT TestNorm, DistanceCurve, FuelScenario FROM D06_Analysis "
                     "WHERE IDA = ?", (ida,)).fetchone() == ("WLTC", "NBR_16567",
                                                             "Gasoline E30")
    cp.set_config(c, ida, "X19", "Ethanol E100")         # o padrão apaga a alteração
    assert c.execute("SELECT COUNT(*) FROM D08_ControlParamValue WHERE IDA = ? AND "
                     "IDCP = 'X19'", (ida,)).fetchone()[0] == 0
    with pytest.raises(ValueError):
        cp.set_config(c, ida, "X31", "XYZ")
    c.close()
    at = _abrir("T04_Selected_parameters", (path, projeto[1]))
    at = at.text_input[0].set_value("test cycle").run()
    assert not at.exception
    assert any(s.value == "WLTC" for s in at.selectbox if s.key == "vX31")
