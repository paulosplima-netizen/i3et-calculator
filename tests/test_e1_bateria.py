"""Bateria de tração pela vida da bateria (BATT_METHOD = BatteryLife; docs/23 seção 9).

Alocação pelo uso, forma 2: trocas a cada X75 dentro da vida do veículo (produção da nova e
fim de vida da retirada, no km da troca); no fim de vida, o veículo fica com a parcela usada
do fim de vida da última bateria e recebe o crédito da parcela não usada da produção.
"""

from __future__ import annotations

import shutil
import sqlite3

import pytest

from core import analysis, control_params, lcc, maintenance, project, run

DB = "data/base_referencia.sqlite"
CFG = dict(fuel="Ethanol E100", norm="NBR", curve="SAE_J2841_EPA_USA", idefv="BR23",
           idmpv=1, idapv="A-EF", power_rule="ExcelParity", lightweighting=0)
M, E = 1000.0, 200.0


# ------------------------------------------------------------------ regra (MT4)
@pytest.mark.parametrize("lb, n, u", [(100e3, 1, 1.0), (120e3, 1, 80 / 120), (400e3, 0, 0.5),
                                      (200e3, 0, 1.0), (60e3, 3, 20 / 60)])
def test_total_e_vida_do_veiculo_sobre_vida_da_bateria(lb, n, u):
    b = maintenance.battery_life(life_km=200e3, battery_life_km=lb, production_kg=M,
                                 eol_kg=E, second_life=1.0)
    assert b["count"] == n and b["used_share"] == pytest.approx(u)
    assert [e["EventKm"] for e in b["events"]] == [k * lb for k in range(1, n + 1)]
    total = M + b["replacements_kg"] + b["eol_share"] * E - b["credit_kg"]
    assert total == pytest.approx(200e3 / lb * (M + E))


def test_sem_segunda_vida_a_ultima_bateria_conta_inteira():
    b = maintenance.battery_life(life_km=200e3, battery_life_km=400e3, production_kg=M,
                                 eol_kg=E, second_life=0.0)
    assert b["credit_kg"] == 0.0 and b["eol_share"] == 1.0


def test_fracao_de_segunda_vida():
    b = maintenance.battery_life(life_km=200e3, battery_life_km=400e3, production_kg=M,
                                 eol_kg=E, second_life=0.4)
    assert b["credit_kg"] == pytest.approx(0.4 * 0.5 * M)
    assert b["eol_share"] == pytest.approx(1 - 0.4 * 0.5)


@pytest.mark.parametrize("kw", [dict(battery_life_km=0.0, second_life=1.0),
                                dict(battery_life_km=1e5, second_life=1.5)])
def test_entradas_invalidas(kw):
    with pytest.raises(ValueError):
        maintenance.battery_life(life_km=200e3, production_kg=M, eol_kg=E, **kw)


def test_custo_troca_no_ano_e_residual_no_fim():
    cp = lcc.CostParams(**{**_cp_base(), "battery_method": "BatteryLife",
                           "battery_life_km": 120e3, "second_life": 1.0})
    f = lcc.battery_by_year(cp, 14, 200e3 / 14, 1000.0)
    assert f[lcc.year_of_km(120e3, 200e3 / 14, 14)] == 1000.0
    assert f[14] == pytest.approx(-1000.0 / 3)
    assert lcc.battery_by_year(lcc.CostParams(**_cp_base()), 14, 1.0, 1000.0) is None


def _cp_base() -> dict:
    campos = lcc.CostParams.__dataclass_fields__
    base = {k: 0.0 for k in campos}
    base.update(terminal="Discard", timing="ByEvent", cm_on=False, years=14, loan_years=1,
                lifespan_km=200e3, battery_life_km=200e3, own_price_brl={},
                battery_method="Workbook", second_life=1.0)
    return base


# ------------------------------------------------------------------ rodada completa
@pytest.fixture(scope="module")
def rodadas(tmp_path_factory):
    out = {}
    for nome, ajustes in [("wb", {}), ("bl120", {"BATT_METHOD": "BatteryLife", "X75": 120.0}),
                          ("bl400f0", {"BATT_METHOD": "BatteryLife", "X75": 400.0,
                                       "BATT_SECOND_LIFE": 0.0})]:
        p = str(tmp_path_factory.mktemp(nome) / "p.sqlite")
        shutil.copy(DB, p)
        c = sqlite3.connect(p)
        project.create(c, nome)
        ida = analysis.create_ec(c, "EC", "A0", CFG)
        for k, v in ajustes.items():
            control_params.set_value(c, ida, k, "Expert", source="teste",
                                     **({"text": v} if isinstance(v, str) else {"value": v}))
        rid = run.freeze(c, ida, calculator_version="t", reference_workbook="x")
        c.commit()
        run.execute(c, p, rid)
        out[nome] = (c, rid)
    yield out
    for c, _ in out.values():
        c.close()


def _c26(c, rid):
    return {r[0]: r[1:] for r in c.execute(
        "SELECT IDCase, ProductionKg, ReplacementsKg, EndOfLifeKg, "
        "COALESCE(SecondLifeCreditKg, 0), TotalKg FROM C26_CradleToGrave "
        "WHERE RunID = ? AND IDVF = 'E100'", (rid,))}


def test_padrao_da_planilha_nao_muda(rodadas):
    c, rid = rodadas["wb"]
    assert all(v[3] == 0.0 for v in _c26(c, rid).values())
    assert c.execute("SELECT COUNT(*) FROM C15_Replacement WHERE RunID = ? AND "
                     "IDMI = 'BATT_TRAC'", (rid,)).fetchone()[0] == 0


def test_bev_com_vida_de_120_mil_km(rodadas):
    c, rid = rodadas["bl120"]
    cw, rw = rodadas["wb"]
    m = c.execute("SELECT GHGkg FROM C35_VehicleLifeStage WHERE RunID = ? AND IDCase = 6 "
                  "AND SubStage = 'TRACTION_BATTERY' AND Stage = 'INITIAL_PRODUCTION'",
                  (rid,)).fetchone()[0]
    kwh, fb = c.execute("SELECT BatteryKWh, FactorBattery FROM C16_EndOfLife WHERE RunID = ? "
                        "AND IDCase = 6", (rid,)).fetchone()
    e = kwh * fb
    a, b = _c26(c, rid)[6], _c26(cw, rw)[6]
    assert a[1] - b[1] == pytest.approx(m + e)                 # uma troca
    assert a[3] == pytest.approx(-m / 3)                       # crédito: 1/3 não usado
    assert b[2] - a[2] == pytest.approx(e / 3)                 # fim de vida: 2/3 de E
    bateria = a[4] - b[4] + (m + e)                            # o que a bateria pesa agora
    assert bateria == pytest.approx(200 / 120 * (m + e))
    ano = c.execute("SELECT MAX(Year) FROM C27_CumulativeGHG WHERE RunID = ?",
                    (rid,)).fetchone()[0]
    fim = c.execute("SELECT CumulativeKg FROM C27_CumulativeGHG WHERE RunID = ? AND "
                    "IDCase = 6 AND IDVF = 'E100' AND Year = ?", (rid, ano)).fetchone()[0]
    assert fim == pytest.approx(a[4])


def test_sem_segunda_vida_e_bateria_longa_igual_a_planilha_no_gee(rodadas):
    c, rid = rodadas["bl400f0"]
    cw, rw = rodadas["wb"]
    for k, v in _c26(c, rid).items():
        assert v[4] == pytest.approx(_c26(cw, rw)[k][4])


def test_hev_tambem_troca_e_custo_acompanha(rodadas):
    c, rid = rodadas["bl120"]
    cw, rw = rodadas["wb"]
    assert c.execute("SELECT COUNT(*) FROM C15_Replacement WHERE RunID = ? AND IDCase = 2 "
                     "AND IDMI = 'BATT_TRAC'", (rid,)).fetchone()[0] == 1
    l1 = dict(c.execute("SELECT IDCase, LCCUSDkm FROM C31_LifeCycleCost WHERE RunID = ? "
                        "AND IDVF = 'E100'", (rid,)))
    l0 = dict(cw.execute("SELECT IDCase, LCCUSDkm FROM C31_LifeCycleCost WHERE RunID = ? "
                         "AND IDVF = 'E100'", (rw,)))
    assert l1[1] == pytest.approx(l0[1])          # ICEV: sem bateria de tração
    assert l1[2] > l0[2]                          # HEV passa a trocar


def test_validacao_dos_parametros(tmp_path):
    p = str(tmp_path / "v.sqlite")
    shutil.copy(DB, p)
    c = sqlite3.connect(p)
    project.create(c, "v")
    ida = analysis.create_ec(c, "EC", "A0", CFG)
    with pytest.raises(ValueError):
        control_params.set_value(c, ida, "BATT_SECOND_LIFE", "Expert", value=1.2, source="t")
    with pytest.raises(ValueError):
        control_params.set_value(c, ida, "BATT_METHOD", "Expert", text="Outro", source="t")
    c.close()
