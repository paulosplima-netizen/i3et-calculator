"""T27 · Fuel emission factors — well-to-wheel factors of the vehicle fuels.

The factors the use phase reads (P30, through P41), with the reference value and the value
adopted in the selected analysis, and the comparison with the workbook's 'FE Fuels' series
(P75, not used in any calculation, rule I78). A user version of the factors is the analysis
itself: values are changed on T04 and recorded with their origin.
"""

from __future__ import annotations

import sqlite3

import pandas as pd
import streamlit as st

from core import fuels as fu
from ui import flow, navigation, use

flow.begin("Fuel emission factors", needs_project=False)
path, ida = use.reading("t27_ida")
conn = sqlite3.connect(path)
try:
    p, origem = use.params(conn, ida)
    ref = use.params(conn, None)[0]
    regras = fu.load_rules(conn)
    props = fu.properties(regras, p)
    props_ref = fu.properties(regras, ref)
    p75 = pd.read_sql_query("SELECT IDVF, RefSet, MJPerUnit, GHGPerMJ, SourceRef "
                            "FROM P75_FuelFactorReference", conn)
    p30 = dict(conn.execute("SELECT IDCP, Cell FROM P30_ControlParam"))
    fmt = flow.display_format(conn)
finally:
    conn.close()

tab_f, tab_c, tab_b = st.tabs(["WTW factors", "Source comparison", "Accounting boundaries"])

with tab_f:
    linhas = []
    for k, r in regras.items():
        idcp = r["GHGIDCP"] or (f"{r['GHGRatioIDCP']} × {r['GHGBaseIDVF']}"
                                if r["GHGRatioIDCP"] else "blend")
        linhas.append(dict(Fuel=r["DsVF"], Code=k, Parameter=idcp,
                           Cell=p30.get(r["GHGIDCP"], "") if r["GHGIDCP"] else "",
                           Reference=props_ref[k].g_per_mj, Adopted=props[k].g_per_mj,
                           Origin=origem.get(r["GHGIDCP"], "computed") if r["GHGIDCP"]
                           else "computed"))
    use.show(pd.DataFrame(linhas), {"Reference": "ratio", "Adopted": "ratio"}, fmt,
             {"Reference": "Reference (g CO₂e/MJ)", "Adopted": "Adopted (g CO₂e/MJ)"})
    st.caption("To use other factors in an analysis, change the parameter on T04 (Selected "
               "parameters): the value is recorded with its origin and the run keeps it.")

with tab_c:
    if len(p75):
        comp = p75.merge(pd.DataFrame([dict(IDVF=k, Workbook=props_ref[k].g_per_mj)
                                       for k in regras]), on="IDVF")
        comp["Difference"] = comp["GHGPerMJ"] - comp["Workbook"]
        comp["Fuel"] = comp["IDVF"].map({k: r["DsVF"] for k, r in regras.items()})
        use.show(comp[["Fuel", "RefSet", "Workbook", "GHGPerMJ", "Difference", "SourceRef"]],
                 {"Workbook": "ratio", "GHGPerMJ": "ratio", "Difference": "ratio"}, fmt,
                 {"Workbook": "Used (g CO₂e/MJ)", "GHGPerMJ": "Other series (g CO₂e/MJ)"})
    st.caption("The other series (sheet 'FE Fuels') feeds no formula. Differences are numeric "
               "only; methodological equivalence has not been verified, and the series are "
               "never merged automatically.")

with tab_b:
    st.dataframe(pd.DataFrame([
        ("WTT and TTW", "Aggregate WTW only", "Do not add tailpipe emissions again."),
        ("Biogenic CO₂", "Not declared by the source cells",
         "A biofuel is not assigned zero WTW emissions; verify the original method."),
        ("Land-use change", "Not declared",
         "Check whether it is included before applying a separate adjustment."),
        ("GWP set and horizon", "Not mapped", "Harmonize before comparing studies."),
        ("Blends", "Computed from components", "Energy-weighted factor (T26)."),
    ], columns=["Topic", "Status", "Interpretation"]), hide_index=True,
        use_container_width=True)

navigation.link("T26")
navigation.link("T04")
