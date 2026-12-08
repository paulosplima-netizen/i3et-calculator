"""T16 · Maintenance — which parts are replaced during the vehicle life, and when.

The number of replacements is computed from the interval (km) and the life;
there is no replacement at the end of life. Choices are saved in D10 and are
frozen with the analysis (T41).
"""

from __future__ import annotations

import pandas as pd
import streamlit as st

from core import b1_choices, maintenance
from core import control_params as cp
from ui import flow, navigation

ctx = flow.begin("Maintenance", edit=True)
with flow.connect(ctx.path) as conn:
    ida = flow.pick_analysis(conn)
    if ida is None:
        st.stop()
    items = pd.read_sql_query("SELECT * FROM P31_MaintenanceItem ORDER BY IDMI", conn)
    saved = b1_choices.load(conn, ida) or {
        "MaintenanceMode": "Sim", "Scenario": "REFERENCE", "VehicleLifeKm": None,
        "EoLMethod": b1_choices.DEFAULT_EOL, "items": []}

    st.markdown("**Reference** uses the intervals approved for the calculator; **User** lets you "
                "change the interval of each item (km) or switch it off.")
    mode = st.radio("Maintenance", list(maintenance.MODES),
                    index=list(maintenance.MODES).index(saved["MaintenanceMode"]),
                    horizontal=True, disabled=not ctx.can_edit,
                    help="Sim: parts and fluids. Sim Bat: also the traction battery. "
                         "Não: no replacements.")
    scenario = st.radio("Scenario", ["REFERENCE", "USER"],
                        index=["REFERENCE", "USER"].index(saved["Scenario"]), horizontal=True,
                        disabled=not ctx.can_edit)
    life = st.number_input("Vehicle life (km) — empty uses the panel value",
                           min_value=0.0, value=float(saved["VehicleLifeKm"] or 0.0),
                           step=10000.0, disabled=not ctx.can_edit)

    user = {i["IDMI"]: i for i in saved["items"]}
    table = items.copy()
    table["Reference km"] = table["IntervalKm"]
    table["IntervalKm"] = [user[i]["IntervalKm"] if i in user and user[i]["IntervalKm"]
                           is not None else k for i, k in zip(table["IDMI"], table["IntervalKm"])]
    table["Active"] = [user[i]["Active"] if i in user else True for i in table["IDMI"]]
    shown = [c for c in ("IDMI", "ItemKind", "Reference km", "IntervalKm", "Active")
             if c in table.columns]
    edited = st.data_editor(
        table[shown], hide_index=True, use_container_width=True,
        disabled=[c for c in shown if c not in ("IntervalKm", "Active")]
        if scenario == "USER" and ctx.can_edit else True,
        key=f"t16_items_{ida}")
    if scenario == "REFERENCE":
        st.caption("Reference scenario: the table is read-only.")

    if st.button("Save maintenance choices", disabled=not ctx.can_edit):
        rows = [{"IDMI": r.IDMI,
                 "IntervalKm": None if pd.isna(r.IntervalKm) else float(r.IntervalKm),
                 "Active": bool(r.Active)} for r in edited.itertuples()]
        try:
            b1_choices.save_maintenance(conn, ida, mode=mode, scenario=scenario,
                                        vehicle_life_km=float(life) or None, items=rows,
                                        author=ctx.ident.get("ProjectName", ""))
            st.success("Saved. Freeze the analysis again (T41) to use these choices.")
        except ValueError as e:
            st.error(str(e))

# ------------------------------------------------------------------ bateria de tração
st.markdown("#### Traction battery over the vehicle life")
with flow.connect(ctx.path) as conn:
    prof = conn.execute("SELECT ParamProfile FROM D06_Analysis WHERE IDA = ?",
                        (ida,)).fetchone()[0]
    eff = cp.effective_values(conn, ida, prof)
if "BATT_METHOD" not in eff:
    st.info("This project's reference base does not have the battery-life option yet "
            "(update the base).")
else:
    metodos = {"Workbook": "Workbook (as the i3ET)", "BatteryLife": "Battery lifespan"}
    atual = eff["BATT_METHOD"].text or "Workbook"
    a1, a2, a3 = st.columns([2, 1, 1])
    met = a1.radio("Method", list(metodos), index=list(metodos).index(atual),
                   format_func=metodos.get, horizontal=True, disabled=not ctx.can_edit,
                   key=f"t16_bm_{ida}")
    vida = a2.number_input("Battery lifespan (10³ km, X75)", min_value=1.0,
                           value=float(eff["X75"].value or 200.0), step=10.0,
                           disabled=not ctx.can_edit or met != "BatteryLife",
                           key=f"t16_bl_{ida}")
    seg = a3.number_input("Second-life share (%)", min_value=0.0, max_value=100.0,
                          value=float(eff["BATT_SECOND_LIFE"].value
                                      if eff["BATT_SECOND_LIFE"].value is not None else 1.0)
                          * 100.0, step=10.0,
                          disabled=not ctx.can_edit or met != "BatteryLife",
                          key=f"t16_sl_{ida}")
    st.caption(
        "**Workbook:** the traction battery is replaced only in mode *Sim Bat*, by the interval "
        "of the table above (as M2 T500). **Battery lifespan:** a new battery at each X75 km "
        "within the vehicle life, in any mode, with its production and the end of life of the "
        "removed one in the year of the replacement. At the vehicle end of life the last "
        "battery has used part of its life: with a second life, the vehicle keeps only that "
        "part of the battery end of life and receives a credit for the unused part of its "
        "production, which goes to the second use (0% = no second life, the last battery "
        "counts in full). The life-cycle cost (T34) follows: replacements paid in their year "
        "and the unused part returned as residual value. X75 is also on T34 and T04.")
    mud = []
    if met != atual:
        mud.append(("BATT_METHOD", None, met))
    if abs(vida - float(eff["X75"].value or 0.0)) > 1e-9:
        mud.append(("X75", float(vida), None))
    if abs(seg / 100.0 - float(eff["BATT_SECOND_LIFE"].value
                               if eff["BATT_SECOND_LIFE"].value is not None else 1.0)) > 1e-9:
        mud.append(("BATT_SECOND_LIFE", seg / 100.0, None))
    if mud and ctx.can_edit and st.button("Save battery choices", key="t16_bsave"):
        try:
            with flow.connect(ctx.path) as conn:
                for idcp, v, t in mud:
                    cp.set_value(conn, ida, idcp, prof, value=v, text=t, source="User, T16")
            st.success("Saved. Freeze the analysis again (T41) to use these choices.")
        except ValueError as e:
            st.error(str(e))

navigation.link("T18")
