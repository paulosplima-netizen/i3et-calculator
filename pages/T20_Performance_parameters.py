"""T20 · Performance parameters — road-load coefficients and efficiencies of the M3.

The parameters the energy module reads (P30, UsedByModule M3, plus the sizing grade and
the electric ranges), with the reference value and the value adopted in the selected
analysis. They are edited on T04; this screen only shows them, grouped by role.
"""

from __future__ import annotations

import pandas as pd
import streamlit as st

from core import control_params
from ui import flow, navigation

EXTRA = ("F36", "X23", "X24", "X30", "X31", "X19", "LPS_METHOD")
GROUPS = [
    ("Road load", ("F79", "F80", "F81", "F82", "F83", "F87", "F36")),
    ("Combustion", tuple(f"X{n}" for n in range(35, 51)) + ("X51", "M4P67", "CPV35", "F84",
                                                            "F85", "F86", "LPS_METHOD")),
    ("Electric drive", ("X52", "X60", "X61", "X62", "X63", "M4P42")),
    ("Charging and battery", ("X53", "X54", "X55", "X56", "X57", "X58", "X59", "X23", "X24",
                              "X30", "M4W73")),
    ("Auxiliaries", ("X64", "X65", "M4P160")),
    ("Operating mass", ("AM_METHOD", "M4P78", "AM_DRIVER", "AM_FUELFILL", "M4U75", "M4V75",
                        "M4W75", "M4X75", "M4Y75", "AM_DENS_E100", "AM_DENS_E30",
                        "AM_DENS_B15", "AM_DENS_GAS")),
    ("Cycles", ("X31", "M3E47", "M3E48")),
]

ctx = flow.begin("Performance parameters")
with flow.connect(ctx.path) as conn:
    ida = flow.pick_analysis(conn)
    p30 = pd.read_sql_query(
        "SELECT IDCP, Cell, Section, Level, DsCP, utCP, DefaultValue, DefaultText, MinValue, "
        "MaxValue, Reference FROM P30_ControlParam WHERE UsedByModule = 'M3' OR IDCP IN "
        f"({', '.join('?' * len(EXTRA))})", conn, params=EXTRA)
    adopted = {}
    if ida is not None:
        prof = conn.execute("SELECT ParamProfile FROM D06_Analysis WHERE IDA = ?",
                            (ida,)).fetchone()[0]
        adopted = control_params.effective_values(conn, ida, prof)
st.caption("Efficiencies are fractions (0.95 = 95%). Values are edited on T04 "
           "(Selected parameters); reference values never change.")
p30["Reference value"] = p30["DefaultValue"].where(p30["DefaultValue"].notna(),
                                                   p30["DefaultText"])
p30["Adopted"] = [(adopted[i].value if adopted[i].value is not None else adopted[i].text)
                  if i in adopted else None for i in p30["IDCP"]]
p30["Origin"] = [adopted[i].source if i in adopted else "-" for i in p30["IDCP"]]
def _txt(v) -> str:
    """Numero com ate 6 algarismos significativos; vazio no lugar de NaN."""
    if v is None or (isinstance(v, float) and pd.isna(v)):
        return ""
    if isinstance(v, (int, float)):
        return f"{v:.6g}"
    return str(v)


cols_num = ["Reference value", "Adopted", "MinValue", "MaxValue"]
for c in cols_num:
    p30[c] = p30[c].map(_txt)
p30 = p30.rename(columns={"DsCP": "Parameter", "utCP": "Unit", "MinValue": "Min",
                          "MaxValue": "Max"})
cols = ["IDCP", "Parameter", "Unit", "Reference value", "Adopted", "Origin", "Min", "Max",
        "Cell", "Reference"]
vistos = set()
for nome, ids in GROUPS:
    sub = p30[p30["IDCP"].isin(ids)]
    vistos |= set(sub["IDCP"])
    with st.expander(f"{nome} ({len(sub)})", expanded=nome == "Road load"):
        st.dataframe(sub[cols].fillna(""), hide_index=True, use_container_width=True)
resto = p30[~p30["IDCP"].isin(vistos)]
if len(resto):
    with st.expander(f"Other M3 parameters ({len(resto)})"):
        st.dataframe(resto[cols].fillna(""), hide_index=True, use_container_width=True)
st.caption("Road-load coefficients of each vehicle (Cd, fr, frontal area, rotating mass "
           "factor) come from the vehicle itself: the recorded configuration or the "
           "reference ICEV of the analysis (docs/15, §9).")
navigation.link("T04")
navigation.link("T21")
