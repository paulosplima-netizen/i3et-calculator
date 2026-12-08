"""B6 na rodada: custo de ciclo de vida de cada caso e combustível (C29 a C31). Chamado por
core.run depois da fase de uso (C24 a C26, B4) e do efeito da redução de massa (C28, B5).
Sem Streamlit.

Blocos:
    LR1  entradas da rodada: parâmetros congelados, regras (P45, P46), massas e bateria
    LR2  custo de cada caso e combustível (core.lcc)
    LR3  comparador padrão e custo de abatimento
    LR4  gravação de C29 a C31
"""

from __future__ import annotations

import sqlite3

from core import b3_run
from core import fuels as fu
from core import lcc

#: Grupo de massa da bateria de tração (fica fora da base da manutenção corretiva).
TRACTION_BATTERY_IDGG = "Iprinc"
#: Parâmetro do veículo (gc) com a energia da bateria de tração, kWh.
BATTERY_KWH_IDVP = 5


# --------------------------------------------------------------------------
# BLOCO LR1 -- entradas
# --------------------------------------------------------------------------
def available(conn: sqlite3.Connection) -> bool:
    return conn.execute("SELECT COUNT(*) FROM sqlite_master WHERE name IN "
                        "('P45_CostGroup','P46_CostRule','C31_LifeCycleCost')").fetchone()[0] == 3


def _table(conn, sql) -> list[dict]:
    cur = conn.execute(sql)
    cols = [d[0] for d in cur.description]
    return [dict(zip(cols, r)) for r in cur]


def price_factor(p, idvc: str | None) -> float:
    idcp = lcc.PRICE_FACTOR_IDCP.get(idvc or "")
    return p(idcp) if idcp else 1.0


def case_price(res: dict, groups: list[dict], rule_row: dict, p, factor: float,
               lw_on: bool) -> tuple[list, float, float, float | None]:
    """Linhas de C29, preço, kWh e US$/kWh da bateria (antes do fator)."""
    massa = res["C10"].set_index("IDGG")["FinalMassKg"] if "C10" in res else {}
    kwh = float(res["gc"].get(BATTERY_KWH_IDVP) or 0.0)
    lw = None
    eff = res.get("lightweighting")
    if lw_on and eff is not None and len(eff):
        lw = [(r.OriginalKg, r.ReducedKg, r.OriginalCostUSD or 0.0, r.ReducedCostUSD or 0.0)
              for r in eff.itertuples()]
    itens = []
    preco_bat = lcc.battery_price(rule_row["BatteryPriceIDCP"], p)
    for g in groups:
        if g["Basis"] == "kg":
            q = sum(float(massa.get(x, 0.0)) for x in g["MassGroups"].split(","))
            u = p(g["CostIDCP"])
            if g["UsesLW"]:
                u = lcc.lw_body_cost(u, lw)
            itens.append((g["IDCG"], q, u))
        elif preco_bat is not None:
            itens.append((g["IDCG"], kwh, preco_bat))
    linhas, total = lcc.vehicle_price(itens, factor)
    return linhas, total, kwh, preco_bat


# --------------------------------------------------------------------------
# BLOCO LR2 -- custo de cada caso e combustível
# --------------------------------------------------------------------------
def compute(conn: sqlite3.Connection, run_id: str, snap: dict, results: dict) -> list[dict]:
    p = b3_run._params(snap)
    cp = lcc.cost_params(p)
    groups = _table(conn, "SELECT * FROM P45_CostGroup ORDER BY SeqCG")
    rules = {r["IDVPT"]: r for r in _table(conn, "SELECT * FROM P46_CostRule")}
    props = fu.properties(fu.load_rules(conn), p)
    an = snap["analysis"]
    factor = price_factor(p, an.get("IDVC"))
    lw_on = bool(an.get("LightweightingOn"))
    out = []
    # crédito da segunda vida da bateria (C26, 0.17): projeto sem a coluna conta 0
    credito = ("COALESCE(g.SecondLifeCreditKg, 0)" if "SecondLifeCreditKg" in {
        r[1] for r in conn.execute("PRAGMA table_info(C26_CradleToGrave)")} else "0")
    for _key, (c, res) in results.items():
        pt, idcase = c["case"]["IDVPT"], c["case"]["IDCase"]
        if pt not in rules:
            continue
        rr = rules[pt]
        r = lcc.rule(rr, p)
        linhas, preco, kwh, preco_bat = case_price(res, groups, rr, p, factor, lw_on)
        ghg10 = res["C10"].set_index("IDGG")["GHGIDGG"] if "C10" in res else {}
        bat_kg = float(ghg10.get(TRACTION_BATTERY_IDGG, 0.0))
        events = tuple(conn.execute("SELECT EventKm, GHGkg FROM C15_Replacement WHERE RunID = ? "
                                    "AND IDCase = ?", (run_id, idcase)).fetchall())
        usos = _table(conn, f"SELECT e.IDVF, e.IsAnalysisFuel, e.FuelUnitsYear, e.KWhYear, "
                            f"g.VehicleGkm, g.UseGkm, g.ProductionKg, g.EndOfLifeKg, "
                            f"g.LifespanKm, COALESCE(g.CorrectiveKg, 0) AS CorrectiveKg, "
                            f"{credito} AS SecondLifeCreditKg "
                            f"FROM C24_UsePhaseEnergy e JOIN C26_CradleToGrave g USING "
                            f"(RunID, IDCase, IDVF) WHERE e.RunID = '{run_id}' "
                            f"AND e.IDCase = {int(idcase)}")
        for u in usos:
            # a corretiva (C26.CorrectiveKg) e somada pelo proprio lcc, ano a ano
            veic = u["VehicleGkm"] - u["CorrectiveKg"] * 1000.0 / u["LifespanKm"]
            em = lcc.Emissions(vehicle_gkm=veic, use_gkm=u["UseGkm"],
                               production_kg=u["ProductionKg"],
                               end_of_life_kg=u["EndOfLifeKg"] + u["SecondLifeCreditKg"],
                               events=events,
                               cm_base_kg=max(0.0, u["ProductionKg"] - bat_kg))
            fluxo = lcc.cash_flow(
                price=preco, battery_kwh=kwh, battery_usd_kwh=(preco_bat or 0.0) * factor,
                r=r, cp=cp, fuel_units_year=u["FuelUnitsYear"] or 0.0,
                fuel_usd_unit=lcc.fuel_price(cp, u["IDVF"], props[u["IDVF"]].mj_per_unit),
                kwh_year=u["KWhYear"] or 0.0, elec_usd_kwh=lcc.electricity_price(cp, r),
                emissions=em)
            out.append(dict(case=c["case"], pt=pt, IDVF=u["IDVF"],
                            IsAnalysisFuel=u["IsAnalysisFuel"], price=linhas, lcc=fluxo))
    _abatement(out)
    return out


# --------------------------------------------------------------------------
# BLOCO LR3 -- comparador padrão: o ICEV da análise, com o mesmo combustível
# --------------------------------------------------------------------------
def _abatement(rows: list[dict]) -> None:
    base = {x["IDVF"]: x for x in rows if x["pt"] == "ICEV"}
    for x in rows:
        b = base.get(x["IDVF"])
        x["base"] = b["case"]["IDCase"] if b else None
        if b is None:
            x["abat"] = x["abat_c"] = x["flag"] = None
        elif b is x:
            x["abat"] = x["abat_c"] = None
            x["flag"] = "Base"
        else:
            x["abat"] = lcc.abatement(x["lcc"], b["lcc"], with_carbon=False)
            x["abat_c"] = lcc.abatement(x["lcc"], b["lcc"], with_carbon=True)
            x["flag"] = lcc.abatement_flag(x["lcc"], b["lcc"])


# --------------------------------------------------------------------------
# BLOCO LR4 -- gravação
# --------------------------------------------------------------------------
C30_COLS = ["Km", "ResidualUSD", "PurchaseUSD", "LoanUSD", "FuelUSD", "ElectricityUSD",
            "InsuranceUSD", "MaintenanceUSD", "TaxesUSD", "ChargersUSD", "CarbonUSD", "TotalUSD",
            "GHGKg"]
C31_COLS = ["Years", "PriceUSD", "PVKm", "PurchasePV", "LoanPV", "EnergyPV", "InsurancePV",
            "MaintenancePV", "TaxesPV", "ChargersPV", "CarbonPV", "LCCUSD", "LCCUSDkm",
            "GHGgkm"]


def write(conn: sqlite3.Connection, run_id: str, results: dict, snap: dict) -> int:
    if not available(conn):
        return 0
    for t in ("C29_VehiclePrice", "C30_CostCashFlow", "C31_LifeCycleCost"):
        conn.execute(f"DELETE FROM {t} WHERE RunID = ?", (run_id,))
    rows = compute(conn, run_id, snap, results)
    ida = snap["analysis"]["IDA"]
    feitos = set()
    for x in rows:
        idcase = x["case"]["IDCase"]
        if idcase not in feitos:
            feitos.add(idcase)
            conn.executemany(
                "INSERT INTO C29_VehiclePrice (RunID, IDA, IDCase, IDCG, Quantity, UnitCostUSD, "
                "PriceFactor, CostUSD) VALUES (?,?,?,?,?,?,?,?)",
                [(run_id, ida, idcase, g["IDCG"], g["Quantity"], g["UnitCostUSD"],
                  g["PriceFactor"], g["CostUSD"]) for g in x["price"]])
        chave = (run_id, ida, idcase, x["IDVF"])
        conn.executemany(
            f"INSERT INTO C30_CostCashFlow (RunID, IDA, IDCase, IDVF, Year, "
            f"{', '.join(C30_COLS)}) VALUES (?,?,?,?,?,{', '.join('?' * len(C30_COLS))})",
            [(*chave, y["Year"], *[y[k] for k in C30_COLS]) for y in x["lcc"]["rows"]])
        conn.execute(
            f"INSERT INTO C31_LifeCycleCost (RunID, IDA, IDCase, IDVF, IsAnalysisFuel, "
            f"{', '.join(C31_COLS)}, BaseIDCase, AbatementUSDt, AbatementCarbonUSDt, "
            f"AbatementFlag) VALUES (?,?,?,?,?,{', '.join('?' * len(C31_COLS))},?,?,?,?)",
            (*chave, x["IsAnalysisFuel"], *[x["lcc"][k] for k in C31_COLS], x["base"],
             x["abat"], x["abat_c"], x["flag"]))
    conn.commit()
    return len(rows)
