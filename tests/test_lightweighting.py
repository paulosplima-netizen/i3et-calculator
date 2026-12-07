"""B5 (M5, redução de massa): núcleo contra a planilha recalculada com a redução ligada.

Gabarito: tests/fixtures/b5_reference.json (tools/extract_b5_reference.py, cópia da planilha
recalculada no LibreOffice com Control Panel Z9 = Yes). Duas camadas:

1. As fórmulas do M5 (linhas 5 a 32): a partir das massas de carroceria e chassi da própria
   planilha (colunas P a U) e dos seus fatores (coluna D), a troca reproduz as colunas X a AC
   e os totais (1e-12).
2. A rodada inteira de uma comparação EC da A0 com a regra de paridade: com a redução ligada,
   a equalização refeita chega ao ponto fixo da planilha (massa, potências, bateria, energia)
   a menos da divergência B1-DIV-01 (a planilha reparte de outro modo a calibração entre
   carroceria e chassi, e o aço a trocar difere em 0,1%).
"""

from __future__ import annotations

import json
import os
import shutil
import sqlite3

import pandas as pd
import pytest

from core import analysis, control_params, project, run
from core import lightweighting as lw
from core import sizing as sz

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(REPO, "data", "base_referencia.sqlite")
REF = json.load(open(os.path.join(REPO, "tests", "fixtures", "b5_reference.json"),
                     encoding="utf-8"))
M5, M4 = REF["m5"], REF["m4"]
ANTES = dict(zip(sz.ORDER, "PQRSTU"))
DEPOIS = dict(zip(sz.ORDER, ["X", "Y", "Z", "AA", "AB", "AC"]))
COL4 = dict(zip(sz.ORDER, "UVWXYZ"))
LINHAS = range(18, 33)


@pytest.fixture(scope="module")
def conn():
    c = sqlite3.connect(DB)
    yield c
    c.close()


@pytest.fixture(scope="module")
def cfg(conn):
    p = sz.params_from_base(conn)
    return lw.settings(lw.load_rules(conn), p, force=True)


def _codigo(r: int) -> str:
    v = M5["B"][str(r)]
    return str(int(v)) if isinstance(v, float) else str(v)


def _c03(pt: str) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """C02 e C03 de mentira só com o grupo A, com as massas de A+B da planilha (M5 P:U)."""
    linhas, ef = [], {}
    for r in LINHAS:
        idm = _codigo(r)
        if idm == "HSLA":
            continue
        m = M5[ANTES[pt]].get(str(r)) or 0.0
        ef[idm] = M5["D"][str(r)]
        linhas.append(dict(IDGG="A", IDM=idm, DsM=M5["C"][str(r)], ShareRole="material",
                           MshareGG=0.0, MassIDMpGG=m, Quantity=m, EF=ef[idm],
                           GHGIDMpGG=m * ef[idm], HasFactor=1, CountsAsMass=1))
    c03 = pd.DataFrame(linhas)
    c02 = pd.DataFrame([dict(IDGG="A", MassIDGG=float(c03["MassIDMpGG"].sum()))])
    return c02, c03, ef


def test_mapa_e_parametros_iguais_ao_m5(cfg):
    for r in LINHAS:
        idm = _codigo(r)
        assert cfg.costs[idm] == pytest.approx(M5["K"][str(r)], rel=1e-12), idm
        if idm in cfg.shares:
            assert cfg.shares[idm] == pytest.approx(M5["M"][str(r)], rel=1e-12, abs=1e-15)
            assert cfg.msr[idm] == pytest.approx(M5["L"][str(r)], rel=1e-12)
    assert cfg.replaced_share == pytest.approx(M5["M"]["18"], rel=1e-12)
    assert cfg.ef_ratio["HSLA"] == ("1", 1.2)


@pytest.mark.parametrize("pt", sz.ORDER)
def test_troca_reproduz_as_formulas_do_m5(cfg, pt):
    c02, c03, ef = _c03(pt)
    c02b, c03b, eff = lw.apply(c02, c03, cfg, ef)
    por = eff.set_index("IDM")
    for r in LINHAS:
        idm = _codigo(r)
        esperado = M5[DEPOIS[pt]].get(str(r)) or 0.0
        assert por.loc[idm, "ReducedKg"] == pytest.approx(esperado, rel=1e-12, abs=1e-9), idm
    s = lw.summary(eff)
    d = DEPOIS[pt]
    assert s["ReducedKg"] == pytest.approx(M5[d]["11"], rel=1e-12)
    assert s["DeltaKg"] == pytest.approx(M5[d]["15"], rel=1e-12)
    assert s["DeltaGHGKg"] == pytest.approx(M5[d]["16"], rel=1e-11)
    assert s["ReducedCostUSD"] == pytest.approx(M5[d]["5"], rel=1e-12)
    assert s["ReducedGHGKg"] == pytest.approx(M5[d]["7"], rel=1e-12)
    assert float(c02b["MassIDGG"].sum()) == pytest.approx(M5[d]["11"], rel=1e-12)
    assert float(c03b["GHGIDMpGG"].sum()) == pytest.approx(M5[d]["7"], rel=1e-12)


def test_teores_acima_de_100_sao_recusados(conn):
    p = sz.params_from_base(conn)
    p.values.update(X130="Yes", X133=0.7, X134=0.5)
    with pytest.raises(ValueError, match="I79"):
        lw.settings(lw.load_rules(conn), p)


def test_desligada_nao_muda_nada(conn):
    assert lw.settings(lw.load_rules(conn), sz.params_from_base(conn)) is None


def test_varredura_mantem_a_proporcao(cfg):
    s = lw.scale_shares(cfg, 0.3)
    assert s["4a"] == pytest.approx(0.2) and s["4b"] == pytest.approx(0.1)
    assert sum(s.values()) == pytest.approx(0.3)


# ---------------------------------------------------------------- rodada inteira
@pytest.fixture(scope="module")
def rodada(tmp_path_factory):
    path = str(tmp_path_factory.mktemp("lw") / "p.sqlite")
    shutil.copy(DB, path)
    c = sqlite3.connect(path)
    project.create(c, "Leveza")
    cfg = dict(fuel="Ethanol E100", norm="NBR", curve="SAE_J2841_EPA_USA", idefv="BR23",
               idmpv=1, idapv="A-EF", power_rule="ExcelParity", lightweighting=1)
    ida = analysis.create_ec(c, "EC leve", "A0", cfg)
    rid = run.freeze(c, ida, calculator_version="test", reference_workbook="x")
    c.commit()
    res = run.execute(c, path, rid)
    yield c, rid, ida, res
    c.close()


@pytest.mark.parametrize("pt", sz.ORDER)
def test_equalizacao_refeita_chega_ao_ponto_fixo_da_planilha(rodada, pt):
    _c, _rid, _ida, res = rodada
    r = next(x for c, x in res.values() if c["case"]["IDVPT"] == pt)["b3"]
    d = M4[COL4[pt]]
    assert r["OperatingMassKg"] == pytest.approx(d["79"], rel=5e-4)
    for row, k in (("71", "ICEPowerKW"), ("72", "EEPowerKW"), ("73", "Bat_BatteryKWh"),
                   ("74", "GeneratorKW")):
        if isinstance(d.get(row), (int, float)) and d[row]:
            assert (r[k] or 0.0) == pytest.approx(d[row], rel=5e-4), row
    assert r["EnergyWeightedMJkm"] == pytest.approx(d["87"], rel=5e-4)


@pytest.mark.parametrize("pt", sz.ORDER)
def test_c28_grava_o_efeito_da_rodada(rodada, pt):
    c, rid, _ida, _res = rodada
    idcase = sz.ORDER.index(pt) + 1
    dk, dg = c.execute("SELECT SUM(ReducedKg - OriginalKg), SUM(ReducedGHGKg - OriginalGHGKg) "
                       "FROM C28_LightweightingEffect WHERE RunID = ? AND IDCase = ?",
                       (rid, idcase)).fetchone()
    assert dk == pytest.approx(M4[COL4[pt]]["145"], rel=2e-3)
    assert dg == pytest.approx(M4[COL4[pt]]["146"], rel=2e-3)


def test_x130_espelha_a_analise(rodada):
    c, _rid, ida, _res = rodada
    ef = control_params.effective_values(c, ida, "Expert")
    assert ef["X130"].text == "Yes" and ef["X131"].value == pytest.approx(0.5)
    control_params.set_config(c, ida, "X130", "No")
    assert c.execute("SELECT LightweightingOn FROM D06_Analysis WHERE IDA = ?",
                     (ida,)).fetchone()[0] == 0
    control_params.set_config(c, ida, "X130", "Yes")


def test_soma_dos_teores_acima_de_100_e_recusada_na_gravacao(rodada):
    """Ajuste do teste do autor (07/12/2026): a T04 deixava gravar 0,6 no HSLA (soma 110%)."""
    c, _rid, ida, _res = rodada
    with pytest.raises(ValueError, match="above 100%"):
        control_params.set_value(c, ida, "X132", "Expert", value=0.6, source="teste")
    control_params.set_value(c, ida, "X132", "Expert", value=0.5, source="teste")  # soma 1
    with pytest.raises(ValueError, match="above 100%"):
        control_params.set_value(c, ida, "X135", "Expert", value=0.01, source="teste")
    control_params.restore(c, ida, "X132", "Expert")
