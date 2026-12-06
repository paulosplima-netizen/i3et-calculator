"""Perfil de distância diária e fator de utilização dos plug-in (M4, B4). Sem Streamlit.

Reproduz a guia '14 UPP_Daily Driving Profile' (colunas I a AF, resumo D13 a D23) e o
Control Panel P20 a P31 (docs/17, §4 e §6; EspecificacaoB4, §1.2). A ordem das contas é a da
planilha, para a paridade ser exata.

Blocos:
    UF1  curvas (P42) e curva acumulada de dias
    UF2  distribuição normalizada para a distância anual do projeto
    UF3  resumo na autonomia elétrica e fator de utilização
"""

from __future__ import annotations

from dataclasses import dataclass

DAYS = 365.0          # M1 da guia: dias do ano

# --------------------------------------------------------------------------
# BLOCO UF1 -- curvas
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class Segment:
    upper_km: float | None
    a: float
    b: float
    c: float
    k: float


def load_curves(conn) -> dict[str, list[Segment]]:
    out: dict[str, list[Segment]] = {}
    for perfil, _seg, up, a, b, c, k in conn.execute(
            "SELECT IDProfile, Segment, UpperKm, CoefA, CoefB, CoefC, CoefK "
            "FROM P42_DailyDistanceCurve ORDER BY IDProfile, Segment"):
        out.setdefault(perfil, []).append(Segment(up, a, b, c, k))
    return out


def cdf(segs: list[Segment], d: float) -> float:
    """Fração acumulada de dias com distância diária até d (coluna J): polinômio do trecho."""
    s = next((x for x in segs if x.upper_km is not None and d <= x.upper_km), segs[-1])
    return s.a * d ** 3 + s.b * d ** 2 + s.c * d ** 1 + s.k


# --------------------------------------------------------------------------
# BLOCO UF2 -- distribuição (colunas I a AF)
#   L (= X): fração de dias de cada distância; quando a curva chega a 1, a linha e as
#   seguintes valem 0 (planilha: IF(K=1,0,K-K anterior)).
#   N1 = distância anual ÷ distância anual do perfil padrão; U = d × N1.
# --------------------------------------------------------------------------
def distribution(segs: list[Segment], annual_km: float, max_km: int = 700) -> dict:
    ds = list(range(1, int(max_km) + 1))
    k_prev = None
    share = []
    for d in ds:
        k = min(cdf(segs, d), 1.0)
        share.append(0.0 if k == 1 else (k if k_prev is None else k - k_prev))
        k_prev = k
    days = [x * DAYS for x in share]                    # M, Y
    std_km = sum(d * m for d, m in zip(ds, days))       # N3
    n1 = annual_km / std_km                             # N1
    rows, aa, ab = [], 0.0, 0.0
    for d, y in zip(ds, days):
        u = d * n1
        z = u * y
        aa, ab = aa + y, ab + z
        rows.append(dict(DailyKm=u, ShareDays=y / DAYS, Days=y, Km=z, CumDays=aa, CumKm=ab,
                         AvgBelow=ab / aa if aa else 0.0,
                         AvgAbove=(annual_km - ab) / (DAYS - aa) if DAYS != aa else 0.0))
    return dict(rows=rows, scale=n1, standard_annual_km=std_km)


# --------------------------------------------------------------------------
# BLOCO UF3 -- resumo e fator de utilização
#   D15 a D17: VLOOKUP aproximado na autonomia (última distância normalizada <= ER).
#   Control Panel: P21 = D17/365; P20 = (1 - P21) x 365; P29 = [P20 x ER + (365 - P20) x
#   D15] x (1 - BRF); P31 = P29 / distância anual.
# --------------------------------------------------------------------------
def summary(segs: list[Segment], er_km: float, annual_km: float, brf: float,
            max_km: int = 700) -> dict[str, float]:
    dist = distribution(segs, annual_km, max_km)
    linha = None
    for r in dist["rows"]:
        if r["DailyKm"] <= er_km:
            linha = r
        else:
            break
    below_days = linha["CumDays"] if linha else 0.0          # D17
    avg_below = linha["AvgBelow"] if linha else 0.0           # D15
    avg_above = linha["AvgAbove"] if linha else annual_km / DAYS
    p21 = below_days / (below_days + (DAYS - below_days))     # E17
    days_above = (1 - p21) * DAYS                             # P20
    full = days_above * er_km + (DAYS - days_above) * avg_below
    electric = full * (1 - brf)                               # P29
    return dict(DaysBelow=below_days, DaysAbove=days_above, AvgBelowKm=avg_below,
                AvgAboveKm=avg_above, ElectricKmYear=electric,
                FuelKmYear=annual_km - electric,              # P28
                UFFullCharge=full / annual_km, UF=electric / annual_km,
                ScaleFactor=dist["scale"], StandardAnnualKm=dist["standard_annual_km"])


def annual_km(p) -> float:
    """Distância anual (I74): vida em km ÷ vida em anos (X74 em mil km; F91 em anos)."""
    return p("X74") * 1000 / p("F91")
