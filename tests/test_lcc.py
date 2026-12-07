"""B6 · núcleo do custo de ciclo de vida (core/lcc.py) contra o M6 da planilha corrigida
(LCA_LV_i3ET_20261207.xlsx; gabarito tests/fixtures/b6_reference.json).

Paridade do módulo: o núcleo recebe as entradas exatas da planilha (M6 G188:L242) e reproduz
as seis tabelas anuais e o custo nivelado a 1e-9 (relativo), com o carbono "tudo na compra"
(LCC_CARBON_TIMING = AtPurchase), que é o que a planilha faz (R11).
"""

from __future__ import annotations

import dataclasses
import json
import os
import sqlite3

import pytest

from core import lcc
from core import sizing as sz

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join(ROOT, "data", "base_referencia.sqlite")
REF = json.load(open(os.path.join(ROOT, "tests", "fixtures", "b6_reference.json"),
                     encoding="utf-8"))["m6"]
PTS = ["ICEV", "HEV", "SHEV", "PHEV", "SPHEV", "BEV"]
COL = dict(zip(PTS, "GHIJKL"))
ROW0 = dict(zip(PTS, (11, 36, 61, 86, 111, 136)))      # ano 0 de cada bloco
#: coluna do bloco anual -> chave de cash_flow
FLOW = {"H": "ResidualUSD", "I": "PurchaseUSD", "N": "InsuranceUSD", "O": "MaintenanceUSD",
        "P": "TaxesUSD", "R": "CarbonUSD"}


def ref(col, row, default=0.0):
    v = REF.get(col, {}).get(str(row), default)
    return v if isinstance(v, (int, float)) else default


@pytest.fixture(scope="module")
def p():
    c = sqlite3.connect(BASE)
    vals = {}
    for idcp, v, t in c.execute("SELECT IDCP, DefaultValue, DefaultText FROM P30_ControlParam"):
        vals[idcp] = v if v is not None else t
    cur = c.execute("SELECT * FROM P46_CostRule")
    cols = [d[0] for d in cur.description]
    rules = {r[0]: dict(zip(cols, r)) for r in cur}
    c.close()
    pp = sz.Params(vals)
    object.__setattr__(pp, "rules", rules)
    return pp


@pytest.fixture(scope="module")
def cp(p):
    return dataclasses.replace(lcc.cost_params(p), timing="AtPurchase")


def run_block(pt, p, cp):
    L = COL[pt]
    r = lcc.rule(p.rules[pt], p)
    preco = ref(L, 202)
    kwh = ref(L, 189)
    bat = lcc.battery_price(p.rules[pt]["BatteryPriceIDCP"], p)
    em = lcc.Emissions(vehicle_gkm=ref(L, 213), use_gkm=ref(L, 214), production_kg=0.0,
                       end_of_life_kg=0.0)
    fuel_mj = ref("S", 164)                        # MJ/L do E100 (combustível da análise)
    return lcc.cash_flow(price=preco, battery_kwh=kwh,
                         battery_usd_kwh=(bat or 0.0) * 0.95, r=r, cp=cp,
                         fuel_units_year=ref(L, 201), fuel_usd_unit=cp.energy_usd_mj * fuel_mj,
                         kwh_year=ref(L, 200), elec_usd_kwh=lcc.electricity_price(cp, r),
                         emissions=em)


@pytest.mark.parametrize("pt", PTS)
def test_preco_do_veiculo(pt, p):
    L = COL[pt]
    grupos = [("BODY_CHASSIS", ref(L, 230), p("X111")), ("POWERTRAIN", ref(L, 231), p("X112")),
              ("ELECTRIC", ref(L, 232), p("X113"))]
    bat = lcc.battery_price(p.rules[pt]["BatteryPriceIDCP"], p)
    if bat is not None:
        grupos.append(("BATTERY", ref(L, 189), bat))
    _linhas, total = lcc.vehicle_price(grupos, p("X114"))
    assert total == pytest.approx(ref(L, 202), rel=1e-12)


@pytest.mark.parametrize("pt", PTS)
def test_fluxo_anual_igual_ao_da_planilha(pt, p, cp):
    out = run_block(pt, p, cp)
    r0 = ROW0[pt]
    for y in out["rows"]:
        row = r0 + y["Year"]
        for col, k in FLOW.items():
            assert y[k] == pytest.approx(ref(col, row), rel=1e-9, abs=1e-9), (col, row)
        if y["Year"] >= 1:
            assert y["LoanUSD"] == pytest.approx(ref("J", row), rel=1e-9, abs=1e-9)
            assert y["FuelUSD"] + y["ElectricityUSD"] == pytest.approx(ref("M", row), rel=1e-9)
        assert y["ChargersUSD"] == pytest.approx(ref("Q", row), abs=1e-9)


@pytest.mark.parametrize("pt", PTS)
def test_valores_presentes_e_custo_nivelado(pt, p, cp):
    out = run_block(pt, p, cp)
    t = ROW0[pt] - 1                               # linha dos VP (10, 35, 60...)
    pares = {"I": "PurchasePV", "J": "LoanPV", "M": "EnergyPV", "N": "InsurancePV",
             "O": "MaintenancePV", "P": "TaxesPV", "Q": "ChargersPV", "R": "CarbonPV",
             "S": "LCCUSD"}
    for col, k in pares.items():
        assert out[k] == pytest.approx(ref(col, t), rel=1e-9, abs=1e-9), col
    assert out["LCCUSDkm"] == pytest.approx(ref(COL[pt], 204), rel=1e-12)
    assert out["GHGgkm"] == pytest.approx(ref(COL[pt], 215), rel=1e-12)


@pytest.mark.parametrize("pt", PTS[1:])
def test_abatimento_com_carbono_igual_ao_da_planilha(pt, p, cp):
    alt, base = run_block(pt, p, cp), run_block("ICEV", p, cp)
    assert lcc.abatement(alt, base, with_carbon=True) == pytest.approx(ref(COL[pt], 216),
                                                                       rel=1e-9)


def test_horizonte_diferente_de_14_anos(p, cp):
    c20 = dataclasses.replace(cp, years=20)
    out = run_block("ICEV", p, c20)
    assert len(out["rows"]) == 21
    assert sum(y["Km"] for y in out["rows"]) == pytest.approx(cp.lifespan_km)
    assert out["rows"][20]["PurchaseUSD"] == pytest.approx(cp.discard * out["PriceUSD"])
    m = lcc.maintenance(lcc.rule(p.rules["ICEV"], p), cp, 20)
    assert m[14] == pytest.approx(cp.maint_rate_ref) and m[20] > m[14]   # mesma inclinação


def test_carbono_por_evento_soma_o_mesmo_que_na_compra(p, cp):
    em = lcc.Emissions(vehicle_gkm=25.0, use_gkm=40.0, production_kg=4000.0,
                       end_of_life_kg=200.0, events=((60000.0, 400.0), (120000.0, 400.0)))
    km_year = cp.lifespan_km / cp.years
    m = [0.0] * (cp.years + 1)
    ev = lcc.ghg_by_year(em, dataclasses.replace(cp, timing="ByEvent"), m, km_year)
    assert ev[0] == 4000.0 and ev[cp.years] > ev[1]
    assert sum(ev) == pytest.approx(5000.0 + 40.0 * cp.lifespan_km / 1000.0)
