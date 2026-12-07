"""Fase de uso e berço ao túmulo (M4, B4). Sem Streamlit, sem estado.

Reproduz o 'M4 GHG CTG Module', linhas 79 a 144 (consumo e emissões por combustível, Tables
7, 9 e 11) e o Control Panel BP29:BU43, a partir do resultado do M3 de cada caso (core.sizing),
dos energéticos (core.fuels) e do fator de utilização (core.utility_factor). docs/17, §6.

Blocos:
    UP1  fração da distância em modo elétrico por motorização
    UP2  energia exigida em cada cenário de combustível (família do motor, I75)
    UP3  consumo e emissões de um caso num cenário (C24, C25)
    UP4  berço ao túmulo (C26) e emissões acumuladas (C27)
"""

from __future__ import annotations

import math

from core import sizing as sz

KWH_MJ = 3.6

# --------------------------------------------------------------------------
# BLOCO UP1 -- fração elétrica
#   ICEV, HEV, SHEV: 0 (M4 U49:W49); PHEV e SPHEV: UF; BEV: 1.
# --------------------------------------------------------------------------


def electric_share(rule: dict, uf: float) -> float:
    kind = rule["PathKind"]
    if kind in ("PlugInParallel", "PlugInSeries"):
        return uf
    return 1.0 if kind == "Electric" else 0.0


# --------------------------------------------------------------------------
# BLOCO UP2 -- energia exigida no cenário
#   Só o caminho a combustão depende da família do motor (ICEV, HEV, PHEV). O série (SHEV,
#   SPHEV) usa o motor estacionário (X51), que não muda com o combustível.
# --------------------------------------------------------------------------
def scenario_energy(pt: str, rule: dict, p: sz.Params, m3: dict, family: str | None) -> dict:
    if not rule["EngineEffRule"] or family is None:
        return dict(EngineEfficiency=m3.get("EngineEfficiency"),
                    EnergyTankMJkm=m3.get("EnergyTankMJkm"),
                    EnergyPlugMJkm=m3.get("EnergyPlugMJkm"))
    eta = sz.path_efficiency(pt, rule, p, m3["Displacement"], family)
    aux = sz.auxiliaries(p, p(rule["UFIDCP"]) if rule["UFIDCP"] else p("X30", 0.0))
    e = sz.required_energy(pt, rule, p, m3["EID"]["EIWheel"], eta, m3["IdleEnergy"], aux)
    return dict(EngineEfficiency=eta["EngineEfficiency"], EnergyTankMJkm=e["EnergyTankMJkm"],
                EnergyPlugMJkm=e["EnergyPlugMJkm"])


# --------------------------------------------------------------------------
# BLOCO UP3 -- consumo e emissões (M4 linhas 88 a 104 e equivalentes por combustível)
#   ED = distância anual x fração elétrica; FD = distância anual x (1 - fração elétrica)
#   km/u = MJ/u ÷ E_tanque; u/ano = FD ÷ km/u; GEE/ano = u/ano x g/u ÷ 1000
#   km/kWh = 3,6 ÷ E_tomada; kWh/ano = ED ÷ km/kWh; GEE/ano = kWh x 3,6 x g/MJ ÷ 1000
#   autonomia = max(tanque, tanque para a autonomia recomendada) x km/u   (M4 U96, U97)
# --------------------------------------------------------------------------
def case_scenario(pt: str, rule: dict, p: sz.Params, m3: dict, fuel, elec, *, uf: float,
                  annual_km: float, tank_units: float, target_km: float) -> dict:
    e = scenario_energy(pt, rule, p, m3, fuel_family(fuel))
    share = electric_share(rule, uf)
    ed, fd = annual_km * share, annual_km * (1 - share)
    tank, plug = e["EnergyTankMJkm"], e["EnergyPlugMJkm"]
    km_u = fuel.mj_per_unit / tank if tank else 0.0
    km_kwh = KWH_MJ / plug if plug else 0.0
    units = fd / km_u if km_u else 0.0
    kwh = ed / km_kwh if km_kwh else 0.0
    need = target_km / km_u if km_u else 0.0
    fuel_kg = units * fuel.g_per_unit / 1000
    elec_kg = elec.g_per_mj * KWH_MJ * kwh / 1000
    use_kg = fuel_kg + elec_kg
    return dict(
        EngineEfficiency=e["EngineEfficiency"], EnergyTankMJkm=tank, EnergyPlugMJkm=plug,
        UF=share, ElectricKmYear=ed, FuelKmYear=fd, KmPerUnit=km_u, KmPerKWh=km_kwh,
        FuelUnitsYear=units, KWhYear=kwh,
        FuelAutonomyKm=max(tank_units, need) * km_u if km_u else 0.0, TankForTargetL=need,
        FuelGPerUnit=fuel.g_per_unit, ElecGPerMJ=elec.g_per_mj, FuelKgYear=fuel_kg,
        ElecKgYear=elec_kg, UseKgYear=use_kg,
        FuelGkm=fuel_kg * 1000 / fd if fd else 0.0, ElecGkm=elec_kg * 1000 / ed if ed else 0.0,
        UseGkm=use_kg * 1000 / annual_km)


def fuel_family(fuel) -> str | None:
    return getattr(fuel, "family", None)


# --------------------------------------------------------------------------
# BLOCO UP4 -- berço ao túmulo e curva acumulada
#   Veículo = produção inicial + reposições + fim de vida (C35, B1); uso = GEE/ano x anos.
#   g/km: veículo x 1000 ÷ vida em km (M4 U82) + uso x 1000 ÷ distância anual (U102).
# --------------------------------------------------------------------------
def cradle_to_grave(production: float, replacements: float, end_of_life: float,
                    use_kg_year: float, *, annual_km: float, years: float,
                    corrective: float = 0.0) -> dict:
    """`corrective`: emissões da manutenção corretiva na vida (B6, CM_EMISSIONS; 0 = como o
    i3ET). Somam-se à vida do veículo e ficam também em CorrectiveKg."""
    lifespan = annual_km * years
    vehicle = production + replacements + end_of_life + corrective
    use = use_kg_year * years
    return dict(LifespanKm=lifespan, LifespanYears=years, ProductionKg=production,
                ReplacementsKg=replacements, EndOfLifeKg=end_of_life, CorrectiveKg=corrective,
                VehicleKg=vehicle,
                UseKg=use, TotalKg=vehicle + use, VehicleGkm=vehicle * 1000 / lifespan,
                UseGkm=use_kg_year * 1000 / annual_km,
                TotalGkm=vehicle * 1000 / lifespan + use_kg_year * 1000 / annual_km)


def cumulative(production: float, events: list[tuple[float, float]], end_of_life: float,
               use_kg_year: float, *, annual_km: float, years: float,
               corrective: list[float] | None = None) -> list[dict]:
    """Ano 0 = produção. Cada ano soma o uso do ano e as reposições cujo km cai nele; o fim de
    vida entra no último ano. `corrective`: emissões da corretiva de cada ano (B6)."""
    n = math.ceil(years - 1e-9)
    lifespan = annual_km * years
    rows, cum = [dict(Year=0, Km=0.0, CumulativeKg=production)], production
    for y in range(1, n + 1):
        km0, km1 = annual_km * (y - 1), min(annual_km * y, lifespan)
        frac = (km1 - km0) / annual_km
        cum += use_kg_year * frac + sum(g for km, g in events if km0 < km <= km1)
        if corrective and y < len(corrective):
            cum += corrective[y]
        if y == n:
            cum += end_of_life
        rows.append(dict(Year=y, Km=km1, CumulativeKg=cum))
    return rows


def crossings(curves: dict[str, list[dict]]) -> list[dict]:
    """Quilometragem em que a curva acumulada de uma motorização passa a ficar abaixo da de
    outra (interpolação linear entre os anos)."""
    out = []
    nomes = list(curves)
    for i, a in enumerate(nomes):
        for b in nomes[i + 1:]:
            ca, cb = curves[a], curves[b]
            for r0, r1, s0, s1 in zip(ca, ca[1:], cb, cb[1:]):
                d0 = r0["CumulativeKg"] - s0["CumulativeKg"]
                d1 = r1["CumulativeKg"] - s1["CumulativeKg"]
                if d0 != 0 and d0 * d1 < 0:
                    t = d0 / (d0 - d1)
                    km = r0["Km"] + t * (r1["Km"] - r0["Km"])
                    out.append(dict(A=a, B=b, Km=km, Year=r0["Year"] + t,
                                    LowerAfter=a if d1 < 0 else b))
                    break
    return out
