"""Forças, potência e energia segundo a segundo (M3, B3). Sem Streamlit, sem estado.

Reproduz as guias 'EID-<motorização>_<ciclo>' e 'PD-…' da planilha (docs/15;
EspecificacaoB3, §2.2) e o resumo da guia 'M3 Energy Module' (linhas 15 a 45). A paridade
com a planilha foi conferida célula a célula (tests/test_energy.py).

Convenções da planilha mantidas: energia em kJ por intervalo e distância em m, de modo que
kJ/m = MJ/km; o segundo i usa a velocidade do segundo seguinte (o último usa 0).

Blocos:
    EN1  entradas de estrada (RoadInputs)
    EN2  laço segundo a segundo: forças, potência, energia e frenagem regenerativa
    EN3  intensidade e potência pelas médias do ciclo (bloco W da guia)
    EN4  resumo de um ciclo (linhas 13 a 39 da guia)
    EN5  resumo de uma norma (guia '_Test Cycles') e linhas 42 a 45 do M3
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from core import cycles as cy

# --------------------------------------------------------------------------
# BLOCO EN1 -- entradas de estrada (M3 linhas 5 a 14; guia, W2 a W15)
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class RoadInputs:
    mass_kg: float              # massa em operação (M4 linha 79)
    eta_transmission: float     # ηt (M3 linha 6)
    slope: float = 0.0          # inclinação (0 na EID; rampa F36 na PD)
    rb_usage: float = 0.0       # ϐrb, uso da frenagem regenerativa (M3 linha 9)
    rb_efficiency: float = 0.0  # ηrb (M3 linha 10)
    mass_factor: float = 1.08   # δ, massa rotativa (M3 linha 11)
    rolling: float = 0.0        # fr (M3 linha 12)
    drag: float = 0.0           # Cd (M3 linha 13)
    area_m2: float = 0.0        # área frontal (M3 linha 14)
    gravity: float = 9.81       # g (F82)
    air_density: float = 1.1838  # ρ (F83)
    system_efficiency: float = 1.0  # M3 linha 5 (só para a linha 42, do tanque à roda)


# --------------------------------------------------------------------------
# BLOCO EN2 -- laço segundo a segundo (colunas D a AP da guia, linhas 52 em diante)
# --------------------------------------------------------------------------
def per_second(cycle: cy.Cycle, r: RoadInputs, *, keep: bool = False) -> dict:
    """Somas do ciclo (linha 49 da guia) e, com keep=True, a série completa (T22)."""
    m, g = r.mass_kg, r.gravity
    cos_a, sin_a = math.cos(math.atan(r.slope)), math.sin(math.atan(r.slope))
    fr_kn = m * g * r.rolling * cos_a / 1000          # L
    fg_kn = m * g * sin_a / 1000                       # N
    aero_k = 0.5 * r.air_density * r.drag * r.area_m2 / 1000
    v, acc = cycle.speed, cycle.accel
    n = len(v)
    s = dict(H=0.0, P=0.0, Pmax=0.0, Xneg=0.0, Y=0.0, Z=0.0, AA=0.0, AB=0.0, AC=0.0,
             AD=0.0, AE=0.0, AF=0.0, AG=0.0)
    serie = []
    for i in range(n):
        vi = v[i]
        vn = v[i + 1] if i + 1 < n else 0.0
        a = acc[i]
        pos = a if a > 0 else 0.0
        neg = a if a < 0 else None
        h = vi / 3.6 + a / 2                                   # H, m
        fa = aero_k * (vi / 3.6) ** 2                          # K, kN
        fi = m * r.mass_factor * pos / 1000                    # M, kN
        vm = (vn + vi) / (2 * 3.6)
        pa, pr, pi, pg = vm * fa, vm * fr_kn, vm * fi, vm * fg_kn   # Q a T, kW
        p = (pa + pr + pi + pg) / r.eta_transmission          # P, kW
        x = (((vn / 3.6) ** 2 - (vi / 3.6) ** 2) * m / 2) / 1000     # X, kJ
        ab, ac, ad, ae = h * fa, h * fr_kn, h * fi, h * fg_kn  # AB a AE, kJ
        aa = (ab + ac + ad + ae) / r.eta_transmission          # AA, kJ
        y = x + aa if (x + aa) < 0 else 0.0                    # Y
        if x < 0:
            z = 0.0 if (x + aa) < 0 else x + aa                # Z
        else:
            z = aa
        ag = r.rb_usage * r.rb_efficiency * (
            (h * (m * neg) / 1000 if neg is not None else 0.0) + ((y - x) if x < 0 else 0.0))
        s["H"] += h
        s["P"] += p
        s["Pmax"] = max(s["Pmax"], p)
        s["Xneg"] += x if x < 0 else 0.0
        s["Y"] += y
        s["Z"] += z
        s["AA"] += aa
        s["AB"] += ab
        s["AC"] += ac
        s["AD"] += ad
        s["AE"] += ae
        s["AF"] += aa - ab - ac - ad - ae
        s["AG"] += ag
        if keep:
            serie.append(dict(second=i + 1, speed_kmh=vi, accel_ms2=a, dist_m=h,
                              f_aero_kn=fa, f_roll_kn=fr_kn, f_inertia_kn=fi, f_grade_kn=fg_kn,
                              p_engine_kw=p, kinetic_kj=x, e_net_kj=z, e_engine_kj=aa,
                              e_regen_kj=ag))
    s["n"] = n
    if keep:
        s["series"] = serie
    return s


# --------------------------------------------------------------------------
# BLOCO EN3 -- pelas médias do ciclo (guia, bloco W: W16 a W29)
# --------------------------------------------------------------------------
def from_averages(avg_speed_kmh: float, avg_acc: float, avg_dec: float,
                  r: RoadInputs) -> tuple[float, float]:
    """(intensidade energética MJ/km, potência média kW) pelas médias: W23 e W16."""
    m, g = r.mass_kg, r.gravity
    a = math.atan(r.slope)
    vs = avg_speed_kmh / 3.6
    w24 = (0.5 * r.air_density * r.drag * r.area_m2 * vs ** 2) / 1000
    w25 = (m * g * r.rolling * math.cos(a)) / 1000
    w26 = (m * r.mass_factor * avg_acc) / 1000
    w27 = (m * g * math.sin(a)) / 1000
    p_parts = [vs / 1000 * f for f in (0.5 * r.air_density * r.drag * r.area_m2 * vs ** 2,
                                       m * g * r.rolling * math.cos(a),
                                       m * r.mass_factor * avg_acc, m * g * math.sin(a))]
    w16 = sum(p_parts) / r.eta_transmission
    w21 = w16 - sum(p_parts)
    w28 = w21 / vs if vs else 0.0
    w29 = -(2 / 3) * (m * avg_dec) * r.rb_usage / 1000     # avg_dec > 0 (W9 = -G44)
    return w24 + w25 + w26 + w27 + w28 + w29, w16


# --------------------------------------------------------------------------
# BLOCO EN4 -- resumo de um ciclo (guia, C13 a C39)
# --------------------------------------------------------------------------
def cycle_summary(cycle: cy.Cycle, r: RoadInputs) -> dict[str, float]:
    st = cy.statistics(cycle)
    s = per_second(cycle, r)
    d = s["H"]                                   # m
    ei_va, p_va = from_averages(st["AvgSpeedKmh"], st["AvgAccelMs2"],
                                -st["AvgDecelMs2"], r)
    kinetic_total = s["Xneg"] / d
    kinetic_rb = s["Y"] / d
    regen = s["AG"] / d
    e5f = s["AA"] / d
    out = dict(st)
    out.update(
        EIWheel=(s["Z"] + (s["AG"] if s["AG"] < 0 else 0.0)) / d,      # C23 (AI44)
        EIFromForces=ei_va,                                              # C24 (W23)
        MaxPowerKW=s["Pmax"],                                            # C25 (P43)
        AvgPowerKW=s["P"] / s["n"],                                      # C26 (P44)
        AvgPowerFromForcesKW=p_va,                                       # C27 (W16)
        EIWheelNoRB=s["Z"] / d,                                          # C28 (AI45)
        KineticTotal=kinetic_total,                                      # C29
        KineticToRB=kinetic_rb,                                          # C30
        KineticToForces=kinetic_total - kinetic_rb,                      # C31
        ERegen=regen,                                                    # C32
        EEngine5F=e5f,                                                   # C33
        EAero=s["AB"] / d, ERolling=s["AC"] / d, EInertia=s["AD"] / d,   # C34 a C36
        EGrade=s["AE"] / d, ETransmission=s["AF"] / d,                   # C37, C38
        ENetRequired=(kinetic_total - kinetic_rb) + regen + e5f,         # C39
    )
    return out


# --------------------------------------------------------------------------
# BLOCO EN5 -- resumo de uma norma (guia '_Test Cycles', colunas I a L; M3 linhas 15 a 45)
# --------------------------------------------------------------------------
def norm_summary(cycles: dict[str, cy.Cycle], norm: list[cy.NormPart], r: RoadInputs,
                 *, fuel_mj_per_liter: float | None = None) -> dict[str, float]:
    """Resultado da norma, com as linhas 42 a 45 do M3.

    42: do tanque à roda = intensidade no eixo ÷ eficiência do sistema (M3 linha 5);
    43: km por litro com `fuel_mj_per_liter` (a planilha usa M4 P11; B4 refina);
    44: km por kWh = 3,6 ÷ linha 42;  45: ƒrb = sem RB ÷ com RB.
    """
    partes = [(p.weight, cycle_summary(cycles[p.idtc], r)) for p in norm]
    out = cy.aggregate(partes)
    ptw = out["EIWheel"] / r.system_efficiency
    out["EnergyPTW"] = ptw
    if fuel_mj_per_liter:
        out["FuelEconomyKmL"] = fuel_mj_per_liter / ptw
    out["FuelEconomyKmKWh"] = 3.6 / ptw
    out["RBImpact"] = out["EIWheelNoRB"] / out["EIWheel"] if out["EIWheel"] else 1.0
    return out
