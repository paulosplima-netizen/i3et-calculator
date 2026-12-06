"""T22 · Energy results — forces, power and energy of each powertrain in the test cycle.

From the run (C17 to C19, written by the equalization): energy intensity at the wheel with
and without regenerative braking, energy by force, required power, and the energy asked
from the tank and from the plug. The second-by-second profile is recomputed from the
run's frozen inputs (same numbers as the run).
"""

from __future__ import annotations

import json

import pandas as pd
import streamlit as st

from core import b3_run
from core import cycles as cy
from core import energy as en
from core import formatting as fm
from core import sizing as sz
from ui import energy, flow, navigation

ctx = flow.begin("Energy results")
with flow.connect(ctx.path) as conn:
    sel = energy.pick_b3_run(conn)
    if sel is None:
        st.stop()
    ida, rid = sel
    fmt = flow.display_format(conn)
    casos = energy.cases(conn, ida)
    c19 = pd.read_sql_query("SELECT * FROM C19_EnergyIntensity WHERE RunID = ?", conn,
                            params=(rid,)).merge(casos, on="IDCase")
    c18 = pd.read_sql_query("SELECT * FROM C18_TractiveEnergy WHERE RunID = ? AND IDTC = ''",
                            conn, params=(rid,)).merge(casos, on="IDCase")
    snap = json.loads(conn.execute("SELECT InputSnapshot FROM D09_Run WHERE RunID = ?",
                                   (rid,)).fetchone()[0])
    rules = sz.load_rules(conn)
    ciclos, normas = cy.load_cycles(conn), cy.load_norms(conn)

norm = snap["b3"]["norm"]
st.caption(f"Norm **{norm}** · EID = energy-intensity conditions (no grade) · PD = power "
           f"demand conditions (grade {snap['control_params'].get('F36', [0.1])[0]:.0%}).")
tab_e, tab_f, tab_p = st.tabs(["Energy intensity", "Energy by force", "Second-by-second"])

with tab_e:
    run_sel = st.radio("Conditions", ["EID", "PD"], horizontal=True, key="t22_run")
    t = c19[c19["Run"] == run_sel][[
        "CaseKey", "Powertrain", "OperatingMassKg", "EIWheel", "EIWheelNoRB", "RBImpact",
        "MaxPowerKW", "AvgPowerKW", "PathEfficiency", "EnergyTankMJkm", "EnergyPlugMJkm",
        "EnergyWeightedMJkm"]]
    st.dataframe(fm.frame(t, {"OperatingMassKg": "mass", "MaxPowerKW": "power",
                              "AvgPowerKW": "power", "EIWheel": "ratio", "EIWheelNoRB": "ratio",
                              "RBImpact": "ratio", "PathEfficiency": "share",
                              "EnergyTankMJkm": "ratio", "EnergyPlugMJkm": "ratio",
                              "EnergyWeightedMJkm": "ratio"}, fmt).rename(columns={
        "OperatingMassKg": "Operating mass (kg)", "EIWheel": "EI wheel (MJ/km)",
        "EIWheelNoRB": "EI wheel w/o RB (MJ/km)", "RBImpact": "RB impact ƒrb",
        "MaxPowerKW": "Max power (kW)", "AvgPowerKW": "Avg power (kW)",
        "PathEfficiency": "Path efficiency (%)", "EnergyTankMJkm": "Tank (MJ/km)",
        "EnergyPlugMJkm": "Plug (MJ/km)", "EnergyWeightedMJkm": "Weighted (MJ/km)"}),
                 hide_index=True, use_container_width=True)
    st.caption("EI = energy intensity at the wheel axle (MJ/km). Tank and plug energies "
               "divide it by the efficiency of each path and add idle and auxiliaries; the "
               "weighted value uses the utility factor of the plug-in hybrids.")
    if run_sel == "EID":
        st.bar_chart(t.set_index("Powertrain")[["EnergyWeightedMJkm"]], height=240)

with tab_f:
    run_f = st.radio("Conditions", ["EID", "PD"], horizontal=True, key="t22_runf")
    f = c18[c18["Run"] == run_f].set_index("Powertrain")[
        ["EAero", "ERolling", "EInertia", "EGrade", "ETransmission", "ERegen", "ENetRequired"]]
    st.dataframe(f.round(4), use_container_width=True)
    st.bar_chart(f[["EAero", "ERolling", "EInertia", "EGrade", "ETransmission"]], height=260)

with tab_p:
    pt = st.selectbox("Powertrain", list(c19["Powertrain"].unique()), key="t22_pt")
    run_p = st.radio("Conditions", ["EID", "PD"], horizontal=True, key="t22_runp")
    parte = st.selectbox("Cycle", [p.idtc for p in normas[norm]], key="t22_cyc")
    linha = c19[(c19["Powertrain"] == pt) & (c19["Run"] == run_p)].iloc[0]
    p = b3_run._params(snap)
    veh = sz.Vehicle(reference_power_kw=snap["b3"]["reference_power_kw"],
                     displacement_l=snap["b3"]["displacement_l"],
                     road={k: sz.Road(**v) for k, v in snap["b3"]["road"].items()})
    ri = sz.road_inputs(pt, run_p, rules[pt], p, veh, float(linha["OperatingMassKg"]), 1.0)
    serie = pd.DataFrame(en.per_second(ciclos[parte], ri, keep=True)["series"])
    a, b = st.columns(2)
    a.line_chart(serie, x="second", y="speed_kmh", height=220)
    b.line_chart(serie, x="second", y="p_engine_kw", height=220)
    st.line_chart(serie.assign(cumulative_MJ=serie["e_net_kj"].cumsum() / 1000),
                  x="second", y="cumulative_MJ", height=200)
    st.download_button("Download second-by-second CSV", serie.to_csv(index=False),
                       file_name=f"{rid}_{pt}_{run_p}_{parte}.csv", mime="text/csv")

navigation.link("T23")
navigation.link("T25")
