"""T25 · Equalization — convergence of the coupled mass, power and battery sizing.

The workbook solves the circular reference with Excel's iterative calculation and keeps no
history. The calculator logs every pass (C22): operating mass, powers, battery and the
largest relative change; it stops at 1e-6 or after 100 passes (decision 3 of the author).
"""

from __future__ import annotations

import pandas as pd
import streamlit as st

from ui import energy, flow, navigation

ctx = flow.begin("Equalization")
with flow.connect(ctx.path) as conn:
    sel = energy.pick_b3_run(conn)
    if sel is None:
        st.stop()
    ida, rid = sel
    fmt = flow.display_format(conn)
    casos = energy.cases(conn, ida)
    log = pd.read_sql_query("SELECT * FROM C22_EqualizationLog WHERE RunID = ? "
                            "ORDER BY Iteration, IDCase", conn, params=(rid,)).merge(
        casos, on="IDCase")

final = log[log["Iteration"] == log["Iteration"].max()]
status = final["Status"].iloc[0]
a, b, c = st.columns(3)
a.metric("Status", status)
b.metric("Passes", int(log["Iteration"].max()))
c.metric("Tolerance", f"{final['Tolerance'].iloc[0]:.0e}")
if status != "Converged":
    st.warning("The equalization did not converge within the pass limit: the results of "
               "this run are shown but must be read with care (rule I68).")

tab_s, tab_l, tab_g = st.tabs(["Final sizing", "Iteration log", "Convergence"])
NOMES = {"SizingOrigin": "Sizing", "OperatingMassKg": "Operating mass (kg)",
         "ICEPowerKW": "Engine (kW)", "EEPowerKW": "Motor (kW)",
         "GeneratorKW": "Generator (kW)", "BatteryKWh": "Battery (kWh)",
         "MaxRelChange": "Largest relative change"}
CLASSES = {"OperatingMassKg": "mass", "ICEPowerKW": "power", "EEPowerKW": "power",
           "GeneratorKW": "power", "BatteryKWh": "ratio", "Iteration": "integer",
           "MaxRelChange": "sci"}
with tab_s:
    energy.show(final[["CaseKey", "Powertrain", "SizingOrigin", "OperatingMassKg",
                       "ICEPowerKW", "EEPowerKW", "GeneratorKW", "BatteryKWh"]],
                CLASSES, fmt, NOMES)
with tab_l:
    pt = st.selectbox("Powertrain", list(final["Powertrain"]), key="t25_pt")
    energy.show(log[log["Powertrain"] == pt][[
        "Iteration", "OperatingMassKg", "ICEPowerKW", "EEPowerKW", "GeneratorKW",
        "BatteryKWh", "MaxRelChange", "Status"]], CLASSES, fmt, NOMES)
    st.download_button("Download iteration log (CSV)", log.to_csv(index=False),
                       file_name=f"{rid}_equalization.csv", mime="text/csv")
with tab_g:
    piv = log.assign(Vehicle=log["CaseKey"] + "-" + log["Powertrain"]).pivot_table(
        index="Iteration", columns="Vehicle", values="OperatingMassKg")
    st.line_chart(piv, height=260)
    ch = log.groupby("Iteration")["MaxRelChange"].max()
    st.line_chart(ch[ch > 0], height=200)
    st.caption("Largest relative change between passes, over mass, powers and battery of "
               "the six powertrains. Change = |new − previous| ÷ max(|new|, |previous|).")
navigation.link("T23")
navigation.link("T24")
