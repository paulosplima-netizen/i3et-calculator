"""Equalização das seis motorizações de uma comparação EC (B3). Sem Streamlit.

Liga o dimensionamento (core.sizing) ao cálculo de massa e GEE da Fase A e do B1
(core.calc.calculate_vehicle): cada passada troca, nos parâmetros de cada caso, as
potências (IDVP 2, 3 e 31) e a energia da bateria (IDVP 5) pelas dimensionadas, recalcula a
massa do veículo e soma a massa adicional em operação (I70).

Blocos:
    EQ1  massa em operação de um caso com um dimensionamento novo
    EQ2  laço completo a partir dos casos de uma rodada
"""

from __future__ import annotations

from core import b1_choices
from core import battery as battery_mod
from core import calc
from core import sizing as sz

#: IDVP que o dimensionamento escreve (P07): motor a combustão, elétrico, gerador, bateria.
SIZED_IDVP = {"ICEPowerKW": 2, "EEPowerKW": 3, "GeneratorKW": 31, "Bat_BatteryKWh": 5}


# --------------------------------------------------------------------------
# BLOCO EQ1 -- massa de um caso
# --------------------------------------------------------------------------
def case_result(base, ef_table, cp_values: dict, case: dict,
                sized: dict | None = None, lightweighting=None) -> dict:
    """Resultado completo de um caso (calc.calculate_vehicle), com os parâmetros do caso e,
    se vier, o dimensionamento `sized` por cima (IDVP 2, 3, 31 e 5)."""
    alt, pf = case["alternative"], case["power_factors"]
    gc = {q["IDVP"]: float(q["GC"] or 0.0) for q in case["params"]}
    for key, idvp in SIZED_IDVP.items():
        if sized is not None:
            gc[idvp] = float(sized.get(key) or 0.0)
    supplied = {q["IDVP"] for q in case["params"] if not q["IsCalculated"]}
    bat = next((q["GCText"] for q in case["params"] if q["IDVP"] == 32), None)
    bat = bat if bat not in (None, "", "ND") else None
    # ajuste manual de massa e calibração do caso (T38), como em core.run._compute_cases:
    # sem ajuste (padrão) o resultado é o de antes (E1, 08/12/2026: a equalização ignorava
    # o ajuste manual dos casos calculados)
    mb = b1_choices.mass_basis(case["case"], case["params"]) if "case" in case else None
    extra = {}
    if mb is not None:
        extra = dict(mass_adjustment_kg=float(case["case"].get("MassAdjustmentKg") or 0.0),
                     body_share=b1_choices.body_share(case["case"].get("MassBodyShare")),
                     declared_mass_kg=mb["declared_kg"], auto_calibrate=mb["auto"])
    return calc.calculate_vehicle(
        base, gc, powertrain=case["vehicle"]["IDVPT"], battery_id=bat, idmpv=alt["IDMPV"],
        idvmr=alt["IDVMR"], idefv=alt["IDEFV"], idapv=alt["IDAPV"], boundary=alt["Boundary"],
        ef_table=ef_table, supplied=supplied, power_factors=(pf["ice"], pf["ee"]),
        generic_battery=battery_mod.generic_model(base.get("P58"), bat, cp_values),
        lightweighting=lightweighting, **extra)


def case_mass(base, ef_table, cp_values: dict, case: dict, sized: dict,
              lightweighting=None) -> float:
    """Massa do veículo (sem motorista e combustível) com o dimensionamento `sized`; com a
    redução de massa (B5), a do veículo mais leve."""
    return float(case_result(base, ef_table, cp_values, case, sized,
                             lightweighting)["totals"]["MassIDV"])


# --------------------------------------------------------------------------
# BLOCO EQ2 -- laço
# --------------------------------------------------------------------------
def run(conn, base, ef_table, cp_values: dict, cases_by_pt: dict[str, dict], p: sz.Params,
        veh: sz.Vehicle, start_masses: dict[str, float], *, tol: float = 1e-6,
        max_iter: int = 100, lightweighting=None) -> dict:
    """Equaliza as seis motorizações. `cases_by_pt` = {IDVPT: caso do instantâneo};
    `start_masses` = massa em operação inicial de cada uma (ex.: a do dimensionamento
    gravado). Devolve o resultado de core.sizing.equalize."""
    rules = sz.load_rules(conn)
    cycles = sz.cy.load_cycles(conn)
    norms = sz.cy.load_norms(conn, {k: v for k, v in p.values.items()
                                    if isinstance(v, (int, float))})

    def size_fn(masses):
        return sz.size_once(conn, p, veh, masses, rules=rules, cycles=cycles, norms=norms)

    def mass_fn(pt, result):
        return case_mass(base, ef_table, cp_values, cases_by_pt[pt], result,
                         lightweighting) + \
            sz.additional_mass(pt, rules[pt], p)

    return sz.equalize(size_fn, mass_fn, start_masses, tol=tol, max_iter=max_iter)
