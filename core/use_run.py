"""B4 na rodada: entradas congeladas, fator de utilização, fase de uso e berço ao túmulo
(C23 a C27). Chamado por core.run (blocos RN2, RN3 e RN4). Sem Streamlit.

Blocos:
    UR1  entradas do M4 congeladas no instantâneo (estrada e cilindrada de cada caso)
    UR2  fator de utilização da rodada (I73) e o mesmo valor no M3
    UR3  energia de cada caso (do M3 equalizado ou calculada sem dimensionar, decisão D6)
    UR4  fase de uso, berço ao túmulo e curva acumulada de cada caso e cenário
    UR5  gravação de C23 a C27
"""

from __future__ import annotations

import copy
import sqlite3

from core import b3_run
from core import cycles as cy
from core import fuels as fu
from core import lcc
from core import sizing as sz
from core import use_phase as up
from core import utility_factor as uf

ROAD_IDMP = b3_run.ROAD_IDMP
DISPLACEMENT_IDMP = b3_run.DISPLACEMENT_IDMP


# --------------------------------------------------------------------------
# BLOCO UR1 -- entradas congeladas
#   EC: as mesmas do M3 (b3_run.snapshot_inputs): estrada de cada motorização, cilindrada e
#   potência do ICEV de referência; a cilindrada dos híbridos sai da potência a combustão.
#   FC: estrada e cilindrada do veículo de mercado de cada caso (P27).
# --------------------------------------------------------------------------
def available(conn: sqlite3.Connection) -> bool:
    return conn.execute("SELECT name FROM sqlite_master WHERE name = 'P41_VehicleFuel'"
                        ).fetchone() is not None


def snapshot_inputs(conn: sqlite3.Connection, d06: dict, cases: list[dict]) -> dict:
    if d06.get("Mode") == "EC":
        return {"mode": "EC", "ec": b3_run.snapshot_inputs(conn, d06, cases)}
    fc = {}
    for c in cases:
        idmv = c["case"].get("IDMV")
        if idmv is None:
            continue
        vals = dict(conn.execute("SELECT IDMP, Value FROM P27_MarketVehicleParam WHERE IDMV = ?",
                                 (idmv,)))
        if not all(i in vals for i in list(ROAD_IDMP.values()) + [DISPLACEMENT_IDMP]):
            continue
        fc[c["case"]["CaseKey"]] = dict(
            road={k: float(vals[i]) for k, i in ROAD_IDMP.items()},
            displacement_l=float(vals[DISPLACEMENT_IDMP] or 0.0))
    return {"mode": "FC", "fc": fc, "norm": d06.get("TestNorm") or "NBR"}


# --------------------------------------------------------------------------
# BLOCO UR2 -- fator de utilização
# --------------------------------------------------------------------------
def params(snap: dict) -> sz.Params:
    return b3_run._params(snap)


def utility_factor(conn: sqlite3.Connection, p: sz.Params) -> dict:
    ad = uf.annual_km(p)
    if p.text("UF_METHOD", "Entered") != "Calculated":
        # sem o parametro (base anterior a 0.14), o X30 gravado
        return dict(Method="Entered", AnnualKm=ad, UF=p("UF_ENTERED", p("X30")))
    curvas = uf.load_curves(conn)
    perfil = p.text("X27", "SAE_J2841_EPA_USA")
    s = uf.summary(curvas[perfil], p("X24"), ad, p("X29"), int(p("DDP_MAXKM", 700)))
    return dict(Method="Calculated", IDProfile=perfil, ElectricRangeKm=p("X24"), AnnualKm=ad,
                BRF=p("X29"), **{k: s[k] for k in ("DaysBelow", "AvgBelowKm", "AvgAboveKm",
                                                     "ElectricKmYear", "FuelKmYear",
                                                     "UFFullCharge", "UF")})


def with_uf(snap: dict, value: float) -> dict:
    """Cópia do instantâneo com o UF da rodada no lugar de X30 (o M3 lê X30)."""
    s = copy.deepcopy(snap)
    cp = s["control_params"]
    v = cp.get("X30", [None, None, "Default"])
    cp["X30"] = [value, v[1], v[2]]
    return s


# --------------------------------------------------------------------------
# BLOCO UR3 -- energia de cada caso
# --------------------------------------------------------------------------
def _gc(c: dict, idvp: int) -> float:
    return next((float(q["GC"] or 0.0) for q in c["params"] if q["IDVP"] == idvp), 0.0)


def case_energy(conn, snap: dict, p: sz.Params, rules: dict, results: dict) -> dict:
    """{CaseKey: (caso, resultado M3)} dos casos calculados."""
    b4 = snap["b4"]
    cycles = cy.load_cycles(conn)
    norms = cy.load_norms(conn, {k: v for k, v in p.values.items()
                                 if isinstance(v, (int, float))})
    out = {}
    for key, (c, res) in results.items():
        pt = c["case"]["IDVPT"]
        if pt not in rules:
            continue
        if res.get("b3"):
            out[key] = (c, res["b3"])
            continue
        mass = float(res["totals"]["MassIDV"]) + sz.additional_mass(pt, rules[pt], p)
        if b4["mode"] == "EC":
            ec = b4["ec"]
            veh = sz.Vehicle(reference_power_kw=ec["reference_power_kw"],
                             displacement_l=ec["displacement_l"],
                             road={k: sz.Road(**v) for k, v in ec["road"].items()})
            disp = sz.displacement(pt, _gc(c, 2), veh)
            road, norm = veh.road[pt], ec["norm"]
        else:
            fc = b4["fc"].get(key)
            if fc is None:
                continue
            road, disp, norm = sz.Road(**fc["road"]), fc["displacement_l"], b4["norm"]
            if pt == "BEV":
                disp = 0.0
        m3 = sz.energy_for_vehicle(pt, rules[pt], p, road, mass, disp, cycles=cycles,
                                   norms=norms, norm=norm)
        out[key] = (c, m3)
    return out


# --------------------------------------------------------------------------
# BLOCO UR4 -- fase de uso e berço ao túmulo
# --------------------------------------------------------------------------
#: Linha do crédito da segunda vida da bateria em C35 (etapa END_OF_LIFE), gravada pelo B1
SECOND_LIFE_SUBSTAGE = "BATTERY_SECOND_LIFE"
#: Linha da manutenção corretiva em C35 (etapa LIFETIME_REPLACEMENTS), gravada pelo B6.
CORRECTIVE_SUBSTAGE = "CORRECTIVE"


def corrective(conn, p, pt: str, production: float, res: dict) -> list[float]:
    """Emissões da manutenção corretiva por ano (B6, CM_EMISSIONS; zeros se desligada ou se a
    base não tem as regras de custo)."""
    if p.text("CM_EMISSIONS", "No") != "Yes" or conn.execute(
            "SELECT name FROM sqlite_master WHERE name = 'P46_CostRule'").fetchone() is None:
        return []
    cur = conn.execute("SELECT * FROM P46_CostRule WHERE IDVPT = ?", (pt,))
    row = cur.fetchone()
    if row is None:
        return []
    regra = lcc.rule(dict(zip([d[0] for d in cur.description], row)), p)
    ghg = res["C10"].set_index("IDGG")["GHGIDGG"] if "C10" in res else {}
    return lcc.corrective_series(regra, lcc.cost_params(p), production,
                                 float(ghg.get("Iprinc", 0.0)))


def _stages(conn, run_id: str, idcase: int) -> tuple[dict, list]:
    st = dict(conn.execute("SELECT Stage, SUM(GHGkg) FROM C35_VehicleLifeStage WHERE RunID = ? "
                           "AND IDCase = ? AND SubStage <> ? GROUP BY Stage",
                           (run_id, idcase, CORRECTIVE_SUBSTAGE)))
    ev = conn.execute("SELECT EventKm, GHGkg FROM C15_Replacement WHERE RunID = ? AND IDCase = ?",
                      (run_id, idcase)).fetchall()
    return st, ev


def compute(conn, run_id: str, snap: dict, results: dict) -> dict:
    p = params(snap)
    ufr = utility_factor(conn, p)
    p.values["X30"] = ufr["UF"]
    rules = sz.load_rules(conn)
    frules = fu.load_rules(conn)
    props = fu.properties(frules, p)
    analysis_fuel = fu.scenario_of(frules, p.text("X19", "Ethanol E100"))
    years = p("F91")
    ad = ufr["AnnualKm"]
    energia = case_energy(conn, snap, p, rules, results)
    linhas = []
    credito = dict(conn.execute(
        "SELECT IDCase, SUM(GHGkg) FROM C35_VehicleLifeStage WHERE RunID = ? AND SubStage = ? "
        "GROUP BY IDCase", (run_id, SECOND_LIFE_SUBSTAGE)))
    for key, (c, m3) in energia.items():
        pt = c["case"]["IDVPT"]
        rule = rules[pt]
        tank = p(rule["TankVolumeIDCP"]) if rule.get("TankVolumeIDCP") else 0.0
        st, ev = _stages(conn, run_id, c["case"]["IDCase"])
        cm = corrective(conn, p, pt, st.get("INITIAL_PRODUCTION", 0.0), results[key][1])
        for s in fu.scenarios(frules):
            u = up.case_scenario(pt, rule, p, m3, props[s], props["ELEC"], uf=ufr["UF"],
                                 annual_km=ad, tank_units=tank, target_km=p("X23"))
            lc = up.cradle_to_grave(st.get("INITIAL_PRODUCTION", 0.0),
                                    st.get("LIFETIME_REPLACEMENTS", 0.0),
                                    st.get("END_OF_LIFE", 0.0), u["UseKgYear"],
                                    annual_km=ad, years=years, corrective=sum(cm))
            curve = up.cumulative(lc["ProductionKg"], ev, lc["EndOfLifeKg"], u["UseKgYear"],
                                  annual_km=ad, years=years, corrective=cm)
            # crédito da segunda vida da bateria (BATT_METHOD = BatteryLife): entra no último
            # ano com o fim de vida; em C26 fica numa coluna própria (forma 2, docs/23 seção 9)
            lc["SecondLifeCreditKg"] = credito.get(c["case"]["IDCase"], 0.0)
            lc["EndOfLifeKg"] -= lc["SecondLifeCreditKg"]
            linhas.append(dict(key=key, case=c["case"], pt=pt, IDVF=s, cm=sum(cm),
                               idv=c["case"]["IDV"],
                               IsAnalysisFuel=int(s == analysis_fuel), use=u, lc=lc,
                               curve=curve))
    return dict(uf=ufr, rows=linhas, analysis_fuel=analysis_fuel)


# --------------------------------------------------------------------------
# BLOCO UR5 -- gravação
# --------------------------------------------------------------------------
C24_COLS = ["EngineEfficiency", "EnergyTankMJkm", "EnergyPlugMJkm", "UF", "ElectricKmYear",
            "FuelKmYear", "KmPerUnit", "KmPerKWh", "FuelUnitsYear", "KWhYear", "FuelAutonomyKm",
            "TankForTargetL"]
C25_COLS = ["FuelGPerUnit", "ElecGPerMJ", "FuelKgYear", "ElecKgYear", "UseKgYear", "FuelGkm",
            "ElecGkm", "UseGkm"]
C26_COLS = ["LifespanKm", "LifespanYears", "ProductionKg", "ReplacementsKg", "EndOfLifeKg",
            "VehicleKg", "UseKg", "TotalKg", "VehicleGkm", "UseGkm", "TotalGkm", "CorrectiveKg",
            "SecondLifeCreditKg"]
C23_COLS = ["Method", "IDProfile", "ElectricRangeKm", "AnnualKm", "DaysBelow", "AvgBelowKm",
            "AvgAboveKm", "BRF", "ElectricKmYear", "FuelKmYear", "UFFullCharge", "UF"]


def write(conn: sqlite3.Connection, run_id: str, results: dict, snap: dict) -> int:
    for t in ("C23_UtilityFactor", "C24_UsePhaseEnergy", "C25_UsePhaseGHG", "C26_CradleToGrave",
              "C27_CumulativeGHG"):
        conn.execute(f"DELETE FROM {t} WHERE RunID = ?", (run_id,))
    conn.execute("DELETE FROM C35_VehicleLifeStage WHERE RunID = ? AND SubStage = ?",
                 (run_id, CORRECTIVE_SUBSTAGE))
    r = compute(conn, run_id, snap, results)
    ida = snap["analysis"]["IDA"]
    feitos = set()
    for x in r["rows"]:                 # B6: corretiva como sub-etapa da vida (T18)
        if x["cm"] > 0 and x["case"]["IDCase"] not in feitos:
            feitos.add(x["case"]["IDCase"])
            conn.execute(
                "INSERT INTO C35_VehicleLifeStage (RunID, IDA, IDCase, IDV, Stage, SubStage, "
                "GHGkg, SourceCell, Method, Note) "
                "VALUES (?,?,?,?,'LIFETIME_REPLACEMENTS',?,?,?,?,?)",
                (run_id, ida, x["case"]["IDCase"], x["idv"], CORRECTIVE_SUBSTAGE, x["cm"],
                 "M6 H270:M289", "CM_EMISSIONS",
                 "Corrective maintenance: M6 maintenance rate x production without the traction "
                 "battery x CM_SERVICE_FACTOR (app extension, B6-DIV-02)"))
    conn.execute(f"INSERT INTO C23_UtilityFactor (RunID, IDA, {', '.join(C23_COLS)}) VALUES "
                 f"(?,?,{', '.join('?' * len(C23_COLS))})",
                 (run_id, ida, *[r["uf"].get(k) for k in C23_COLS]))
    # projeto anterior à 0.16 (sem migrar): C26 sem CorrectiveKg
    c26 = [k for k in C26_COLS if k in {
        d[1] for d in conn.execute("PRAGMA table_info(C26_CradleToGrave)")}]
    for x in r["rows"]:
        chave = (run_id, ida, x["case"]["IDCase"], x["IDVF"])
        conn.execute(f"INSERT INTO C24_UsePhaseEnergy (RunID, IDA, IDCase, IDVF, IsAnalysisFuel, "
                     f"{', '.join(C24_COLS)}) VALUES (?,?,?,?,?,{', '.join('?' * len(C24_COLS))})",
                     (*chave, x["IsAnalysisFuel"], *[x["use"][k] for k in C24_COLS]))
        conn.execute(f"INSERT INTO C25_UsePhaseGHG (RunID, IDA, IDCase, IDVF, "
                     f"{', '.join(C25_COLS)}) VALUES (?,?,?,?,{', '.join('?' * len(C25_COLS))})",
                     (*chave, *[x["use"][k] for k in C25_COLS]))
        conn.execute(f"INSERT INTO C26_CradleToGrave (RunID, IDA, IDCase, IDVF, "
                     f"{', '.join(c26)}) VALUES (?,?,?,?,{', '.join('?' * len(c26))})",
                     (*chave, *[x["lc"][k] for k in c26]))
        conn.executemany("INSERT INTO C27_CumulativeGHG (RunID, IDA, IDCase, IDVF, Year, Km, "
                         "CumulativeKg) VALUES (?,?,?,?,?,?,?)",
                         [(*chave, y["Year"], y["Km"], y["CumulativeKg"]) for y in x["curve"]])
    conn.commit()
    return len(r["rows"])
