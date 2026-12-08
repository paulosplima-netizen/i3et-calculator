"""T31 · Use phase and life cycle — cradle to grave by powertrain and fuel.

Vehicle stages (initial production, lifetime replacements, end of life: T18) plus the
well-to-wheel energy of the use phase (C24, C25) give the cradle-to-grave total (C26, rule
I76); the cradle-to-gate result stays separate. The cumulative curve (C27) adds the use of
each year, the replacements in the year they happen and the end of life in the last year.
"""

from __future__ import annotations

import altair as alt
import pandas as pd
import streamlit as st

from core import use_phase as up
from ui import flow, navigation, use



def cumulative_chart(cc: pd.DataFrame) -> alt.Chart:
    """Como o gráfico 'GHG cumulative emissions per year' do Control Panel: uma série por
    motorização, linha tracejada e um ponto por ano."""
    base = alt.Chart(cc).encode(
        x=alt.X("Year:Q", title="Year", axis=alt.Axis(tickMinStep=1, format="d")),
        y=alt.Y("CumulativeKg:Q", title="Cumulative GHG (kg CO₂e/vehicle)",
                axis=alt.Axis(format=",.0f")),
        color=alt.Color("Vehicle:N", title=None,
                        legend=alt.Legend(orient="bottom", columns=6, labelLimit=0)),
        tooltip=[alt.Tooltip("Vehicle:N"), alt.Tooltip("Year:Q"),
                 alt.Tooltip("Km:Q", title="Cumulative km", format=",.0f"),
                 alt.Tooltip("CumulativeKg:Q", title="kg CO₂e", format=",.1f")])
    return (base.mark_line(strokeDash=[5, 4], strokeWidth=1.5)
            + base.mark_point(filled=True, size=55)).properties(
        # área do gráfico em 16:9 (preferência do autor, 07/12/2026), com tamanho fixo para
        # não depender da largura da tela; a legenda fica numa linha embaixo
        width=720, height=405, title="GHG cumulative emissions per year",
        # sem a margem, o tema do Streamlit desenha o eixo Y para fora da coluna e corta os
        # valores, o título do eixo e o começo do título do gráfico
        padding={"left": 80, "top": 10, "right": 10, "bottom": 10},
        autosize=alt.AutoSizeParams(type="pad"))


ctx = flow.begin("Use phase and life cycle")
with flow.connect(ctx.path) as conn:
    sel = use.pick_b4_run(conn)
    if sel is None:
        st.stop()
    ida, rid = sel
    fmt = flow.display_format(conn)
    casos = use.cases(conn, ida)
    casos["Vehicle"] = casos["CaseKey"] + "-" + casos["Powertrain"]
    nomes = use.fuel_names(conn, rid)
    c23 = pd.read_sql_query("SELECT * FROM C23_UtilityFactor WHERE RunID = ?", conn,
                            params=(rid,))
    lc = pd.read_sql_query("SELECT * FROM C26_CradleToGrave WHERE RunID = ?", conn,
                           params=(rid,)).merge(casos, on="IDCase")
    en = pd.read_sql_query("SELECT e.*, g.FuelKgYear, g.ElecKgYear, g.UseKgYear, g.UseGkm "
                           "FROM C24_UsePhaseEnergy e JOIN C25_UsePhaseGHG g USING "
                           "(RunID, IDCase, IDVF) WHERE e.RunID = ?", conn,
                           params=(rid,)).merge(casos, on="IDCase")
    cum = pd.read_sql_query("SELECT * FROM C27_CumulativeGHG WHERE RunID = ?", conn,
                            params=(rid,)).merge(casos, on="IDCase")
    st.caption(flow.summary_phrase(conn, ida))

cenarios = list(dict.fromkeys(en["IDVF"]))
padrao = en.loc[en["IsAnalysisFuel"] == 1, "IDVF"]
a, b = st.columns(2)
fuel = a.selectbox("Fuel / electricity scenario", cenarios,
                   index=cenarios.index(padrao.iloc[0]) if len(padrao) else 0,
                   format_func=lambda k: nomes.get(k, k))
unidade = b.radio("Unit", ["g CO₂e/km", "kg CO₂e/vehicle"], horizontal=True)
u = c23.iloc[0]
st.caption(f"Vehicle life {lc['LifespanKm'].iloc[0]:,.0f} km over "
           f"{lc['LifespanYears'].iloc[0]:g} years · utility factor of the plug-ins "
           f"{u['UF']:.2%} ({u['Method']}) · scenario fuel used only where the vehicle runs on "
           "fuel; electricity always at the grid factor.")

sub = lc[lc["IDVF"] == fuel].sort_values("IDCase")
tab_s, tab_u, tab_f, tab_c, tab_b = st.tabs(["Contribution by life stage", "Use phase",
                                             "Fuel scenarios", "Cumulative emissions",
                                             "Boundary & provenance"])
with tab_s:
    if unidade == "g CO₂e/km":
        km = sub["LifespanKm"]
        t = pd.DataFrame(dict(CaseKey=sub["CaseKey"], Powertrain=sub["Powertrain"],
                              Production=sub["ProductionKg"] * 1000 / km,
                              Replacements=sub["ReplacementsKg"] * 1000 / km,
                              EndOfLife=sub["EndOfLifeKg"] * 1000 / km, Use=sub["UseGkm"],
                              Total=sub["TotalGkm"]))
        classe = "ratio"
    else:
        t = pd.DataFrame(dict(CaseKey=sub["CaseKey"], Powertrain=sub["Powertrain"],
                              Production=sub["ProductionKg"], Replacements=sub["ReplacementsKg"],
                              EndOfLife=sub["EndOfLifeKg"], Use=sub["UseKg"],
                              Total=sub["TotalKg"]))
        classe = "ghg"
    cols = ["Production", "Replacements", "EndOfLife", "Use", "Total"]
    # crédito da segunda vida da bateria (BATT_METHOD = BatteryLife, T16): coluna própria
    cred = sub["SecondLifeCreditKg"].fillna(0.0) if "SecondLifeCreditKg" in sub else None
    if cred is not None and (cred != 0).any():
        t.insert(t.columns.get_loc("EndOfLife") + 1, "SecondLife",
                 (cred * 1000 / sub["LifespanKm"]) if unidade == "g CO₂e/km" else cred)
        cols.insert(3, "SecondLife")
    use.show(t, {c: classe for c in cols}, fmt, {"EndOfLife": "End of life", "Use": "Use · WTW",
                                                 "SecondLife": "Battery 2nd-life credit"})
    st.bar_chart(t.assign(Vehicle=t["CaseKey"] + "-" + t["Powertrain"])
                 .set_index("Vehicle")[cols[:-1]], height=280)
    st.caption("Production is the cradle-to-gate result (T05, T18); replacements and end of "
               "life follow the choices of T16 and T17. Nothing is counted twice. With the "
               "battery-lifespan method (T16), the end of life carries only the used part of "
               "the battery end of life, and the unused part of the last battery's production "
               "is credited to its second life.")
    st.download_button("Download results (CSV)", lc.to_csv(index=False),
                       file_name=f"{rid}_cradle_to_grave.csv", mime="text/csv")

with tab_u:
    e = en[en["IDVF"] == fuel].sort_values("IDCase")
    use.show(e[["CaseKey", "Powertrain", "EngineEfficiency", "EnergyTankMJkm", "EnergyPlugMJkm",
                "UF", "KmPerUnit", "KmPerKWh", "FuelUnitsYear", "KWhYear", "FuelKgYear",
                "ElecKgYear", "UseGkm", "FuelAutonomyKm"]],
             {"EngineEfficiency": "share", "EnergyTankMJkm": "ratio", "EnergyPlugMJkm": "ratio",
              "UF": "share", "KmPerUnit": "ratio", "KmPerKWh": "ratio",
              "FuelUnitsYear": "power", "KWhYear": "power", "FuelKgYear": "ghg",
              "ElecKgYear": "ghg", "UseGkm": "ratio", "FuelAutonomyKm": "distance"}, fmt,
             {"EngineEfficiency": "Engine efficiency (%)", "EnergyTankMJkm": "Tank (MJ/km)",
              "EnergyPlugMJkm": "Plug (MJ/km)", "UF": "Electric share (%)",
              "KmPerUnit": "km per unit", "KmPerKWh": "km/kWh",
              "FuelUnitsYear": "Fuel per year (units)", "KWhYear": "kWh per year",
              "FuelKgYear": "Fuel GHG (kg/year)", "ElecKgYear": "Electricity GHG (kg/year)",
              "UseGkm": "Use (g CO₂e/km)", "FuelAutonomyKm": "Fuel autonomy (km)"})

with tab_f:
    caso = st.selectbox("Vehicle", list(casos["IDCase"]),
                        format_func=lambda i: " · ".join(casos.loc[casos["IDCase"] == i,
                                                                   ["CaseKey", "Powertrain"]]
                                                         .iloc[0]))
    f = lc[lc["IDCase"] == caso].copy()
    f["Fuel"] = f["IDVF"].map(nomes)
    use.show(f[["Fuel", "UseGkm", "TotalGkm", "UseKg", "TotalKg"]],
             {"UseGkm": "ratio", "TotalGkm": "ratio", "UseKg": "ghg", "TotalKg": "ghg"}, fmt,
             {"UseGkm": "Use (g CO₂e/km)", "TotalGkm": "Cradle to grave (g CO₂e/km)",
              "UseKg": "Use (kg CO₂e)", "TotalKg": "Cradle to grave (kg CO₂e)"})
    st.caption("Each scenario uses the engine efficiency of its own family (diesel with the "
               "diesel engine, rule I75). These are scenarios, not a fuel-compatibility "
               "assessment of a commercial vehicle; the BEV keeps the electricity result.")

with tab_c:
    cc = cum[cum["IDVF"] == fuel]
    st.altair_chart(cumulative_chart(cc), use_container_width=False)
    curvas = {pt: g.sort_values("Year")[["Year", "Km", "CumulativeKg"]].to_dict("records")
              for pt, g in cc.groupby("Vehicle")}
    x = pd.DataFrame(up.crossings(curvas))
    if len(x):
        x["Lower after"] = x["LowerAfter"]
        use.show(x[["A", "B", "Km", "Year", "Lower after"]], {"Km": "distance", "Year": "ratio"},
                 fmt, {"Km": "Crossing (km)", "Year": "Crossing (year)"})
    else:
        st.caption("No crossing between the curves over the vehicle life.")
    st.caption("Each point is the cumulative total at the end of a year (year 0 = initial "
               "production). Replacements (T16) and end of life (T17) are one-off emissions: "
               "they enter in the year of their kilometre and in the last year, respectively. "
               "The dashed line only joins the yearly points; the emissions do not accrue "
               "evenly between them.")

with tab_b:
    st.markdown(
        "- **Use · WTW**: well-to-wheel factors (T27) include fuel supply and use; do not add "
        "tailpipe emissions again.\n"
        "- **Plug-in hybrids**: the utility factor (T28) splits the annual distance between "
        "electricity and fuel.\n"
        "- **Cradle to gate** stays as on T05 and T18; this screen adds use, replacements and "
        "end of life.\n"
        f"- Run `{rid}`: tables C23 to C27.")

navigation.link("T28")
navigation.link("T18")
