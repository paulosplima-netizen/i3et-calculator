"""T24 · Battery sizing — traction battery energy of each powertrain.

PHEV, SPHEV and BEV: sized by the electric range (plug efficiency × √RTE × plug energy ×
range ÷ 3.6 ÷ usable capacity factor). HEV and SHEV: the kWh chosen in the project
(parameter M4W73). The battery mass follows on T46 (battery models).
"""

from __future__ import annotations

import pandas as pd
import streamlit as st

from core import formatting as fm
from ui import energy, flow, navigation

ctx = flow.begin("Battery sizing")
with flow.connect(ctx.path) as conn:
    sel = energy.pick_b3_run(conn)
    if sel is None:
        st.stop()
    ida, rid = sel
    fmt = flow.display_format(conn)
    casos = energy.cases(conn, ida)
    c21 = pd.read_sql_query(
        "SELECT c.* FROM C21_BatterySizing c WHERE c.RunID = ? AND c.Iteration = (SELECT "
        "MAX(Iteration) FROM C21_BatterySizing x WHERE x.RunID = c.RunID AND x.IDCase = "
        "c.IDCase)", conn, params=(rid,)).merge(casos, on="IDCase")

t = c21[["CaseKey", "Powertrain", "BatteryRule", "TargetRangeKm", "EnergyPlugMJkm",
         "UsableFactor", "BatteryKWh", "ResultRangeKm", "IDB"]]
st.dataframe(fm.frame(t, {"TargetRangeKm": "distance", "ResultRangeKm": "distance",
                          "EnergyPlugMJkm": "ratio", "UsableFactor": "share",
                          "BatteryKWh": "ratio"}, fmt).rename(columns={
    "TargetRangeKm": "Target range (km)", "EnergyPlugMJkm": "Plug energy (MJ/km)",
    "UsableFactor": "Usable factor (%)", "BatteryKWh": "Battery (kWh)",
    "ResultRangeKm": "Resulting range (km)", "IDB": "Battery model"}),
             hide_index=True, use_container_width=True)
st.bar_chart(t.set_index("Powertrain")[["BatteryKWh"]], height=240)
st.caption("A larger battery adds mass, which raises consumption and required power; the "
           "final values come from the equalization (T25). Motor power is not battery "
           "discharge power: peak discharge, charge acceptance and thermal limits are not "
           "checked by the model.")
navigation.link("T46")
navigation.link("T44")
