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
