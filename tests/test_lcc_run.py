"""B6 · custo de ciclo de vida na rodada completa (core/lcc_run.py, C29 a C31) contra o M6 da
planilha corrigida (LCA_LV_i3ET_20261207.xlsx).

A rodada herda as pequenas diferenças da fabricação por km do B4 (até 0,02 g/km); com o
carbono "tudo na compra" (como a planilha) o custo nivelado fica a 1e-5 e o preço é exato.
"""

from __future__ import annotations

import json
import os
import shutil
import sqlite3

import pytest

from core import analysis, control_params, project, run

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, "data", "base_referencia.sqlite")
REF = json.load(open(os.path.join(ROOT, "tests", "fixtures", "b6_reference.json"),
                     encoding="utf-8"))
M6 = REF["m6"]
COL = dict(zip(["ICEV", "HEV", "SHEV", "PHEV", "SPHEV", "BEV"], "GHIJKL"))


def _rodada(tmp_path_factory, timing: str | None, cm: bool = False):
    path = str(tmp_path_factory.mktemp("lcc") / "p.sqlite")
    shutil.copy(DB, path)
    c = sqlite3.connect(path)
    project.create(c, "Custo")
    cfg = dict(fuel="Ethanol E100", norm="NBR", curve="SAE_J2841_EPA_USA", idefv="BR23",
               idmpv=1, idapv="A-EF", power_rule="ExcelParity", lightweighting=0)
    ida = analysis.create_ec(c, "EC custo", "A0", cfg)
    if timing:
        control_params.set_value(c, ida, "LCC_CARBON_TIMING", "Expert", text=timing,
                                 source="teste")
    if cm:
        control_params.set_value(c, ida, "CM_EMISSIONS", "Expert", text="Yes", source="teste")
    rid = run.freeze(c, ida, calculator_version="test", reference_workbook="x")
    c.commit()
    run.execute(c, path, rid)
    return c, rid


@pytest.fixture(scope="module")
def na_compra(tmp_path_factory):
    c, rid = _rodada(tmp_path_factory, "AtPurchase")
    yield c, rid
    c.close()


def _c31(c, rid, idvf="E100"):
    cur = c.execute("SELECT d.IDVPT, l.* FROM C31_LifeCycleCost l JOIN D07_AnalysisVehicle d "
                    "ON d.IDA = l.IDA AND d.IDCase = l.IDCase WHERE l.RunID = ? AND l.IDVF = ?",
                    (rid, idvf))
    cols = [x[0] for x in cur.description]
    return {r[0]: dict(zip(cols, r)) for r in cur}


def test_preco_e_custo_nivelado_da_rodada(na_compra):
    c, rid = na_compra
    lin = _c31(c, rid)
    assert set(lin) == set(COL)
    for pt, L in COL.items():
        assert lin[pt]["PriceUSD"] == pytest.approx(M6[L]["202"], rel=1e-12), pt
        assert lin[pt]["LCCUSDkm"] == pytest.approx(M6[L]["204"], rel=1e-5), pt
        assert lin[pt]["IsAnalysisFuel"] == 1


def test_cinco_combustiveis_e_fluxo_anual(na_compra):
    c, rid = na_compra
    n = c.execute("SELECT COUNT(DISTINCT IDVF), COUNT(*) FROM C31_LifeCycleCost WHERE RunID = ?",
                  (rid,)).fetchone()
    assert n == (5, 30)
    anos = c.execute("SELECT COUNT(*) FROM C30_CostCashFlow WHERE RunID = ?", (rid,)).fetchone()
    assert anos[0] == 30 * 15
    assert c.execute("SELECT COUNT(*) FROM C29_VehiclePrice WHERE RunID = ?",
                     (rid,)).fetchone()[0] == 1 * 3 + 5 * 4     # ICEV sem bateria de tração


def test_abatimento_e_marcas(na_compra):
    c, rid = na_compra
    lin = _c31(c, rid)
    assert lin["ICEV"]["AbatementFlag"] == "Base"
    for pt in ("HEV", "SHEV", "PHEV", "SPHEV", "BEV"):
        assert lin[pt]["AbatementCarbonUSDt"] == pytest.approx(M6[COL[pt]]["216"], rel=1e-2)
        assert lin[pt]["AbatementUSDt"] > lin[pt]["AbatementCarbonUSDt"] * 0.9
        assert lin[pt]["AbatementFlag"] == "Ok"


def test_soma_descontada_do_fluxo_e_o_custo_de_ciclo_de_vida(na_compra):
    c, rid = na_compra
    taxa = 0.05
    for idcase, idvf, lccu in c.execute("SELECT IDCase, IDVF, LCCUSD FROM C31_LifeCycleCost "
                                        "WHERE RunID = ?", (rid,)).fetchall():
        soma = sum(t / (1 + taxa) ** y for y, t in c.execute(
            "SELECT Year, TotalUSD FROM C30_CostCashFlow WHERE RunID = ? AND IDCase = ? "
            "AND IDVF = ?", (rid, idcase, idvf)))
        assert soma == pytest.approx(lccu, rel=1e-12)


def test_carbono_por_evento_e_o_padrao(tmp_path_factory, na_compra):
    c, rid = _rodada(tmp_path_factory, None)
    ev, cp = _c31(c, rid), _c31(*na_compra)
    for pt in COL:
        # mesmo carbono no total, mas reposições e fim de vida mais tarde: VP menor
        assert ev[pt]["CarbonPV"] < cp[pt]["CarbonPV"]
        assert ev[pt]["PriceUSD"] == cp[pt]["PriceUSD"]
    c.close()


@pytest.mark.parametrize("idvf", ["GASC", "DSLB"])
def test_outros_combustiveis_como_a_planilha_recalculada(na_compra, idvf):
    """Gabarito: a planilha recalculada no LibreOffice com outro combustível da análise."""
    c, rid = na_compra
    lin = _c31(c, rid, idvf)
    ref = REF["fuels"][idvf]
    for pt, L in COL.items():
        assert lin[pt]["LCCUSDkm"] == pytest.approx(ref[L]["204"], rel=1e-5), pt
        assert lin[pt]["GHGgkm"] == pytest.approx(ref[L]["215"], rel=1e-3), pt


def test_metano_veicular_tem_preco_por_paridade(na_compra):
    """A planilha não tem preço do VMB no M6 (#N/A, B6-DIV-03): o aplicativo usa a paridade
    energética (US$/MJ × MJ/Nm³)."""
    c, rid = na_compra
    assert REF["fuels"]["VMB"]["G"]["204"] == "#N/A"
    lin = _c31(c, rid, "VMB")
    assert all(x["LCCUSDkm"] > 0 for x in lin.values())


def test_manutencao_corretiva_ligada(tmp_path_factory, na_compra):
    """CM_EMISSIONS = Yes: taxa de manutenção do M6 (soma 28% no ICEV, H288) × produção sem
    a bateria de tração × 1,0, na pegada (C26, C27, C35), no carbono e no abatimento."""
    c, rid = _rodada(tmp_path_factory, "AtPurchase", cm=True)
    c0, rid0 = na_compra
    g = c.execute("SELECT ProductionKg, CorrectiveKg, VehicleKg, TotalKg FROM C26_CradleToGrave "
                  "WHERE RunID = ? AND IDCase = 1 AND IDVF = 'E100'", (rid,)).fetchone()
    assert g[1] == pytest.approx(0.28 * g[0], rel=1e-9)          # ICEV sem bateria de tração
    g0 = c0.execute("SELECT VehicleKg, CorrectiveKg FROM C26_CradleToGrave WHERE RunID = ? "
                    "AND IDCase = 1 AND IDVF = 'E100'", (rid0,)).fetchone()
    assert g0[1] == 0 and g[2] == pytest.approx(g0[0] + g[1])
    fim = c.execute("SELECT MAX(Year), CumulativeKg FROM C27_CumulativeGHG WHERE RunID = ? "
                    "AND IDCase = 1 AND IDVF = 'E100'", (rid,)).fetchone()
    assert fim[1] == pytest.approx(g[3])
    assert c.execute("SELECT GHGkg FROM C35_VehicleLifeStage WHERE RunID = ? AND IDCase = 1 "
                     "AND SubStage = 'CORRECTIVE'", (rid,)).fetchone()[0] == pytest.approx(g[1])
    on, off = _c31(c, rid), _c31(c0, rid0)
    assert on["ICEV"]["GHGgkm"] == pytest.approx(off["ICEV"]["GHGgkm"] + g[1] * 1000 / 200000)
    assert on["ICEV"]["CarbonPV"] > off["ICEV"]["CarbonPV"]
    assert on["ICEV"]["PriceUSD"] == off["ICEV"]["PriceUSD"]
    c.close()
