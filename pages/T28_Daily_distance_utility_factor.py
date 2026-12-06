"""T28 · Daily distance and utility factor — share of the distance a plug-in drives on
electricity.

The daily-distance curve of the chosen profile (P42, parameter X27), scaled to the annual
distance of the project (vehicle life in km ÷ years, rule I74). With the electric range of the
plug-ins (X24) and the charging failure (X29), the utility factor is
UF = [days above range × range + days below × average below] × (1 − BRF) ÷ annual distance
(rule I73). The run computes it the same way (UF_METHOD = Calculated) or uses UF_ENTERED (Entered).
The controls below are a preview; the analysis values are edited on T04.
"""

from __future__ import annotations

import sqlite3

import pandas as pd
import streamlit as st

from core import utility_factor as uf
from ui import flow, navigation, use

flow.begin("Daily distance and utility factor", needs_project=False)
path, ida = use.reading("t28_ida")
conn = sqlite3.connect(path)
try:
    p, origem = use.params(conn, ida)
    curvas = uf.load_curves(conn)
    nomes = dict(conn.execute("SELECT DISTINCT IDProfile, DsProfile FROM P42_DailyDistanceCurve"))
    fmt = flow.display_format(conn)
finally:
    conn.close()

metodo = p.text("UF_METHOD", "Entered")
extra = "" if metodo == "Calculated" else f" (UF_ENTERED = {p('UF_ENTERED'):.4f})"
st.caption(f"Analysis setting: UF_METHOD = **{metodo}**{extra}")
perfis = list(curvas)
atual = p.text("X27", perfis[0])
c1, c2, c3, c4 = st.columns(4)
perfil = c1.selectbox("Daily distance profile", perfis, index=perfis.index(atual)
                      if atual in perfis else 0, format_func=nomes.get)
er = c2.number_input("Electric range (km)", 1.0, 500.0, float(p("X24")), 5.0)
brf = c3.number_input("Charging failure (% of days)", 0.0, 100.0, float(p("X29")) * 100, 1.0)
ad = c4.number_input("Annual distance (km/year)", 1000.0, 100000.0, float(uf.annual_km(p)),
                     500.0)
s = uf.summary(curvas[perfil], er, ad, brf / 100, int(p("DDP_MAXKM", 700)))
a, b, c = st.columns(3)
a.metric("Utility factor · charging adjusted", f"{s['UF']:.2%}")
b.metric("Utility factor · full charging", f"{s['UFFullCharge']:.2%}")
c.metric("Days within electric range", f"{s['DaysBelow']:.1f} / 365")

tab_c, tab_a = st.tabs(["Distance curve", "Annual distance allocation"])
with tab_c:
    dist = pd.DataFrame(uf.distribution(curvas[perfil], ad, int(p("DDP_MAXKM", 700)))["rows"])
    dist["Share of days up to d"] = dist["CumDays"] / 365
    st.line_chart(dist[dist["DailyKm"] <= 4 * max(er, 50)], x="DailyKm",
                  y="Share of days up to d", height=280)
    st.caption("Daily distance normalized to the annual distance above. Days within range and "
               "the distance UF measure different things: on a longer day the first "
               "kilometres of the electric range are still driven on electricity.")
    st.download_button("Download distribution (CSV)", dist.to_csv(index=False),
                       file_name=f"daily_distance_{perfil}.csv", mime="text/csv")
with tab_a:
    tab = pd.DataFrame([
        dict(Item="Electric (days below range)", Km=s["DaysBelow"] * s["AvgBelowKm"]
             * (1 - brf / 100)),
        dict(Item="Electric (first range km on longer days)", Km=s["DaysAbove"] * er
             * (1 - brf / 100)),
        dict(Item="Fuel (beyond the range)", Km=ad - s["ElectricKmYear"]
             - (s["UFFullCharge"] - s["UF"]) * ad),
        dict(Item="Fuel (charging failure)", Km=(s["UFFullCharge"] - s["UF"]) * ad)])
    tab["Share"] = tab["Km"] / ad
    use.show(tab, {"Km": "distance", "Share": "share"}, fmt,
             {"Km": "km/year", "Share": "Share (%)"})
    st.caption("Charging failure is assumed independent of the daily distance; one full usable "
               "electric range is available on each charged day.")

navigation.link("T04")
navigation.link("T31")
