"""B3, passo 4: núcleo de energia (core.cycles, core.energy) contra a planilha.

As 48 colunas do 'M3 Energy Module' (6 motorizações x 4 normas x EID/PD), linhas 15 a 45,
calculadas com as entradas da própria coluna (linhas 5 a 14). Gabarito:
tests/fixtures/b3_reference.json (tools/extract_b3_reference.py).
"""

from __future__ import annotations

import json
import os
import sqlite3

import pytest

from core import cycles as cy
from core import energy as en

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF = json.load(open(os.path.join(REPO, "tests", "fixtures", "b3_reference.json"),
                     encoding="utf-8"))
ROWS = {15: "DistanceKm", 16: "TotalTimeS", 17: "IdleTimeS", 18: "AvgSpeedKmh",
        19: "AvgDrivingSpeedKmh", 20: "MaxSpeedKmh", 21: "AvgAccelMs2", 22: "MaxAccelMs2",
        23: "AvgDecelMs2", 24: "MaxDecelMs2", 25: "EIWheel", 26: "EIFromForces",
        27: "MaxPowerKW", 28: "AvgPowerKW", 29: "AvgPowerFromForcesKW", 30: "EIWheelNoRB",
        31: "KineticTotal", 32: "KineticToRB", 33: "KineticToForces", 34: "ERegen",
        35: "EEngine5F", 36: "EAero", 37: "ERolling", 38: "EInertia", 39: "EGrade",
        40: "ETransmission", 41: "ENetRequired", 42: "EnergyPTW", 43: "FuelEconomyKmL",
        44: "FuelEconomyKmKWh", 45: "RBImpact"}


@pytest.fixture(scope="module")
def data():
    c = sqlite3.connect(os.path.join(REPO, "data", "base_referencia.sqlite"))
    yield cy.load_cycles(c), cy.load_norms(c)
    c.close()


def _close(x, y, tol=1e-9):
    return abs(x - y) <= tol * max(abs(x), 1e-12) if abs(x) > 1e-9 else abs(y) < 1e-9


@pytest.mark.parametrize("col", sorted(REF["m3"]))
def test_coluna_do_m3(data, col):
    cycles, norms = data
    d = {int(k): v for k, v in REF["m3"][col].items()}
    r = en.RoadInputs(mass_kg=d[7], eta_transmission=d[6], slope=d[8], rb_usage=d[9],
                      rb_efficiency=d[10], mass_factor=d[11], rolling=d[12], drag=d[13],
                      area_m2=d[14], system_efficiency=d[5])
    # linha 43: a planilha divide M4 P11 (etanol anidro, 22,36 MJ/L); o B4 refina
    out = en.norm_summary(cycles, norms[d[3]], r, fuel_mj_per_liter=22.36)
    erros = [(row, d[row], out[k]) for row, k in ROWS.items() if not _close(d[row], out[k])]
    assert not erros, erros


def test_estatisticas_de_cada_ciclo(data):
    cycles, _ = data
    for idtc, ref in REF["cycles"].items():
        st = cy.statistics(cycles[idtc])
        assert st["DistanceKm"] == pytest.approx(ref["13"], rel=1e-12)
        assert st["TotalTimeS"] == ref["14"] and st["IdleTimeS"] == ref["15"]
        assert st["MaxSpeedKmh"] == ref["18"]


def test_pesos_da_norma_vem_do_parametro_do_projeto():
    c = sqlite3.connect(os.path.join(REPO, "data", "base_referencia.sqlite"))
    n = cy.load_norms(c, {"M3E47": 0.6})
    c.close()
    assert [p.weight for p in n["NBR"]] == pytest.approx([0.6, 0.4])
    assert [p.weight for p in n["EPA"]] == pytest.approx([0.55, 0.45])


def test_serie_segundo_a_segundo_soma_o_resumo(data):
    cycles, _ = data
    r = en.RoadInputs(mass_kg=1219.0, eta_transmission=0.95, rolling=0.0106, drag=0.333,
                      area_m2=2.16)
    s = en.per_second(cycles["NBR6601"], r, keep=True)
    assert len(s["series"]) == 1880
    assert sum(x["e_net_kj"] for x in s["series"]) == pytest.approx(s["Z"])
