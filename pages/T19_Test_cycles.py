"""T19 · Test cycles — speed traces and norms used by the energy module (M3).

Six cycles, second by second (P37, P38), and the four norms (P39). NBR and EPA combine an
urban and a road cycle with the urban share of the project (parameters M3E47 and M3E48,
editable on T04); NEDC and WLTC are single cycles. Reference data: read-only.
"""

from __future__ import annotations

import sqlite3

import pandas as pd
import streamlit as st

from core import cycles as cy
from ui import energy, flow, navigation

flow.begin("Test cycles", needs_project=False)
path = energy.reading_path()
conn = sqlite3.connect(path)
try:
    ciclos = cy.load_cycles(conn)
    normas = cy.load_norms(conn)
    fmt = flow.display_format(conn)
finally:
    conn.close()

st.caption("Speed traces at 1-second intervals, as used by the workbook's energy sheets "
           "(EID and PD). Acceleration is the workbook's stored value, not a new derivative.")

tab_c, tab_n, tab_s = st.tabs(["Cycle profile", "Norms and weights", "Statistics"])

with tab_c:
    nomes = {k: c.name for k, c in ciclos.items()}
    idtc = st.selectbox("Test cycle", list(nomes), format_func=nomes.get)
    serie = pd.DataFrame(cy.series(ciclos[idtc]))
    a, b = st.columns(2)
    a.line_chart(serie, x="second", y="speed_kmh", height=260)
    b.line_chart(serie, x="second", y="accel_ms2", height=260)
    st.download_button("Download second-by-second CSV", serie.to_csv(index=False),
                       file_name=f"{idtc}_cycle.csv", mime="text/csv")

with tab_n:
    linhas = [dict(Norm=n, Cycle=nomes[p.idtc], Seq=p.seq, Weight=round(p.weight, 4),
                   Parameter=p.weight_idcp or "-") for n, ps in normas.items() for p in ps]
    st.dataframe(pd.DataFrame(linhas), hide_index=True, use_container_width=True)
    st.caption("Averages of a combined norm are weighted by these shares; maxima and minima "
               "take the larger (or smaller) cycle; distance and times are added. The shares "
               "of the open project's analysis are edited on T04 (M3E47, M3E48).")

with tab_s:
    stats = pd.DataFrame([dict(Cycle=c.name, **cy.statistics(c)) for c in ciclos.values()])
    energy.show(stats, {"DistanceKm": "ratio", "TotalTimeS": "integer", "IdleTimeS": "integer",
                        "AvgSpeedKmh": "power", "AvgDrivingSpeedKmh": "power",
                        "MaxSpeedKmh": "power", "AvgAccelMs2": "ratio", "MaxAccelMs2": "ratio",
                        "AvgDecelMs2": "ratio", "MaxDecelMs2": "ratio"}, fmt, {
        "DistanceKm": "Distance (km)", "TotalTimeS": "Total time (s)", "IdleTimeS": "Idle (s)",
        "AvgSpeedKmh": "Avg speed (km/h)", "AvgDrivingSpeedKmh": "Avg driving speed (km/h)",
        "MaxSpeedKmh": "Max speed (km/h)", "AvgAccelMs2": "Avg accel (m/s²)",
        "MaxAccelMs2": "Max accel (m/s²)", "AvgDecelMs2": "Avg decel (m/s²)",
        "MaxDecelMs2": "Max decel (m/s²)"})

navigation.link("T20")
navigation.link("T22")
