"""Varredura do teor de aço substituído (T32), como o relatório R11 da planilha. Sem Streamlit.

Cada ponto refaz a rodada (equalização incluída) com a redução de massa ligada e o teor total
de aço substituído indicado, mantendo a proporção entre os substitutos escolhidos. Nada é
gravado.

Blocos:
    LS1  instantâneo de um ponto
    LS2  varredura
"""

from __future__ import annotations

import copy
import sqlite3

from core import fuels as fu
from core import lightweighting as lw
from core import run, use_run
from core import use_phase as up

SHARE_IDCP = {"HSLA": "X132", "4a": "X133", "4b": "X134", "12": "X135", "14": "X136",
              "8": "X137"}


# --------------------------------------------------------------------------
# BLOCO LS1 -- instantâneo de um ponto
# --------------------------------------------------------------------------
def point_snapshot(snap: dict, shares: dict[str, float]) -> dict:
    """Cópia do instantâneo com a redução ligada e os teores `shares` ({IDM: teor})."""
    s = copy.deepcopy(snap)
    cp = s["control_params"]
    cp["X130"] = [None, "Yes", "Sweep"]
    for idm, idcp in SHARE_IDCP.items():
        if idcp in cp:
            cp[idcp] = [float(shares.get(idm, 0.0)), None, "Sweep"]
    if "X131" in cp:
        cp["X131"] = [float(sum(shares.values())), None, "Sweep"]
    return s


# --------------------------------------------------------------------------
# BLOCO LS2 -- varredura
# --------------------------------------------------------------------------
def sweep(db_path: str, snap: dict, totals: list[float], progress=None) -> list[dict]:
    """Uma linha por ponto e caso: massa em operação, bateria, energia, berço ao portão e
    uso (g CO₂e/km, combustível da análise)."""
    conn = sqlite3.connect(db_path)
    try:
        p0 = use_run.params(snap)
        s0 = lw.settings(lw.load_rules(conn), p0, force=True)
        linhas = []
        for i, total in enumerate(totals):
            shares = lw.scale_shares(s0, total)
            s2 = point_snapshot(snap, shares)
            _b, _e, _c, res = run._compute_cases(db_path, s2)
            p = use_run.params(s2)
            ufr = use_run.utility_factor(conn, p)
            p.values["X30"] = ufr["UF"]
            rules = use_run.sz.load_rules(conn)
            frules = fu.load_rules(conn)
            props = fu.properties(frules, p)
            fuel = fu.scenario_of(frules, p.text("X19", "Ethanol E100"))
            energia = use_run.case_energy(conn, s2, p, rules, res) if s2.get("b4") else {}
            for key, (c, r) in res.items():
                pt = c["case"]["IDVPT"]
                m3 = energia.get(key, (None, None))[1]
                uso = None
                if m3 is not None:
                    rule = rules[pt]
                    tank = p(rule["TankVolumeIDCP"]) if rule.get("TankVolumeIDCP") else 0.0
                    uso = up.case_scenario(pt, rule, p, m3, props[fuel], props["ELEC"],
                                           uf=ufr["UF"], annual_km=ufr["AnnualKm"],
                                           tank_units=tank, target_km=p("X23"))["UseGkm"]
                b3 = r.get("b3") or {}
                eff = lw.summary(r.get("lightweighting"))
                linhas.append(dict(
                    SteelReplaced=total, CaseKey=c["case"]["CaseKey"], Powertrain=pt,
                    DeltaMassKg=eff["DeltaKg"],
                    OperatingMassKg=(m3 or {}).get("OperatingMassKg"),
                    BatteryKWh=b3.get("Bat_BatteryKWh"),
                    EnergyMJkm=(m3 or {}).get("EnergyWeightedMJkm"),
                    CradleToGateKg=float(r["totals"]["GHGCradleToGate"]),
                    UseGkm=uso, DeltaCostUSD=eff["DeltaCostUSD"]))
            if progress:
                progress((i + 1) / len(totals))
        return linhas
    finally:
        conn.close()
