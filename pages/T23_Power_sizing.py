"""T23 · Power sizing — rated powers of each powertrain in the equalized comparison.

Required power = peak of the PD run (cycle with the sizing grade). The reference ICEV keeps
its rated power; its margin over its own required power (rated ÷ required) is applied to the
other five (rule I66), so the margin is computed in each run, never fixed.
"""

from __future__ import annotations

import pandas as pd
import streamlit as st

from core import formatting as fm
from ui import energy, flow, navigation

ctx = flow.begin("Power sizing")
with flow.connect(ctx.path) as conn:
    sel = energy.pick_b3_run(conn)
    if sel is None:
        st.stop()
    ida, rid = sel
    fmt = flow.display_format(conn)
    casos = energy.cases(conn, ida)
    c20 = pd.read_sql_query(
        "SELECT c.* FROM C20_PowerSizing c WHERE c.RunID = ? AND c.Iteration = (SELECT "
        "MAX(Iteration) FROM C20_PowerSizing x WHERE x.RunID = c.RunID AND x.IDCase = "
        "c.IDCase)", conn, params=(rid,)).merge(casos, on="IDCase")
    excel = pd.read_sql_query(
        "SELECT CaseKey, IDInd, Value FROM P52_ExcelReferenceValue WHERE RefSet = 'CP_OUT_EC' "
        "AND IDInd IN ('O10', 'O11', 'O17')", conn)

k = c20["ReferenceMarginFactor"].dropna()
if len(k):
    st.metric("Margin of the reference ICEV (rated ÷ required)", fm.fmt(k.iloc[0], "ratio", fmt))
t = c20[["CaseKey", "Powertrain", "SizingOrigin_x", "RequiredPowerKW", "ICEPowerKW",
         "EEPowerKW", "GeneratorKW", "CombinedPowerKW"]].rename(
    columns={"SizingOrigin_x": "Sizing"})
NOMES = {"RequiredPowerKW": "Required (kW)", "ICEPowerKW": "Combustion engine (kW)",
         "EEPowerKW": "Electric motor (kW)", "GeneratorKW": "Generator (kW)",
         "CombinedPowerKW": "Combined (kW)"}
energy.show(t, {c: "power" for c in t.columns if c.endswith("KW")}, fmt, NOMES)
st.bar_chart(t.assign(Vehicle=t["CaseKey"] + "-" + t["Powertrain"])
             .set_index("Vehicle")[["ICEPowerKW", "EEPowerKW", "GeneratorKW"]]
             .rename(columns=NOMES), height=260, stack=False)

if len(excel):
    piv = excel.pivot(index="CaseKey", columns="IDInd", values="Value").rename(
        columns={"O10": "Excel ICE kW", "O11": "Excel EE kW", "O17": "Excel generator kW"})
    comp = t.set_index("CaseKey")[["ICEPowerKW", "EEPowerKW", "GeneratorKW"]].join(
        piv, how="inner")
    if len(comp):
        with st.expander("Compare with the sizing recorded in the Excel model"):
            energy.show(comp, {c: "power" for c in comp.columns}, fmt, NOMES, index=True)
            st.caption("Recorded only for the SELEÇÃO of each category. With the default "
                       "combined power rule the HEV differs (divergence A2 of phase A); with "
                       "'Excel parity' the five calculated powertrains match.")
st.caption("Series hybrids (SHEV, SPHEV): the engine drives the generator, so its power is "
           "the electric motor's divided by the motor × battery × electronics × generator "
           "chain, and it is not added to the traction power.")
navigation.link("T24")
navigation.link("T25")
