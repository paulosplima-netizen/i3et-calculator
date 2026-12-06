"""T21 · Powertrain architecture — energy path and sizing rules of each powertrain.

Read from P40 (structure only; values are the P30 parameters it points to). Combined
power factors stay on T03 (P56).
"""

from __future__ import annotations

import sqlite3

import pandas as pd
import streamlit as st

from ui import energy, navigation, flow

PATH = {"Combustion": "Fuel tank → combustion engine → transmission → wheels",
        "Series": "Fuel tank → engine → generator → battery → electric motor → wheels",
        "PlugInParallel": "Plug → battery → electric motor, or fuel → engine; both drive "
                          "the wheels (weighted by the utility factor)",
        "PlugInSeries": "Plug → battery → electric motor, or fuel → engine → generator → "
                        "battery → motor (weighted by the utility factor)",
        "Electric": "Plug → charger → battery → power electronics → electric motor → wheels"}
EFF = {"Combustion": "η = η engine (by fuel and displacement: GE Compact, GE or Diesel)",
       "Series": "η = η motor × η range-extender engine × battery round trip × η electronics "
                 "× η generator",
       "PlugInParallel": "η = UF × (η plug × η motor × round trip × η electronics) + (1 − UF) "
                         "× η engine",
       "PlugInSeries": "η = UF × (η plug × η motor × round trip × η electronics) + (1 − UF) × "
                       "series path",
       "Electric": "η = η plug × η motor × battery round trip × η electronics"}
COMP = [("Combustion engine", lambda r: r["ICEPowerRule"] != "None"),
        ("Electric motor", lambda r: r["EEPowerRule"] != "None"),
        ("Generator", lambda r: r["GenPowerRule"] != "None"),
        ("Traction battery", lambda r: r["BatteryRule"] != "None"),
        ("Plug-in charging", lambda r: r["PlugIDCP"] is not None),
        ("Regenerative braking", lambda r: bool(r["RBInEID"])),
        ("Fuel tank", lambda r: r["TankVolumeIDCP"] is not None)]

flow.begin("Powertrain architecture", needs_project=False)
conn = sqlite3.connect(energy.reading_path())
try:
    p40 = pd.read_sql_query("SELECT * FROM P40_PowertrainSystem ORDER BY SeqPS", conn)
finally:
    conn.close()
rows = p40.to_dict("records")
tab_a, tab_m, tab_r = st.tabs(["Energy path", "Component matrix", "Sizing rules"])
with tab_a:
    pt = st.radio("Powertrain", [r["IDVPT"] for r in rows], horizontal=True)
    r = next(x for x in rows if x["IDVPT"] == pt)
    st.markdown(f"**{PATH[r['PathKind']]}**")
    st.markdown(EFF[r["PathKind"]])
    st.caption("Tank or plug energy = wheel energy ÷ η + idle energy + auxiliaries. "
               "Regenerative braking: " + ("yes" if r["RBInEID"] else "no") + ".")
    st.caption(f"Workbook cells: {r['SourceCells']}")
with tab_m:
    st.dataframe(pd.DataFrame([{"Component": n, **{x["IDVPT"]: ("✓" if f(x) else "")
                                                   for x in rows}} for n, f in COMP]),
                 hide_index=True, use_container_width=True)
with tab_r:
    cols = ["IDVPT", "ICEPowerRule", "EEPowerRule", "GenPowerRule", "EEShareIDCP",
            "BatteryRule", "BatteryRangeIDCP", "BatteryUsableIDCP", "BatteryKWhIDCP",
            "TransmissionIDCP", "MotorEffIDCP", "PlugIDCP", "RTEIDCP", "PowerElecIDCP",
            "GeneratorIDCP", "RangeExtenderIDCP", "UFIDCP", "TankVolumeIDCP"]
    st.dataframe(p40[cols].astype(str), hide_index=True, use_container_width=True)
    st.caption("Scaled = required power on the sizing grade × margin of the reference ICEV "
               "(its rated power ÷ its own required power), computed in each run. "
               "FromTraction = electric motor ÷ (motor × battery round trip × electronics × "
               "generator). Battery Range = plug efficiency × √RTE × plug energy × range ÷ "
               "3.6 ÷ usable factor; Parameter = the kWh chosen in the project.")
navigation.link("T20")
navigation.link("T23")
navigation.link("T03", "T03 · Combined power factors")
