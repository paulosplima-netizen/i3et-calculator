"""B6 · custo de ciclo de vida (M6): preço do veículo, fluxo de caixa anual, valores presentes,
custo nivelado e custo de abatimento. Sem Streamlit e sem banco: recebe números e devolve
números. A integração com a rodada fica em core/lcc_run.py.

Referência: `LCA_LV_i3ET_20261207.xlsx`, aba `M6 TCO and LCC Module` (docs/21).

Blocos:
    LC1  parâmetros do custo (Control Panel linhas 138 a 204 e P30 do B6)
    LC2  preço do veículo (M6 linhas 153 a 158 e 202)
    LC3  curvas de depreciação e de manutenção (M6 H250:M289)
    LC4  preços da energia (M6 G164:G169 e L110)
    LC5  emissões valoradas por ano (M6 coluna R; momento do carbono; corretiva)
    LC6  fluxo de caixa anual e valores presentes (um bloco do M6, linhas 8 a 25)
    LC7  custo de abatimento (M6 linha 216)
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

#: Fator Brasil/EUA do ICEV de referência de cada categoria (Control Panel P179:P184).
PRICE_FACTOR_IDCP = {"A0": "X114", "A1": "X115", "A2": "X116", "A3": "X117", "A4": "X118",
                     "A5": "X119"}
#: Ano a que se refere a taxa de manutenção do Control Panel ("Maintenance Cost 14th year").
MAINT_REF_YEAR = 14
#: Abaixo deste Δ GEE (g/km) o custo de abatimento fica instável (docs/21, seção 2, item 4).
UNSTABLE_GKM = 1.0
CATEGORIES = ("Purchase", "Loan", "Fuel", "Electricity", "Insurance", "Maintenance", "Taxes",
              "Chargers", "Carbon")


# --------------------------------------------------------------------------
# BLOCO LC1 -- parâmetros
#   p: core.sizing.Params (valores efetivos congelados). Valores monetários em US$; os que o
#   painel dá em R$ são convertidos pelo câmbio (P153).
# --------------------------------------------------------------------------
@dataclass(frozen=True)
class CostParams:
    exchange: float             # R$/US$ (F153)
    discount: float             # F166
    energy_usd_mj: float        # X120 (P156 / P153)
    company_factor: float       # F162
    station_factor: float       # F164
    license_usd: float          # LCC_LICENSE / F153
    insurance: float            # F155
    tax: float                  # F154
    repair: float               # F167
    home_charger_usd: float     # F168 / F153
    home_ratio: float           # F170
    public_charger_usd: float   # F171 / F153
    public_ratio: float         # F173
    down: float                 # F174
    loan_rate: float            # F175
    loan_years: int             # F176
    terminal: str               # F177: Discard ou Sell
    discard: float              # F192
    carbon_usd_t: float         # X121
    maint_rate_ref: float       # F201 (ICEV, 14º ano)
    timing: str                 # LCC_CARBON_TIMING: ByEvent ou AtPurchase
    cm_on: bool                 # CM_EMISSIONS
    cm_factor: float            # CM_SERVICE_FACTOR
    years: int                  # F91
    lifespan_km: float          # X74 x 1000
    battery_life_km: float      # X75 x 1000
    own_price_brl: dict = field(default_factory=dict)   # IDVF -> R$/unidade (0 = paridade)
    battery_method: str = "Workbook"    # BATT_METHOD (core/maintenance MT4)
    second_life: float = 1.0            # BATT_SECOND_LIFE


def cost_params(p) -> CostParams:
    ex = p("F153")
    own = {k: p(f"LCC_PRICE_{k}", 0.0) for k in ("E100", "GASC", "GASA", "DSLB", "VMB", "ELEC")}
    return CostParams(
        exchange=ex, discount=p("F166"), energy_usd_mj=p("X120"), company_factor=p("F162"),
        station_factor=p("F164"), license_usd=p("LCC_LICENSE", 100.0) / ex,
        insurance=p("F155"), tax=p("F154"), repair=p("F167"),
        home_charger_usd=p("F168") / ex, home_ratio=p("F170"),
        public_charger_usd=p("F171") / ex, public_ratio=p("F173"), down=p("F174"),
        loan_rate=p("F175"), loan_years=int(round(p("F176"))),
        terminal=p.text("F177", "Discard"), discard=p("F192"), carbon_usd_t=p("X121"),
        maint_rate_ref=p("F201"), timing=p.text("LCC_CARBON_TIMING", "ByEvent"),
        cm_on=p.text("CM_EMISSIONS", "No") == "Yes", cm_factor=p("CM_SERVICE_FACTOR", 1.0),
        years=int(round(p("F91"))), lifespan_km=p("X74") * 1000.0,
        battery_life_km=p("X75") * 1000.0, own_price_brl=own,
        battery_method=p.text("BATT_METHOD", "Workbook"),
        second_life=p("BATT_SECOND_LIFE", 1.0))


@dataclass(frozen=True)
class Rule:
    """Regra de custo da motorização (P46), já com os valores dos parâmetros."""
    dep_first: float
    dep_rate: float
    maint_ratio: float
    battery_usd_kwh: float | None
    elec_home: float | None
    elec_company: float | None
    home_chargers: bool
    public_chargers: bool
    subsidy: float
    replace_battery: bool


def battery_price(idcp: str | None, p) -> float | None:
    """US$/kWh antes do fator Brasil/EUA. X108 e X110 são X106 × X107 e X106 × X109 (Control
    Panel Z108, Z110), recalculados aqui para seguir uma edição do X106."""
    if not idcp:
        return None
    if idcp == "X108":
        return p("X106") * p("X107")
    if idcp == "X110":
        return p("X106") * p("X109")
    return p(idcp)


def rule(row: dict, p) -> Rule:
    def yes(idcp):
        return bool(idcp) and p.text(idcp, "no").strip().lower() == "yes"
    return Rule(
        dep_first=p(row["DepFirstIDCP"]), dep_rate=p(row["DepRateIDCP"]),
        maint_ratio=p(row["MaintRatioIDCP"]) if row["MaintRatioIDCP"] else 1.0,
        battery_usd_kwh=battery_price(row["BatteryPriceIDCP"], p),
        elec_home=p(row["ElecHomeIDCP"]) if row["ElecHomeIDCP"] else None,
        elec_company=p(row["ElecCompanyIDCP"]) if row["ElecCompanyIDCP"] else None,
        home_chargers=yes(row["HomeChargerIDCP"]), public_chargers=yes(row["PublicChargerIDCP"]),
        subsidy=p(row["SubsidyIDCP"]), replace_battery=bool(row["ReplaceBattery"]))


# --------------------------------------------------------------------------
# BLOCO LC2 -- preço do veículo
#   preço = Σ massa × custo × fator + kWh × US$/kWh × fator (M6 G202:L202).
#   groups: [(IDCG, quantidade, custo unitário)]; devolve linhas e o total.
# --------------------------------------------------------------------------
def vehicle_price(groups: list[tuple[str, float, float]], factor: float) -> tuple[list, float]:
    linhas = [dict(IDCG=g, Quantity=q, UnitCostUSD=u, PriceFactor=factor, CostUSD=q * u * factor)
              for g, q, u in groups]
    return linhas, sum(x["CostUSD"] for x in linhas)


def lw_body_cost(unit_cost: float, lw: list[tuple[float, float, float, float]] | None) -> float:
    """Custo por kg de carroceria e chassi com a redução de massa (M6 K156): o custo base
    escalado pela razão entre o custo de matéria-prima por kg depois e antes da substituição.
    lw: [(kg antes, kg depois, US$ antes, US$ depois)] dos materiais do caso (C28)."""
    if not lw:
        return unit_cost
    ka, kd = sum(x[0] for x in lw), sum(x[1] for x in lw)
    ca, cd = sum(x[2] for x in lw), sum(x[3] for x in lw)
    if not (ka and kd and ca):
        return unit_cost
    return unit_cost * (cd / kd) / (ca / ka)


# --------------------------------------------------------------------------
# BLOCO LC3 -- curvas
#   Depreciação (H250:M266): 1 no ano 0; 1 − 1ª queda no ano 1; depois × (1 − taxa) por ano.
#   Manutenção (H270:M289): 0 nos anos 0 e 1; reta até razão × taxa do 14º ano; acima de 14
#   anos a reta continua com a mesma inclinação (decisão do autor de 07/12/2026).
# --------------------------------------------------------------------------
def residual(r: Rule, years: int) -> list[float]:
    out = [1.0]
    for t in range(1, years + 1):
        out.append(1.0 - r.dep_first if t == 1 else out[-1] * (1.0 - r.dep_rate))
    return out


def maintenance(r: Rule, cp: CostParams, years: int) -> list[float]:
    topo = r.maint_ratio * cp.maint_rate_ref
    return [0.0] + [topo * (t - 1) / (MAINT_REF_YEAR - 1) for t in range(1, years + 1)]


# --------------------------------------------------------------------------
# BLOCO LC4 -- preços da energia (US$ por unidade)
#   Paridade energética: X120 (US$/MJ) × MJ por unidade (M6 G164:G167); preço próprio em R$
#   (LCC_PRICE_*) quando maior que zero. Eletricidade: casa, empresa (× F162) e eletroposto
#   (× F164) na mistura da motorização (M6 L110).
# --------------------------------------------------------------------------
def fuel_price(cp: CostParams, idvf: str, mj_per_unit: float) -> float:
    own = cp.own_price_brl.get(idvf, 0.0)
    return own / cp.exchange if own and own > 0 else cp.energy_usd_mj * mj_per_unit


def electricity_price(cp: CostParams, r: Rule) -> float:
    own = cp.own_price_brl.get("ELEC", 0.0)
    casa = own / cp.exchange if own and own > 0 else cp.energy_usd_mj * 3.6
    if r.elec_home is None:
        return 0.0
    emp = r.elec_company or 0.0
    return casa * (r.elec_home + emp * cp.company_factor
                   + (1.0 - r.elec_home - emp) * cp.station_factor)


# --------------------------------------------------------------------------
# BLOCO LC5 -- emissões valoradas por ano (kg CO2e)
#   AtPurchase (como a planilha, R11): vida inteira do veículo (g/km × km de vida) no ano 0.
#   ByEvent (padrão): produção no ano 0, reposições no ano do km do evento, fim de vida no
#   último ano. Uso em cada ano. Corretiva (CM_EMISSIONS): taxa de manutenção do ano ×
#   pegada de fabricação sem a bateria de tração × fator de serviços.
# --------------------------------------------------------------------------
@dataclass(frozen=True)
class Emissions:
    vehicle_gkm: float          # C26.VehicleGkm (M6 linha 213)
    use_gkm: float              # C26.UseGkm (M6 linha 214)
    production_kg: float
    end_of_life_kg: float
    events: tuple = ()          # ((km, kg), ...) das reposições (C15)
    cm_base_kg: float = 0.0     # produção sem a bateria de tração


def year_of_km(km: float, km_year: float, years: int) -> int:
    return min(max(1, math.ceil(km / km_year - 1e-9)), years)


def ghg_by_year(e: Emissions, cp: CostParams, maint: list[float], km_year: float) -> list[float]:
    n = cp.years
    out = [0.0] * (n + 1)
    if cp.timing == "AtPurchase":
        out[0] = e.vehicle_gkm * cp.lifespan_km / 1000.0
    else:
        out[0] = e.production_kg
        for km, kg in e.events:
            out[year_of_km(km, km_year, n)] += kg
        out[n] += e.end_of_life_kg
    for t in range(1, n + 1):
        out[t] += km_year * e.use_gkm / 1000.0
        if cp.cm_on:
            out[t] += maint[t] * e.cm_base_kg * cp.cm_factor
    return out


def corrective_series(r: Rule, cp: CostParams, production_kg: float,
                      battery_kg: float) -> list[float]:
    """Emissões da manutenção corretiva por ano (kg CO2e; ano 0 = 0): taxa de manutenção do
    ano × pegada de produção sem a bateria de tração × fator de serviços. Zeros com a chave
    CM_EMISSIONS desligada (padrão, como o i3ET)."""
    if not cp.cm_on:
        return [0.0] * (cp.years + 1)
    base = max(0.0, production_kg - battery_kg)
    return [m * base * cp.cm_factor for m in maintenance(r, cp, cp.years)]


def corrective_kg(e: Emissions, cp: CostParams, maint: list[float]) -> float:
    return sum(maint) * e.cm_base_kg * cp.cm_factor if cp.cm_on else 0.0


# --------------------------------------------------------------------------
# BLOCO LC6 -- fluxo de caixa e valores presentes (um bloco do M6)
#   Ano 0: compra (preço − subsídio), entrada − preço (financiamento), seguro e licença,
#   impostos, carregadores, carbono do ano 0. Anos 1 a N: prestações (Tabela Price), energia,
#   seguro, manutenção × fator de reparo, impostos, carbono; destino final no ano N; troca de
#   bateria no meio da vida (M6 linha 18, 7º de 14 anos).
#   VP = Σ valor_t / (1 + taxa)^t; custo por km = VP ÷ VP dos km (M6 G9).
# --------------------------------------------------------------------------
def pmt(rate: float, n: int, pv: float) -> float:
    return pv / n if rate == 0 else pv * rate / (1 - (1 + rate) ** -n)


def battery_by_year(cp: CostParams, n: int, km_year: float,
                    battery_usd: float) -> list[float] | None:
    """BATT_METHOD = BatteryLife: custo da bateria de tração por ano. Uma troca em cada
    k × X75 < vida do veículo, paga no ano do seu km (o mesmo das emissões, B1 MT4); no último
    ano, com segunda vida, a fração não usada da última bateria volta como valor residual
    (− f × (1 − u) × preço). Vale para toda motorização com bateria de tração e preço, como o
    GEE. None no método da planilha (Workbook)."""
    if cp.battery_method != "BatteryLife" or not battery_usd or not cp.battery_life_km:
        return None
    from .maintenance import event_count
    out = [0.0] * (n + 1)
    k = event_count(cp.lifespan_km, cp.battery_life_km)
    for i in range(1, k + 1):
        out[year_of_km(i * cp.battery_life_km, km_year, n)] += battery_usd
    usada = (cp.lifespan_km - k * cp.battery_life_km) / cp.battery_life_km
    out[n] -= cp.second_life * (1.0 - usada) * battery_usd
    return out


def cash_flow(*, price: float, battery_kwh: float, battery_usd_kwh: float | None, r: Rule,
              cp: CostParams, fuel_units_year: float, fuel_usd_unit: float, kwh_year: float,
              elec_usd_kwh: float, emissions: Emissions) -> dict:
    n = cp.years
    km_year = cp.lifespan_km / n
    res = residual(r, n)
    maint = maintenance(r, cp, n)
    ghg = ghg_by_year(emissions, cp, maint, km_year)
    principal = price * (1 - cp.down)
    prest = pmt(cp.loan_rate, cp.loan_years, principal)
    extra = (max(0.0, cp.lifespan_km / cp.battery_life_km - 1.0)
             if r.replace_battery and cp.battery_life_km else 0.0)
    ano_bateria = max(1, round(n / 2))
    bat_ano = battery_by_year(cp, n, km_year, battery_kwh * (battery_usd_kwh or 0.0))
    rows = []
    for t in range(n + 1):
        h = price * res[t]
        if t == 0:
            compra = price * (1 - r.subsidy)
            fin = price * cp.down - price
            carreg = ((cp.home_charger_usd * cp.home_ratio if r.home_chargers else 0.0)
                      + (cp.public_charger_usd * cp.public_ratio if r.public_chargers else 0.0))
            fuel = elec = manut = 0.0
        else:
            compra = 0.0
            if t == n:
                compra = cp.discard * price if cp.terminal == "Discard" else (
                    -h if cp.terminal == "Sell" else 0.0)
            fin = prest if t <= cp.loan_years else 0.0
            if bat_ano is not None:      # BatteryLife: trocas no ano e crédito no fim
                carreg = bat_ano[t]
            else:
                carreg = (extra * battery_kwh * (battery_usd_kwh or 0.0)
                          if t == ano_bateria else 0.0)
            fuel = fuel_units_year * fuel_usd_unit
            elec = kwh_year * elec_usd_kwh
            manut = price * maint[t] * cp.repair
        seguro = cp.license_usd + h * cp.insurance
        imposto = h * cp.tax
        carbono = ghg[t] * cp.carbon_usd_t / 1000.0
        row = dict(Year=t, Km=0.0 if t == 0 else km_year, ResidualUSD=h, PurchaseUSD=compra,
                   LoanUSD=fin, FuelUSD=fuel, ElectricityUSD=elec, InsuranceUSD=seguro,
                   MaintenanceUSD=manut, TaxesUSD=imposto, ChargersUSD=carreg,
                   CarbonUSD=carbono, GHGKg=ghg[t])
        row["TotalUSD"] = (compra + fin + fuel + elec + seguro + manut + imposto + carreg
                           + carbono)
        rows.append(row)

    def pv(col):
        return sum(x[col] / (1 + cp.discount) ** x["Year"] for x in rows)

    out = dict(rows=rows, Years=n, PriceUSD=price,
               PVKm=sum(x["Km"] / (1 + cp.discount) ** x["Year"] for x in rows),
               PurchasePV=pv("PurchaseUSD"), LoanPV=pv("LoanUSD"),
               EnergyPV=pv("FuelUSD") + pv("ElectricityUSD"), InsurancePV=pv("InsuranceUSD"),
               MaintenancePV=pv("MaintenanceUSD"), TaxesPV=pv("TaxesUSD"),
               ChargersPV=pv("ChargersUSD"), CarbonPV=pv("CarbonUSD"))
    out["LCCUSD"] = sum(out[k] for k in ("PurchasePV", "LoanPV", "EnergyPV", "InsurancePV",
                                         "MaintenancePV", "TaxesPV", "ChargersPV", "CarbonPV"))
    out["LCCUSDkm"] = out["LCCUSD"] / out["PVKm"]
    out["GHGgkm"] = (emissions.vehicle_gkm + emissions.use_gkm
                     + corrective_kg(emissions, cp, maint) * 1000.0 / cp.lifespan_km)
    return out


# --------------------------------------------------------------------------
# BLOCO LC7 -- custo de abatimento (US$/t CO2e)
#   −(custo/km da alternativa − custo/km da base) × 10^6 ÷ (g/km da alternativa − g/km da base)
#   (M6 H216). Sem carbono (padrão): os custos por km sem a parcela de carbono.
# --------------------------------------------------------------------------
def abatement(alt: dict, base: dict, *, with_carbon: bool) -> float | None:
    dg = alt["GHGgkm"] - base["GHGgkm"]
    if dg == 0:
        return None
    return -(cost_km(alt, with_carbon) - cost_km(base, with_carbon)) * 1e6 / dg


def cost_km(x: dict, with_carbon: bool) -> float:
    return x["LCCUSDkm"] - (0.0 if with_carbon else x["CarbonPV"] / x["PVKm"])


def abatement_flag(alt: dict, base: dict, *, with_carbon: bool = False) -> str:
    dg = alt["GHGgkm"] - base["GHGgkm"]
    dc = cost_km(alt, with_carbon) - cost_km(base, with_carbon)
    if dg > 0:
        return "EmitsMore"
    if abs(dg) < UNSTABLE_GKM:
        return "Unstable"
    if dc < 0:
        return "DoubleGain"
    return "Ok"
