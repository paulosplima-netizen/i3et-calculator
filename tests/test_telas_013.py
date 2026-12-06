"""Telas do B3 (T19 a T25, T44), abertas sem navegador sobre um projeto com uma rodada EC
calculada pelo M3 (fixture `projeto` de test_telas_010)."""

from __future__ import annotations

import pytest

pytest.importorskip("streamlit", reason="interface nao instalada neste ambiente")
from tests.test_telas_010 import _abrir, projeto  # noqa: E402,F401

TELAS = ["T19_Test_cycles", "T20_Performance_parameters", "T21_Powertrain_architecture",
         "T22_Energy_results", "T23_Power_sizing", "T24_Battery_sizing", "T25_Equalization",
         "T44_Autonomy_sweep"]


@pytest.mark.parametrize("tela", TELAS)
def test_abre_com_projeto(tela, projeto):  # noqa: F811
    at = _abrir(tela, projeto)
    assert not at.exception, at.exception


@pytest.mark.parametrize("tela", ["T19_Test_cycles", "T21_Powertrain_architecture"])
def test_referencia_abre_sem_projeto(tela):
    at = _abrir(tela)
    assert not at.exception, at.exception
    assert len(at.dataframe) > 0


def test_t19_tem_seis_ciclos_e_quatro_normas(projeto):  # noqa: F811
    at = _abrir("T19_Test_cycles", projeto)
    normas = at.dataframe[0].value
    assert set(normas["Norm"]) == {"NBR", "EPA", "NEDC", "WLTC"}
    assert len(at.dataframe[1].value) == 6


def test_t23_mostra_a_folga_e_as_seis_motorizacoes(projeto):  # noqa: F811
    at = _abrir("T23_Power_sizing", projeto)
    assert any("Margin" in m.label for m in at.metric)
    assert len(at.dataframe[0].value) == 6


def test_t25_convergiu(projeto):  # noqa: F811
    at = _abrir("T25_Equalization", projeto)
    valores = {m.label: m.value for m in at.metric}
    assert valores["Status"] == "Converged"


def test_t44_varredura_curta(projeto):  # noqa: F811
    at = _abrir("T44_Autonomy_sweep", projeto)
    at = at.number_input[0].set_value(300.0).run()
    at = at.number_input[1].set_value(400.0).run()
    at = at.number_input[2].set_value(100.0).run()
    at = at.button[0].click().run()
    assert not at.exception, at.exception
    tabela = at.dataframe[0].value
    assert list(tabela["Range (km)"]) == [300.0, 400.0]
    assert tabela["Battery (kWh)"].iloc[1] > tabela["Battery (kWh)"].iloc[0]



def test_t25_casas_do_formato(projeto):  # noqa: F811
    """T25 segue o formato do projeto (T47): massa e potência com 1 casa no padrão."""
    at = _abrir("T25_Equalization", projeto)
    cfg = at.dataframe[0].proto.columns
    assert "Operating mass (kg)" in cfg and '"%.1f"' in cfg
