"""T30 · Battery degradation — lifetime usable capacity and battery life.

The model represents degradation by lifetime-average usable capacity factors (X53 BEV, X54
PHEV and SPHEV), used in battery sizing (T24), and by the battery life (X75) compared with
the vehicle life (X74); a traction-battery replacement is a maintenance choice (T16). The
state-of-health scenario below is illustrative and changes no result.
"""

from __future__ import annotations

import sqlite3

import pandas as pd
import streamlit as st

from ui import flow, navigation, use

flow.begin("Battery degradation", needs_project=False)
path, ida = use.reading("t30_ida")
conn = sqlite3.connect(path)
try:
    p, origem = use.params(conn, ida)
    fmt = flow.display_format(conn)
finally:
    conn.close()

tab_s, tab_h = st.tabs(["Source assumptions", "SOH scenario (illustrative)"])
with tab_s:
    df = pd.DataFrame([
        dict(Quantity="BEV lifetime-average usable capacity factor", Value=p("X53"),
             Parameter="X53", Origin=origem.get("X53", "-")),
        dict(Quantity="PHEV and SPHEV lifetime-average usable capacity factor", Value=p("X54"),
             Parameter="X54", Origin=origem.get("X54", "-")),
        dict(Quantity="Battery life (thousand km)", Value=p("X75"), Parameter="X75",
             Origin=origem.get("X75", "-")),
        dict(Quantity="Vehicle life (thousand km)", Value=p("X74"), Parameter="X74",
             Origin=origem.get("X74", "-"))])
    use.show(df, {"Value": "ratio"}, fmt)
    vida = p("X75") / p("X74")
    st.metric("Battery life ÷ vehicle life", f"{vida:.2f}")
    st.caption("Lifetime-average usable capacity is not the final state of health: it is the "
               "average fraction of the nominal capacity available over the vehicle life, "
               "which is why the battery on T24 is larger than the range alone would need. "
               "A traction-battery replacement is chosen on T16 (Maintenance).")
with tab_h:
    a, b, c = st.columns(3)
    s0 = a.number_input("Initial SOH (%)", 50.0, 100.0, 100.0, 1.0)
    s1 = b.number_input("Final SOH (%)", 30.0, 100.0, 80.0, 1.0)
    dist = c.number_input("Scenario distance (km)", 10000.0, 500000.0,
                          float(p("X75")) * 1000, 10000.0)
    km = [dist * i / 20 for i in range(21)]
    serie = pd.DataFrame(dict(Km=km, SOH=[s0 + (s1 - s0) * k / dist for k in km]))
    st.line_chart(serie, x="Km", y="SOH", height=240)
    st.caption(f"Average SOH over the scenario: {(s0 + s1) / 2:.1f}%. Linear in distance; "
               "calendar age, temperature, chemistry, charging rate and cycle depth are not "
               "represented. This preview does not change any result.")
navigation.link("T24")
navigation.link("T16")
