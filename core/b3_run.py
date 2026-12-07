"""B3 na rodada: entradas congeladas, equalização dos casos calculados e gravação de C17 a C22.

Chamado por core.run (blocos RN2, RN3 e RN4b). Sem Streamlit.

Blocos:
    BR1  entradas do M3 congeladas no instantâneo (estrada, cilindrada, potência, norma)
    BR2  equalização dos casos com SizingOrigin = Calculated
    BR3  gravação de C17 a C22
"""

from __future__ import annotations

import copy
import sqlite3

from core import cycles as cy
from core import energy as en
from core import equalization
from core import sizing as sz

#: IDMP (P54) dos coeficientes de estrada e da cilindrada (M4 linhas 147 a 150 e 64).
ROAD_IDMP = {"mass_factor": 55, "rolling": 49, "drag": 48, "area_m2": 50}
DISPLACEMENT_IDMP = 52


# --------------------------------------------------------------------------
# BLOCO BR1 -- entradas congeladas
#   Configuração gravada (ICEV de referência = SELEÇÃO): coeficientes de cada configuração
#   (P52, MV_AUX), como a planilha (a área frontal do ICEV difere das demais).
#   Outro ICEV de referência: os do veículo de referência (P27) para as seis motorizações.
# --------------------------------------------------------------------------
def needs_b3(d06: dict, cases: list[dict]) -> bool:
    return d06.get("Mode") == "EC" and any(
        c["case"]["SizingOrigin"] == "Calculated" for c in cases)


def snapshot_inputs(conn: sqlite3.Connection, d06: dict, cases: list[dict]) -> dict:
    selecao = conn.execute("SELECT IDMVSelecao FROM P29_VehicleCategory WHERE IDVC = ?",
                           (d06["IDVC"],)).fetchone()
    recorded = selecao is not None and d06["IDMVRef"] == selecao[0]
    ref = cases[0]

    def market(idmv):
        return dict(conn.execute("SELECT IDMP, Value FROM P27_MarketVehicleParam "
                                 "WHERE IDMV = ?", (idmv,)))

    def aux(key):
        return dict(conn.execute("SELECT IDMP, Value FROM P52_ExcelReferenceValue "
                                 "WHERE RefSet = 'MV_AUX' AND CaseKey = ?", (key,)))

    road, source = {}, "MV_AUX" if recorded else "P27"
    mref = None if recorded else market(d06["IDMVRef"])
    for c in cases:
        vals = aux(c["case"]["CaseKey"]) if recorded else mref
        road[c["case"]["IDVPT"]] = {k: float(vals[i]) for k, i in ROAD_IDMP.items()}
    disp_src = aux(ref["case"]["CaseKey"]) if recorded else mref
    ref_power = next(float(p["GC"] or 0.0) for p in ref["params"] if p["IDVP"] == 2)
    return dict(norm=d06.get("TestNorm") or "NBR", road=road, road_source=source,
                displacement_l=float(disp_src[DISPLACEMENT_IDMP]),
                reference_power_kw=ref_power, tolerance=1e-6, max_iter=100)


# --------------------------------------------------------------------------
# BLOCO BR2 -- equalização dos casos calculados
# --------------------------------------------------------------------------
def _params(snap: dict) -> sz.Params:
    vals = {}
    for k, (v, t, _src) in snap["control_params"].items():
        vals[k] = v if v is not None else t
    return sz.Params(vals)


def equalize_cases(db_path: str, base, ef_table, cp_values: dict, results: dict,
                   snap: dict, lightweighting=None) -> dict:
    """Equaliza e devolve `results` com os casos Calculated refeitos com o dimensionamento
    final. Cada resultado calculado ganha res['b3'] (do caso) e todos ganham res['b3_run']
    (a equalização inteira, para gravar C22)."""
    b3 = snap["b3"]
    p = _params(snap)
    p.values["X31"] = b3["norm"]
    veh = sz.Vehicle(reference_power_kw=b3["reference_power_kw"],
                     displacement_l=b3["displacement_l"],
                     road={pt: sz.Road(**r) for pt, r in b3["road"].items()})
    by_pt = {c["case"]["IDVPT"]: (key, c) for key, (c, _res) in results.items()}
    if set(by_pt) != set(sz.ORDER):
        raise ValueError("a equalizacao precisa dos seis casos da EC")
    conn = sqlite3.connect(db_path)
    try:
        rules = sz.load_rules(conn)
        start = {pt: float(results[key][1]["totals"]["MassIDV"])
                 + sz.additional_mass(pt, rules[pt], p) for pt, (key, _c) in by_pt.items()}
        eq = equalization.run(conn, base, ef_table, cp_values,
                              {pt: c for pt, (_k, c) in by_pt.items()}, p, veh, start,
                              tol=b3["tolerance"], max_iter=b3["max_iter"],
                              lightweighting=lightweighting)
    finally:
        conn.close()
    novos = dict(results)
    for pt, (key, c) in by_pt.items():
        r = eq["step"].results[pt]
        if c["case"]["SizingOrigin"] == "Calculated":
            c2 = copy.deepcopy(c)
            for q in c2["params"]:
                for k, idvp in equalization.SIZED_IDVP.items():
                    if q["IDVP"] == idvp:
                        q["GC"] = float(r.get(k) or 0.0)
            res = equalization.case_result(base, ef_table, cp_values, c2,
                                           lightweighting=lightweighting)
            novos[key] = (c2, res)
        novos[key][1]["b3"] = r
        novos[key][1]["b3_run"] = eq
    return novos


# --------------------------------------------------------------------------
# BLOCO BR3 -- gravação de C17 a C22
# --------------------------------------------------------------------------
_STATS = ["DistanceKm", "TotalTimeS", "IdleTimeS", "AvgSpeedKmh", "AvgDrivingSpeedKmh",
          "MaxSpeedKmh", "AvgAccelMs2", "MaxAccelMs2", "AvgDecelMs2", "MaxDecelMs2"]
_FORCES = ["KineticTotal", "KineticToRB", "KineticToForces", "ERegen", "EEngine5F", "EAero",
           "ERolling", "EInertia", "EGrade", "ETransmission", "ENetRequired"]
_EI = ["EIWheel", "EIWheelNoRB", "EIFromForces", "MaxPowerKW", "AvgPowerKW",
       "AvgPowerFromForcesKW", "RBImpact"]


def write(conn: sqlite3.Connection, run_id: str, results: dict, snap: dict) -> int:
    """Grava C17 a C22 dos casos da EC. Devolve o número de casos gravados."""
    for t in ("C17_CycleStatistics", "C18_TractiveEnergy", "C19_EnergyIntensity",
              "C20_PowerSizing", "C21_BatterySizing", "C22_EqualizationLog"):
        conn.execute(f"DELETE FROM {t} WHERE RunID = ?", (run_id,))
    ida = snap["analysis"]["IDA"]
    norm = snap["b3"]["norm"]
    eq = None
    n = 0
    cyc = cy.load_cycles(conn)
    normas = cy.load_norms(conn)
    p = _params(snap)
    for key, (c, res) in results.items():
        r = res.get("b3")
        if r is None:
            continue
        eq = res["b3_run"]
        idcase, pt = c["case"]["IDCase"], c["case"]["IDVPT"]
        for run in ("EID", "PD"):
            s = r[run]
            conn.execute(
                f"INSERT INTO C17_CycleStatistics (RunID, IDA, IDCase, IDTN, IDTC, Run, "
                f"{', '.join(_STATS)}) VALUES (?,?,?,?,'',?,{', '.join('?' * len(_STATS))})",
                (run_id, ida, idcase, norm, run, *[s[k] for k in _STATS]))
            conn.execute(
                f"INSERT INTO C18_TractiveEnergy (RunID, IDA, IDCase, IDTN, IDTC, Run, "
                f"{', '.join(_FORCES)}) VALUES (?,?,?,?,'',?,{', '.join('?' * len(_FORCES))})",
                (run_id, ida, idcase, norm, run, *[s[k] for k in _FORCES]))
            # por ciclo da norma (mesmas entradas da última passada)
            rules = sz.load_rules(conn)
            ri = sz.road_inputs(pt, run, rules[pt], p, sz.Vehicle(
                reference_power_kw=snap["b3"]["reference_power_kw"],
                displacement_l=snap["b3"]["displacement_l"],
                road={k: sz.Road(**v) for k, v in snap["b3"]["road"].items()}),
                r["OperatingMassKg"], r["PathEfficiency"])
            for parte in normas[norm]:
                if len(normas[norm]) == 1:
                    break
                cs = en.cycle_summary(cyc[parte.idtc], ri)
                conn.execute(
                    f"INSERT INTO C17_CycleStatistics (RunID, IDA, IDCase, IDTN, IDTC, Run, "
                    f"{', '.join(_STATS)}) VALUES (?,?,?,?,?,?,"
                    f"{', '.join('?' * len(_STATS))})",
                    (run_id, ida, idcase, norm, parte.idtc, run, *[cs[k] for k in _STATS]))
                conn.execute(
                    f"INSERT INTO C18_TractiveEnergy (RunID, IDA, IDCase, IDTN, IDTC, Run, "
                    f"{', '.join(_FORCES)}) VALUES (?,?,?,?,?,?,"
                    f"{', '.join('?' * len(_FORCES))})",
                    (run_id, ida, idcase, norm, parte.idtc, run, *[cs[k] for k in _FORCES]))
            extra = (r["PathEfficiency"], r["EnergyTankMJkm"], r["EnergyPlugMJkm"],
                     r["EnergyWeightedMJkm"]) if run == "EID" else (None, None, None, None)
            conn.execute(
                f"INSERT INTO C19_EnergyIntensity (RunID, IDA, IDCase, IDTN, Run, "
                f"OperatingMassKg, {', '.join(_EI)}, PathEfficiency, EnergyTankMJkm, "
                f"EnergyPlugMJkm, EnergyWeightedMJkm) VALUES (?,?,?,?,?,?,"
                f"{', '.join('?' * len(_EI))},?,?,?,?)",
                (run_id, ida, idcase, norm, run, r["OperatingMassKg"],
                 *[s[k] for k in _EI], *extra))
        origem = c["case"]["SizingOrigin"]
        linhas = [x for x in eq["log"] if x["IDVPT"] == pt]
        for x in linhas:
            final = x["Iteration"] == eq["iterations"]
            conn.execute(
                "INSERT INTO C20_PowerSizing (RunID, IDA, IDCase, Iteration, IDTN, "
                "RequiredPowerKW, ReferenceMarginFactor, ICEPowerKW, EEPowerKW, GeneratorKW, "
                "CombinedPowerKW, SizingOrigin) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                (run_id, ida, idcase, x["Iteration"], norm,
                 r["RequiredPowerKW"] if final else None,
                 r["ReferenceMarginFactor"] if final else None,
                 x["ICEPowerKW"], x["EEPowerKW"], x["GeneratorKW"],
                 float(res["gc"].get(15, 0.0)) if final else None,
                 origem if origem != "Pending" else "Calculated"))
            conn.execute(
                "INSERT INTO C21_BatterySizing (RunID, IDA, IDCase, Iteration, BatteryRule, "
                "TargetRangeKm, EnergyPlugMJkm, UsableFactor, BatteryKWh, ResultRangeKm, IDB) "
                "VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                (run_id, ida, idcase, x["Iteration"], r["Bat_BatteryRule"],
                 r["Bat_TargetRangeKm"], r["Bat_EnergyPlugMJkm"], r["Bat_UsableFactor"],
                 x["BatteryKWh"], r["Bat_ResultRangeKm"] if final else None,
                 next((q["GCText"] for q in c["params"] if q["IDVP"] == 32), None)))
            conn.execute(
                "INSERT INTO C22_EqualizationLog (RunID, IDA, IDCase, Iteration, "
                "OperatingMassKg, ICEPowerKW, EEPowerKW, GeneratorKW, BatteryKWh, "
                "MaxRelChange, Status, Tolerance) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                (run_id, ida, idcase, x["Iteration"], x["OperatingMassKg"], x["ICEPowerKW"],
                 x["EEPowerKW"], x["GeneratorKW"], x["BatteryKWh"], x["MaxRelChange"],
                 x["Status"], eq["tolerance"]))
        n += 1
    conn.commit()
    return n
