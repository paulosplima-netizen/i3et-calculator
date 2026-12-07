"""T26 · Fuels and blends — energy content and well-to-wheel factors of the vehicle fuels.

Each fuel points to the parameters (P30) that give its energy content and WTW factor
(P41_VehicleFuel). Blends are computed from their components: energy content weighted by
volume, factor weighted by the energy of each component (rules I71, I72). The blend shares of
the analysis are edited on T04 (X20, X21, X22); the builder below is a preview only.
"""

from __future__ import annotations

import sqlite3

import pandas as pd
import streamlit as st

from core import fuels as fu
from ui import flow, navigation, use

flow.begin("Fuels and blends", needs_project=False)
path, ida = use.reading("t26_ida")
conn = sqlite3.connect(path)
try:
    p, origem = use.params(conn, ida)
    regras = fu.load_rules(conn)
    props = fu.properties(regras, p)
    rotulos = fu.labels(regras, p)
    fmt = flow.display_format(conn)
finally:
    conn.close()

tab_c, tab_b, tab_u = st.tabs(["Catalogue", "Blend builder", "Use-phase contribution"])

with tab_c:
    linhas = []
    for k, r in regras.items():
        f = props[k]
        linhas.append(dict(Fuel=r["DsVF"], Code=k, Role=r["Role"], Unit=r["UnitVF"],
                           MJPerUnit=f.mj_per_unit, GPerMJ=f.g_per_mj, GPerUnit=f.g_per_unit,
                           Share=f.share, Scenario=rotulos[k] if r["ScenarioLabel"] else "",
                           Parameters=", ".join(x for x in (r["MJIDCP"], r["GHGIDCP"],
                                                            r["ShareIDCP"], r["GHGRatioIDCP"])
                                                if x)))
    df = pd.DataFrame(linhas)
    use.show(df, {"MJPerUnit": "ratio", "GPerMJ": "ratio", "GPerUnit": "ratio",
                  "Share": "share"}, fmt,
             {"MJPerUnit": "Energy content (MJ/unit)", "GPerMJ": "WTW (g CO₂e/MJ)",
              "GPerUnit": "WTW (g CO₂e/unit)", "Share": "Bio share (%)"}, all_rows=True)
    st.caption("Hydrated ethanol E100 and anhydrous ethanol are separate records; the gasoline "
               "blend uses the anhydrous component, whose factor is E100's × F100R. Blends "
               "have no value of their own: they are always computed from the components.")
    st.download_button("Download catalogue (CSV)", df.to_csv(index=False),
                       file_name="vehicle_fuels.csv", mime="text/csv")

with tab_b:
    misturas = {k: r for k, r in regras.items() if r["Role"] == "Blend"}
    k = st.selectbox("Blend", list(misturas), format_func=lambda x: misturas[x]["DsVF"])
    r = misturas[k]
    fos, bio = props[r["FossilIDVF"]], props[r["BioIDVF"]]
    t0 = float(props[k].share or 0.0)
    t = st.slider(f"Renewable share by volume (parameter {r['ShareIDCP']})", 0.0, 1.0, t0, 0.01)
    mj = t * bio.mj_per_unit + (1 - t) * fos.mj_per_unit
    g = (t * bio.mj_per_unit * bio.g_per_mj + (1 - t) * fos.mj_per_unit * fos.g_per_mj) / mj
    comp = pd.DataFrame([
        dict(Component=regras[r["FossilIDVF"]]["DsVF"], VolumeShare=1 - t,
             EnergyShare=(1 - t) * fos.mj_per_unit / mj, GPerMJ=fos.g_per_mj),
        dict(Component=regras[r["BioIDVF"]]["DsVF"], VolumeShare=t,
             EnergyShare=t * bio.mj_per_unit / mj, GPerMJ=bio.g_per_mj)])
    use.show(comp, {"VolumeShare": "share", "EnergyShare": "share", "GPerMJ": "ratio"}, fmt,
             {"VolumeShare": "Volume share (%)", "EnergyShare": "Energy share (%)",
              "GPerMJ": "WTW (g CO₂e/MJ)"})
    a, b = st.columns(2)
    a.metric(f"Blend energy content (MJ/{r['UnitVF']})", f"{mj:.3f}")
    b.metric("Blend WTW (g CO₂e/MJ)", f"{g:.3f}")
    st.caption(f"Preview only: the analysis uses {t0:.0%} ({origem.get(r['ShareIDCP'], '-')}). "
               f"To change it, edit {r['ShareIDCP']} on T04. Ideal volume additivity is "
               "assumed.")

with tab_u:
    cen = fu.scenarios(regras)
    s = st.selectbox("Fuel", cen, format_func=rotulos.get)
    e = st.number_input("Energy at the tank (MJ/km)", min_value=0.0, value=1.5, step=0.05)
    st.metric("Use-phase contribution (g CO₂e/km)", f"{e * props[s].g_per_mj:.1f}")
    st.caption("Energy × WTW factor of the fuel. Manufacturing, maintenance and end of life are "
               "outside this number; the full result per powertrain is on T31.")

navigation.link("T27")
navigation.link("T04")
