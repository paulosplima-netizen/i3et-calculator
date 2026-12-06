"""T44 · Autonomy sweep — battery, mass, power and manufacturing GHG versus electric range.

Re-runs the equalization of the chosen run with the electric range of the PHEV/SPHEV
(parameter X24) or of the BEV (X23) at several values, keeping every other frozen input.
Nothing is saved. Use-phase energy, emissions and cost enter with B4 and B6 (decision 6 of
the author, 06/12/2026).
"""

from __future__ import annotations

import copy
import json

import pandas as pd
import streamlit as st

from core import run
from ui import energy, flow, navigation

TARGETS = {"BEV range (X23)": ("X23", ["BEV"]),
           "PHEV and SPHEV range (X24)": ("X24", ["PHEV", "SPHEV"])}

ctx = flow.begin("Autonomy sweep")
with flow.connect(ctx.path) as conn:
    sel = energy.pick_b3_run(conn)
    if sel is None:
        st.stop()
    ida, rid = sel
    fmt = flow.display_format(conn)
    snap = json.loads(conn.execute("SELECT InputSnapshot FROM D09_Run WHERE RunID = ?",
                                   (rid,)).fetchone()[0])

alvo = st.radio("Range to vary", list(TARGETS), horizontal=True)
idcp, pts = TARGETS[alvo]
atual = snap["control_params"][idcp][0]
c1, c2, c3 = st.columns(3)
lo = c1.number_input("From (km)", min_value=10.0, value=50.0 if idcp == "X24" else 200.0,
                     step=10.0)
hi = c2.number_input("To (km)", min_value=lo, value=150.0 if idcp == "X24" else 600.0,
                     step=10.0)
passo = c3.number_input("Step (km)", min_value=5.0, value=25.0 if idcp == "X24" else 100.0,
                        step=5.0)
valores = []
v = lo
while v <= hi + 1e-9 and len(valores) < 25:
    valores.append(round(v, 6))
    v += passo
st.caption(f"Run value: {atual} km · {len(valores)} points · each point re-runs the "
           "equalization (about 2 s).")

chave = ("t44", rid, idcp, tuple(valores))
if st.button("Run sweep", type="primary"):
    linhas = []
    barra = st.progress(0.0)
    for i, val in enumerate(valores):
        s2 = copy.deepcopy(snap)
        s2["control_params"][idcp][0] = val
        _, _, _, res = run._compute_cases(ctx.path, s2)
        for _key, (c, r) in res.items():
            pt = c["vehicle"]["IDVPT"]
            if pt in pts and r.get("b3"):
                linhas.append(dict(RangeKm=val, Powertrain=pt,
                                   BatteryKWh=r["b3"]["Bat_BatteryKWh"],
                                   ResultRangeKm=r["b3"]["Bat_ResultRangeKm"],
                                   OperatingMassKg=r["b3"]["OperatingMassKg"],
                                   EEPowerKW=r["b3"]["EEPowerKW"],
                                   GHGCradleToGate=float(r["totals"]["GHGCradleToGate"]),
                                   Status=r["b3_run"]["status"]))
        barra.progress((i + 1) / len(valores))
    st.session_state[chave] = pd.DataFrame(linhas)

df = st.session_state.get(chave)
if df is not None and len(df):
    energy.show(df, {"RangeKm": "distance", "BatteryKWh": "ratio", "ResultRangeKm": "distance",
                     "OperatingMassKg": "mass", "EEPowerKW": "power",
                     "GHGCradleToGate": "ghg"}, fmt, {
        "RangeKm": "Range (km)", "BatteryKWh": "Battery (kWh)",
        "ResultRangeKm": "Resulting range (km)", "OperatingMassKg": "Operating mass (kg)",
        "EEPowerKW": "Motor (kW)", "GHGCradleToGate": "GHG cradle to gate (kg CO₂e)"})
    for y in ("BatteryKWh", "OperatingMassKg", "GHGCradleToGate"):
        st.line_chart(df.pivot_table(index="RangeKm", columns="Powertrain", values=y),
                      height=220, y_label=y)
    st.download_button("Download sweep (CSV)", df.to_csv(index=False),
                       file_name=f"{rid}_{idcp}_sweep.csv", mime="text/csv")
navigation.link("T24")
navigation.link("T25")
