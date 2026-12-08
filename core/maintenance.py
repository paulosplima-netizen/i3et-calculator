"""Reposicoes ao longo da vida do veiculo (T16; M2 T495).

Bloco B1. Sem Streamlit. Cada item de P31 tem um intervalo de reposicao em km;
os eventos ocorrem em k x intervalo, para k = 1, 2, ..., desde que
k x intervalo < L, a vida do veiculo (nao ha reposicao no fim da vida). A
planilha traz so a contagem (T496 a T501); aqui a contagem e calculada e cada
evento e uma linha de C15.

    T495 = I x (T496 + T499 + J x T500 + T501)
    I = 1 se o modo e "Sim" ou "Sim Bat" (0 em "Nao"); J = 1 so em "Sim Bat".

Blocos:
    MT1  numero de eventos de um item
    MT2  GHG de um evento, por tipo de item
    MT3  calculo completo (eventos, totais por item e total)
    MT4  bateria de tracao pela vida da bateria (BATT_METHOD = BatteryLife; extensao do
         aplicativo, decisao do autor de 08/12/2026)
"""

from __future__ import annotations

import math

MODES = ("Sim", "Sim Bat", "Não")
IAUX, IPRINC = "Iaux", "Iprinc"


# --------------------------------------------------------------------------
# BLOCO MT1 -- eventos
# --------------------------------------------------------------------------
def event_count(life_km: float, interval_km: float | None) -> int:
    """n = numero de k >= 1 com k x intervalo < L (I39). Sem intervalo ou L <= 0: 0."""
    if not interval_km or interval_km <= 0 or life_km <= 0:
        return 0
    q = life_km / interval_km
    r = round(q)
    return r - 1 if abs(q - r) < 1e-9 else math.floor(q)


# --------------------------------------------------------------------------
# BLOCO MT2 -- GHG de um evento
#   PART     massa do conjunto x soma(participacao x FE do material)
#   BATTERY  GHG de producao do grupo da bateria no veiculo
#   FLUID    FE do fluido x massa do fluido no veiculo
# --------------------------------------------------------------------------
def event_ghg(item: dict, *, part_shares: dict[str, float], ef: dict[str, float],
              fluid_mass: dict[str, float], group_ghg: dict[str, float]) -> float:
    kind = item["ItemKind"]
    if kind == "PART":
        massa = float(item["MassPerUnitKg"])
        return massa * sum(sh * ef[idm] for idm, sh in part_shares.items())
    if kind == "BATTERY":
        return float(group_ghg.get(item["IDGG"], 0.0))
    return float(ef[item["IDM"]]) * float(fluid_mass.get(item["IDM"], 0.0))


# --------------------------------------------------------------------------
# BLOCO MT3 -- calculo
#   Le      : itens (linhas de P31, com IntervalKm possivelmente do usuario),
#             composicao dos conjuntos {IDMI: {IDM: share}}, FE {IDM: EF}, massa
#             dos fluidos {IDM: kg}, GHG por grupo {IDGG: kg}, modo e vida.
#   Devolve : {"events": [...], "by_item": {IDMI: GHG}, "components":
#             {"tires", "aux_battery", "traction_battery", "fluids"}, "total"}
# --------------------------------------------------------------------------
def replacements(items: list[dict], *, life_km: float, mode: str,
                 part_shares: dict[str, dict[str, float]], ef: dict[str, float],
                 fluid_mass: dict[str, float], group_ghg: dict[str, float],
                 active: dict[str, bool] | None = None,
                 battery: dict | None = None) -> dict:
    """`battery`: resultado de battery_life (MT4). Quando dado, a bateria de tracao sai da
    lista (P31 BATT_TRAC) e entram as trocas pela vida da bateria, em qualquer modo."""
    if mode not in MODES:
        raise ValueError(f"modo de manutencao invalido: {mode!r}")
    eventos: list[dict] = []
    por_item: dict[str, float] = {}
    comp = {"tires": 0.0, "aux_battery": 0.0, "traction_battery": 0.0, "fluids": 0.0}
    if mode != "Não":
        for it in items:
            idmi = it["IDMI"]
            if active is not None and not active.get(idmi, True):
                continue
            if it["IDMI"] == "BATT_TRAC" and (mode != "Sim Bat" or battery is not None):
                continue
            n = event_count(life_km, it.get("IntervalKm"))
            g = event_ghg(it, part_shares=part_shares.get(idmi, {}), ef=ef,
                          fluid_mass=fluid_mass, group_ghg=group_ghg) if n else 0.0
            for k in range(1, n + 1):
                eventos.append({"IDMI": idmi, "EventIndex": k,
                                "EventKm": k * float(it["IntervalKm"]), "GHGkg": g})
            por_item[idmi] = n * g
            chave = {"PART": "tires", "FLUID": "fluids"}.get(it["ItemKind"])
            if chave is None:
                chave = "traction_battery" if idmi == "BATT_TRAC" else "aux_battery"
            comp[chave] += n * g
    if battery is not None:
        eventos.extend(battery["events"])
        por_item["BATT_TRAC"] = battery["replacements_kg"]
        comp["traction_battery"] += battery["replacements_kg"]
    return {"events": eventos, "by_item": por_item, "components": comp,
            "total": sum(comp.values())}


# --------------------------------------------------------------------------
# BLOCO MT4 -- bateria de tracao pela vida da bateria (alocacao pelo uso)
#   Lb = vida da bateria (X75), Lv = vida do veiculo, M = producao da bateria (grupo Iprinc),
#   E = fim de vida da bateria (X77 x kWh; 0 quando o metodo de fim de vida nao separa a
#   bateria), f = fracao que vai para a segunda vida (BATT_SECOND_LIFE).
#   - uma troca em cada k x Lb < Lv: M (nova) + E (a retirada), no km da troca;
#   - a ultima bateria usou u = (Lv - n x Lb) / Lb da sua vida (0 < u <= 1);
#   - no fim de vida do veiculo (forma 2): o veiculo arca com (1 - f(1 - u)) x E e recebe o
#     credito f(1 - u) x M, que passa a quem usar a segunda vida.
#   Total da bateria no veiculo: (1 + n) x M + n x E + (1 - f(1-u)) x E - f(1-u) x M; com
#   f = 1 e o mesmo que Lv / Lb ciclos (M + E). Com f = 0, a ultima bateria conta inteira.
# --------------------------------------------------------------------------
def battery_life(*, life_km: float, battery_life_km: float, production_kg: float,
                 eol_kg: float, second_life: float) -> dict:
    if battery_life_km is None or battery_life_km <= 0:
        raise ValueError("a vida da bateria (X75) deve ser maior que zero")
    if not 0.0 <= second_life <= 1.0:
        raise ValueError("a fracao de segunda vida deve estar entre 0 e 1")
    n = event_count(life_km, battery_life_km)
    g = production_kg + eol_kg
    eventos = [{"IDMI": "BATT_TRAC", "EventIndex": k, "EventKm": k * battery_life_km,
                "GHGkg": g} for k in range(1, n + 1)]
    usada = (life_km - n * battery_life_km) / battery_life_km
    sobra = second_life * (1.0 - usada)
    return {"events": eventos, "count": n, "used_share": usada,
            "replacements_kg": n * g, "eol_share": 1.0 - sobra,
            "credit_kg": sobra * production_kg, "production_kg": production_kg,
            "eol_kg": eol_kg}
