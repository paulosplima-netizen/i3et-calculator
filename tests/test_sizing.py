"""B3, passo 4: eficiência do caminho, energia exigida, potência e bateria (core.sizing)
contra o 'M4 GHG CTG Module' (linhas 52 a 90 e 160), com as massas da rodada gravada.
"""

from __future__ import annotations

import json
import os
import sqlite3

import pytest

from core import sizing as sz

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF = json.load(open(os.path.join(REPO, "tests", "fixtures", "b3_reference.json"),
                     encoding="utf-8"))
M4 = REF["m4"]
COL = dict(zip(sz.ORDER, "UVWXYZ"))
ROWS = {"52": "EngineEfficiency", "60": "PathEfficiency",
        "61": "PathEfficiencyWithTransmission", "62": "ApparentEfficiency",
        "64": "Displacement", "67": "IdleEnergy", "69": "RequiredPowerKW", "71": "ICEPowerKW",
        "72": "EEPowerKW", "73": "Bat_BatteryKWh", "74": "GeneratorKW",
        "76": "Bat_ResultRangeKm", "83": "EnergyTankMJkm", "84": "EnergyPlugMJkm",
        "87": "EnergyWeightedMJkm", "89": "Bat_KmPerKWh", "90": "Bat_ElectricRangeKm",
        "160": "Auxiliaries"}


def vehicle():
    return sz.Vehicle(
        reference_power_kw=M4["U"]["70"], displacement_l=M4["U"]["64"],
        road={pt: sz.Road(*(M4[COL[pt]][r] for r in ("147", "148", "149", "150")))
              for pt in sz.ORDER})


@pytest.fixture(scope="module")
def passo():
    c = sqlite3.connect(os.path.join(REPO, "data", "base_referencia.sqlite"))
    p = sz.params_from_base(c)
    st = sz.size_once(c, p, vehicle(), {pt: M4[COL[pt]]["79"] for pt in sz.ORDER})
    c.close()
    return st


@pytest.mark.parametrize("pt", sz.ORDER)
def test_motorizacao_reproduz_o_m4(passo, pt):
    r, d = passo.results[pt], M4[COL[pt]]
    erros = []
    for row, k in ROWS.items():
        if not isinstance(d.get(row), (int, float)):
            continue
        y = r.get(k) or 0.0
        if abs(d[row] - y) > 1e-9 * max(abs(d[row]), 1e-9):
            erros.append((row, d[row], y))
    assert abs(r["EID"]["EIWheel"] - d["63"]) < 1e-12
    assert not erros, erros


def test_folga_do_icev_de_referencia_e_calculada(passo):
    """I66: potência informada ÷ exigida na rampa; 1,18 no exemplo, não uma constante."""
    k = passo.results["HEV"]["ReferenceMarginFactor"]
    assert k == pytest.approx(M4["U"]["70"] / M4["U"]["69"], rel=1e-12)
    assert k == pytest.approx(1.1818, abs=1e-4)


def test_folga_muda_com_outro_icev():
    c = sqlite3.connect(os.path.join(REPO, "data", "base_referencia.sqlite"))
    p = sz.params_from_base(c)
    v = vehicle()
    outro = sz.Vehicle(reference_power_kw=90.0, displacement_l=1.6, road=v.road)
    st = sz.size_once(c, p, outro, {pt: M4[COL[pt]]["79"] for pt in sz.ORDER})
    c.close()
    assert st.results["BEV"]["ReferenceMarginFactor"] == pytest.approx(90.0 / M4["U"]["69"])
    assert st.results["ICEV"]["ICEPowerKW"] == 90.0


def test_bateria_de_hev_e_shev_vem_do_parametro():
    c = sqlite3.connect(os.path.join(REPO, "data", "base_referencia.sqlite"))
    p = sz.params_from_base(c)
    p.values["M4W73"] = 1.5
    st = sz.size_once(c, p, vehicle(), {pt: M4[COL[pt]]["79"] for pt in sz.ORDER})
    c.close()
    assert st.results["HEV"]["Bat_BatteryKWh"] == 1.5
    assert st.results["SHEV"]["Bat_BatteryKWh"] == 1.5
