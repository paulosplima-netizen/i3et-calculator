"""T29 · Load point shifting — combustion-engine efficiency of ICEV, HEV and PHEV.

Three engine families (flex compact below CPV35 litres, flex, diesel). As in the Control
Panel (rule I77), HEV = ICEV × LPS (ICEV → HEV) and PHEV = HEV × LPS (HEV → PHEV): only the
ICEV efficiency and the two LPS factors are entered. The equivalent BSFC is a scalar
conversion, not an engine map: 3600 ÷ (efficiency × lower heating value in MJ/kg).
"""

from __future__ import annotations

import os
import sqlite3

import pandas as pd
import streamlit as st

from core import fuels as fu
from core import sizing as sz
from ui import flow, navigation, use

FAMILIAS = [("GE Compact (flex, below CPV35)", "X35", "X36", "X37", "X38", "X39", None),
            ("GE (flex)", "X40", "X41", "X42", "X43", "X44", None),
            ("Diesel", "X45", "X46", "X47", "X48", "X49", "Diesel")]

flow.begin("Load point shifting", needs_project=False)
path, ida = use.reading("t29_ida")
conn = sqlite3.connect(path)
try:
    p, origem = use.params(conn, ida)
    props = fu.properties(fu.load_rules(conn), p)
    fmt = flow.display_format(conn)
finally:
    conn.close()

FIGURA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ui",
                      "assets", "bsfc_lps.png")
with st.expander("What load point shifting means", expanded=True):
    st.image(FIGURA, use_container_width=True)
    st.caption("A conventional engine follows the wheel demand and spends much of the cycle "
               "at low load, far from its most efficient region. In a hybrid, the electric "
               "machine and the battery shift the engine's operating point towards higher "
               "load and lower BSFC: the surplus charges the battery, or the electric motor "
               "supplies part of the power. The calculator represents this gain with the LPS "
               "factors below (efficiency × factor), not with an engine map.")
st.caption(f"HEV = ICEV × LPS (ICEV→HEV); PHEV = HEV × LPS (HEV→PHEV) · engine displacement "
           f"threshold CPV35 = {p('CPV35'):.2f} L. The ICEV efficiencies and the LPS factors "
           "are edited on T04; the HEV and PHEV efficiencies follow them.")
linhas = []
for nome, ice, lps1, hev, lps2, phev, fam in FAMILIAS:
    disp = 1.0 if "Compact" in nome else 2.0
    linhas.append(dict(Family=nome, ICEV=sz.engine_efficiency("ICEV", disp, p, fam or "GE"),
                       LPS_ICEV_HEV=p(lps1),
                       HEV=sz.engine_efficiency("HEV", disp, p, fam or "GE"),
                       LPS_HEV_PHEV=p(lps2),
                       PHEV=sz.engine_efficiency("PHEV", disp, p, fam or "GE"),
                       Parameters=f"{ice}, {lps1}, {hev}, {lps2}, {phev}"))
tab_e, tab_b = st.tabs(["Efficiency chain", "BSFC equivalence"])
with tab_e:
    use.show(pd.DataFrame(linhas), {"ICEV": "share", "HEV": "share", "PHEV": "share",
                                    "LPS_ICEV_HEV": "ratio", "LPS_HEV_PHEV": "ratio"}, fmt,
             {"ICEV": "ICEV (%)", "HEV": "HEV (%)", "PHEV": "PHEV (%)",
              "LPS_ICEV_HEV": "LPS ICEV→HEV", "LPS_HEV_PHEV": "LPS HEV→PHEV"})
    st.caption("A factor of 1.15 is a 15% relative efficiency gain, not 15 percentage points "
               "and not a 15% fuel saving. Series hybrids (SHEV, SPHEV) use the range-extender "
               "efficiency (X51) instead, set on T20.")
with tab_b:
    dens = {"E100": "AM_DENS_E100", "GASC": "AM_DENS_E30", "DSLB": "AM_DENS_B15"}
    rows = []
    for k, d in dens.items():
        lhv = props[k].mj_per_unit / p(d)
        for nome, *_rest, fam in FAMILIAS:
            if (fam == "Diesel") != (k == "DSLB"):
                continue
            for modo in ("ICEV", "HEV", "PHEV"):
                eta = sz.engine_efficiency(modo, 1.0 if "Compact" in nome else 2.0, p,
                                           fam or "GE")
                rows.append(dict(Fuel=k, Family=nome, Mode=modo, LHV=lhv, Efficiency=eta,
                                 BSFC=3600 / (eta * lhv)))
    use.show(pd.DataFrame(rows), {"LHV": "ratio", "Efficiency": "share", "BSFC": "power"}, fmt,
             {"LHV": "LHV (MJ/kg)", "Efficiency": "Efficiency (%)",
              "BSFC": "Equivalent BSFC (g/kWh)"})
    st.caption("LHV in MJ/kg = energy content (MJ/L, T26) ÷ density (AM_DENS_*). No measured "
               "speed × torque × BSFC map is loaded.")
navigation.link("T20")
navigation.link("T04")
