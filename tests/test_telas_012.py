"""Telas do B2 (T39, T40, T42): so o usuario master as ve; abertas sem navegador."""

from __future__ import annotations

import pytest

pytest.importorskip("streamlit", reason="interface nao instalada neste ambiente")
from core import market_data as md  # noqa: E402
from tests.test_telas_010 import _abrir  # noqa: E402

TELAS = ["T39_PBEV_import", "T40_FENABRAVE_import", "T42_Weighted_references"]


@pytest.mark.parametrize("tela", TELAS)
def test_sem_entrar_como_master_a_tela_explica_e_nao_mostra_dados(tela):
    at = _abrir(tela)
    assert not at.exception, at.exception
    assert any("master user only" in i.value for i in at.info)
    assert len(at.dataframe) == 0 and len(at.metric) == 0
    assert len(at.text_input) == 0                       # nao ha campo de senha nas telas


@pytest.mark.parametrize("tela", TELAS)
def test_usuario_comum_nao_ve_as_tabelas(tela):
    at = _abrir(tela, user_email="u@x.org", user_role="User", master_ok=False)
    assert not at.exception, at.exception
    assert any("master user only" in i.value for i in at.info)
    assert len(at.dataframe) == 0 and len(at.metric) == 0


@pytest.mark.parametrize("tela", TELAS)
def test_master_ve_as_tabelas(tela):
    at = _abrir(tela, user_email="m@x.org", user_role="Master", master_ok=True)
    assert not at.exception, at.exception
    assert len(at.dataframe) > 0


def test_t39_mostra_a_edicao_e_o_vinculo():
    at = _abrir("T39_PBEV_import", master_ok=True)
    assert not at.exception, at.exception
    ed = at.dataframe[0].value
    assert ed["Edition ID"].tolist() == ["PBEV2026"] and int(ed["Records"].iloc[0]) == 843
    assert ed["Title"].iloc[0] == "PBEV 2026 (tabela do modelo i3ET em Excel)"
    assert ed["Adopted in the app"].tolist() == ["Yes"]                # decisao de 06/12
    assert not any(b.key == "pbev_adopt" for b in at.button)          # ja e a adotada
    assert ed["Market vehicles associated"].iloc[0] == "92 of 148"
    assoc = at.dataframe[2].value
    assert list(assoc.columns) == ["Market vehicle", "Powertrain", "PBEV INMETRO record",
                                   "Origin",
                                   "Similarity", "Alert", "Note"]
    alertas = assoc[assoc["Alert"] != ""]["Market vehicle"].tolist()
    assert {"HONDA CITY", "GWM HAVAL H6", "TOYOTA RAV4"} <= set(alertas)  # da planilha
    assert (assoc["Origin"] == "Workbook").sum() == 92
    assert any("92 Workbook" in c.value for c in at.caption)


def test_t39_tabela_mostra_seis_colunas_e_todas_sob_pedido():
    """Decisao de 03/12/2026: ao abrir, categoria, marca, modelo, versao, motor e tipo de
    propulsao; a opcao "Show all columns" mostra as demais."""
    at = _abrir("T39_PBEV_import", master_ok=True)
    tabela = at.dataframe[1].value
    assert list(tabela.columns) == ["Category", "Brand", "Model", "Version", "Engine",
                                    "Propulsion type"]
    assert len(tabela) == 843
    at.checkbox(key="pbev_all_cols").check().run()
    assert not at.exception, at.exception
    todas = at.dataframe[1].value
    assert len(todas.columns) == 1 + 4 + len(md.PBEV_FIELD_NAMES)       # IDPBR + 4 + 24
    assert list(todas.columns[:7]) == ["IDPBR", "Category", "Brand", "Model", "Version",
                                       "Engine", "Propulsion type"]


def test_t39_escolha_do_registro_lista_os_compativeis_primeiro():
    at = _abrir("T39_PBEV_import", master_ok=True)
    at.selectbox(key="pbev_mv").set_value(8).run()                     # FIAT ARGO (ICEV)
    assert not at.exception, at.exception
    registro = at.selectbox(key="pbev_rec_8")
    assert registro.options[0].startswith("— no PBEV INMETRO record")
    assert "ARGO" in registro.options[1] and "Combustão" in registro.options[1]
    assert not any("Elétrico" in o for o in registro.options[1:])     # so compativeis


def test_t40_lista_os_111_modelos_e_os_ajustados():
    at = _abrir("T40_FENABRAVE_import", master_ok=True)
    assert not at.exception, at.exception
    assert at.dataframe[0].value["Adopted"].tolist() == ["Yes"]      # Sim/Nao, nao 1/0
    assert at.dataframe[0].value["Adopted in the app"].tolist() == ["Yes"]
    tot = at.dataframe[1].value                       # semitotais do boletim x adotado
    assert tot["Units (source)"].tolist() == [1872220, 552062, 2424282]
    assert tot["Units (adopted)"].tolist() == [1872219, 552062, 2424281]
    assert tot["Difference"].tolist() == [1, 0, 1]
    assert tot["Class"].tolist() == ["V (cars)", "CL (light commercials)", "V + CL"]
    assert len(at.dataframe[2].value) == 111
    ajustados = at.dataframe[3].value
    assert 0 < len(ajustados) < 20
    assert (ajustados["Units (source)"] != ajustados["Units (adopted)"]).all()


def test_t42_recalcula_igual_ao_modelo_e_mostra_a_cobertura():
    at = _abrir("T42_Weighted_references", master_ok=True)
    assert not at.exception, at.exception
    valores = {m.label: m.value for m in at.metric}
    assert valores["Market total, 2025 (FENABRAVE)"] == "2,549,462"
    assert valores["Top 50 + top 50 (FENABRAVE)"] == "2,424,281"
    assert valores["Segments / market"] == "78.8%"
    quadro = next(d.value for d in at.dataframe if "Group" in d.value.columns)
    assert int(quadro["Total"].sum()) == 2424281
    pesos = next(d.value for d in at.dataframe if "Difference" in d.value.columns)
    assert pesos["Difference"].abs().max() < 1e-6
    categoria = next(b for b in at.selectbox if b.label == "Category")
    categoria.select("A4 · PUT Large Regular").run()
    assert not at.exception, at.exception
    pesos = next(d.value for d in at.dataframe if "Difference" in d.value.columns)
    assert pesos["Difference"].abs().max() < 1e-6
