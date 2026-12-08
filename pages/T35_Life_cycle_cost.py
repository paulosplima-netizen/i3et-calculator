"""T35 · Life-cycle cost — levelized cost by powertrain and fuel (M6, B6).

Reads C29 (vehicle price), C30 (yearly cash flow) and C31 (present values, levelized cost)
of a frozen run. Calculated in US$ as the i3ET; shown in US$ or R$ at the frozen exchange
rate. Parameters on T34; abatement cost on T45.
"""

from __future__ import annotations

import altair as alt
import pandas as pd
import streamlit as st

from core import formatting as fm
from ui import flow, navigation, use
from ui import lcc as ul

CATS = {"PurchasePV": "Purchase & disposal", "LoanPV": "Financing", "EnergyPV": "Energy",
        "InsurancePV": "Insurance & license", "MaintenancePV": "Maintenance & repair",
        "TaxesPV": "Taxes & fees", "ChargersPV": "Chargers & battery", "CarbonPV": "Carbon"}
FLOW = {"PurchaseUSD": "Purchase & disposal", "LoanUSD": "Financing", "FuelUSD": "Fuel",
        "ElectricityUSD": "Electricity", "InsuranceUSD": "Insurance & license",
        "MaintenanceUSD": "Maintenance & repair", "TaxesUSD": "Taxes & fees",
        "ChargersUSD": "Chargers & battery", "CarbonUSD": "Carbon", "TotalUSD": "Total"}


MOMENTO = {True: "all at purchase, as the i3ET",
           False: "each part in the year it happens (production in year 0, replacements in "
                  "their year, end of life in the last year)"}


def chart_props(title: str) -> dict:
    # área do gráfico em 16:9, legenda embaixo numa linha (preferência do autor)
    return dict(width=720, height=405, title=title,
                padding={"left": 80, "top": 10, "right": 10, "bottom": 10},
                autosize=alt.AutoSizeParams(type="pad"))


ctx = flow.begin("Life-cycle cost")
with flow.connect(ctx.path) as conn:
    sel = ul.pick_b6_run(conn)
    if sel is None:
        st.stop()
    ida, rid = sel
    fmt = flow.display_format(conn)
    p, cp = ul.run_params(conn, rid)
    casos = use.cases(conn, ida)
    casos["Vehicle"] = casos["CaseKey"] + "-" + casos["Powertrain"]
    nomes = use.fuel_names(conn, rid)
    c31 = pd.read_sql_query("SELECT * FROM C31_LifeCycleCost WHERE RunID = ?", conn,
                            params=(rid,)).merge(casos, on="IDCase")
    c30 = pd.read_sql_query("SELECT * FROM C30_CostCashFlow WHERE RunID = ?", conn,
                            params=(rid,)).merge(casos, on="IDCase")
    c29 = pd.read_sql_query("SELECT * FROM C29_VehiclePrice WHERE RunID = ?", conn,
                            params=(rid,)).merge(casos, on="IDCase")
    grupos = dict(conn.execute("SELECT IDCG, DsCG FROM P45_CostGroup"))
    st.caption(flow.summary_phrase(conn, ida))

cenarios = list(dict.fromkeys(c31["IDVF"]))
padrao = c31.loc[c31["IsAnalysisFuel"] == 1, "IDVF"]
a, b, c = st.columns([2, 2, 1.4])
fuel = a.selectbox("Fuel / electricity scenario", cenarios,
                   index=cenarios.index(padrao.iloc[0]) if len(padrao) else 0,
                   format_func=lambda k: nomes.get(k, k))
unidade = b.radio("Unit", ["per km", "per vehicle"], horizontal=True)
with c:
    moeda, mult = ul.currency(cp, "t35_moeda", fmt)
por_km = unidade == "per km"
def n(v, q):
    return fm.fmt(v, q, fmt, with_unit=q == "share")


st.caption(f"Horizon {cp.years} years · {n(cp.lifespan_km, 'distance')} km · discount rate "
           f"{n(cp.discount, 'share')}/year · financing {n(cp.down, 'share')} down, "
           f"{n(cp.loan_rate, 'share')}/year, {cp.loan_years} years (Price table) · end of "
           f"life: {cp.terminal} · carbon US$ {n(cp.carbon_usd_t, 'money')}/t ({cp.timing}) · "
           f"corrective maintenance emissions {'on' if cp.cm_on else 'off'}")

sub = c31[c31["IDVF"] == fuel].sort_values("IDCase").copy()
base = sub[sub["Powertrain"] == "ICEV"]
tab_c, tab_b, tab_p, tab_f, tab_a, tab_x = st.tabs(
    ["Comparison", "Cost breakdown", "Vehicle price", "Annual cash flow",
     "Cumulative cost", "Calculation basis"])

# ---------------------------------------------------------------- comparação
with tab_c:
    col = "LCCUSDkm" if por_km else "LCCUSD"
    t = pd.DataFrame(dict(Vehicle=sub["Vehicle"], Price=sub["PriceUSD"] * mult,
                          LCC=sub[col] * mult))
    if len(base):
        t["Diff"] = t["LCC"] - float(base[col].iloc[0]) * mult
        t["DiffPct"] = t["LCC"] / (float(base[col].iloc[0]) * mult) - 1
    classe = "factor" if por_km else "money"
    u = f"{moeda}/km" if por_km else f"{moeda}/vehicle"
    use.show(t, {"Price": "money", "LCC": classe, "Diff": classe, "DiffPct": "share"}, fmt,
             {"Price": f"Consumer price ({moeda})", "LCC": f"Levelized cost ({u})",
              "Diff": f"Difference vs. ICEV ({u})", "DiffPct": "Difference vs. ICEV (%)"})
    st.altair_chart(ul.chart_locale(alt.Chart(t).mark_bar().encode(
        x=alt.X("Vehicle:N", sort=None, title=None),
        y=alt.Y("LCC:Q", title=f"Levelized cost ({u})"),
        tooltip=["Vehicle", alt.Tooltip("LCC:Q", format=ul.d3(classe, fmt))])
        .properties(**chart_props("Levelized life-cycle cost")), fmt),
        use_container_width=False)
    st.caption("Levelized cost = present value of all costs ÷ present value of the kilometres "
               "(as the i3ET, M6 row 204). Multiplying the cost per km by the undiscounted "
               "lifetime km does not give the cost per vehicle.")

# ---------------------------------------------------------------- composição
with tab_b:
    longo = sub.melt(id_vars=["Vehicle", "PVKm"], value_vars=list(CATS), var_name="Cat",
                     value_name="PV")
    longo["Category"] = longo["Cat"].map(CATS)
    longo["Value"] = longo["PV"] * mult / (longo["PVKm"] if por_km else 1.0)
    u = f"{moeda}/km" if por_km else f"{moeda}/vehicle"
    st.altair_chart(ul.chart_locale(alt.Chart(longo).mark_bar().encode(
        x=alt.X("Vehicle:N", sort=None, title=None),
        y=alt.Y("sum(Value):Q", title=f"Levelized cost ({u})"),
        color=alt.Color("Category:N", sort=list(CATS.values()), title=None,
                        legend=alt.Legend(orient="bottom", columns=4, labelLimit=0)),
        order=alt.Order("Cat:N"),
        tooltip=["Vehicle", "Category",
                 alt.Tooltip("Value:Q", format=ul.d3("factor" if por_km else "money", fmt))])
        .properties(**chart_props("Cost breakdown by category")), fmt),
        use_container_width=False)
    piv = longo.pivot_table(index="Vehicle", columns="Category", values="Value",
                            sort=False).reset_index()
    use.show(piv, {k: "factor" if por_km else "money" for k in CATS.values()}, fmt)
    st.caption("Purchase & disposal = price − subsidy + disposal cost (or − resale value). "
               "Financing = present value of the instalments + down payment − price. Carbon = "
               "valued GHG of the whole life (production, replacements, end of life, use).")

# ---------------------------------------------------------------- preço
with tab_p:
    pr = c29.copy()
    pr["Group"] = pr["IDCG"].map(grupos)
    pr["CostUSD"] = pr["CostUSD"] * mult
    piv = pr.pivot_table(index="Vehicle", columns="Group", values="CostUSD", sort=False)
    piv["Total"] = piv.sum(axis=1)
    use.show(piv.reset_index(), {k: "money" for k in piv.columns}, fmt)
    st.caption(f"Price = Σ mass × cost per kg × Brazil/USA factor + battery kWh × cost per kWh "
               f"× factor (M6 rows 153 to 158 and 202). Factor of this category: "
               f"{n(float(c29['PriceFactor'].iloc[0]), 'ratio')}. Cost parameters on T34.")
    with st.expander("Quantities and unit costs"):
        use.show(pr[["Vehicle", "Group", "Quantity", "UnitCostUSD", "PriceFactor", "CostUSD"]],
                 {"Quantity": "mass", "UnitCostUSD": "money", "PriceFactor": "ratio",
                  "CostUSD": "money"}, fmt,
                 {"Quantity": "Quantity (kg or kWh)", "UnitCostUSD": "Unit cost (US$)",
                  "PriceFactor": "Brazil/USA factor", "CostUSD": f"Cost ({moeda})"})

# ---------------------------------------------------------------- fluxo anual
with tab_f:
    veic = st.selectbox("Vehicle", list(sub["Vehicle"]), key="t35_fluxo")
    f = c30[(c30["IDVF"] == fuel) & (c30["Vehicle"] == veic)].sort_values("Year")
    t = f[["Year", "Km", "ResidualUSD", *FLOW]].copy()
    for k in ["ResidualUSD", *FLOW]:
        t[k] = t[k] * mult
    use.show(t, {"Km": "distance", "ResidualUSD": "money", **{k: "money" for k in FLOW}}, fmt,
             {"ResidualUSD": f"Residual value ({moeda})",
              **{k: f"{v} ({moeda})" for k, v in FLOW.items()}}, all_rows=True)
    st.caption("Nominal values of each year (not discounted). Year 0: purchase, down payment "
               "minus price (financing), chargers and the carbon of production. Instalments "
               "in years 1 to the loan term; disposal or resale in the last year.")
    st.download_button("Download cash flow (CSV)", c30.to_csv(index=False),
                       file_name=f"{rid}_cash_flow.csv", mime="text/csv")

# ---------------------------------------------------------------- acumulado
with tab_a:
    cc = ul.cumulative_cost(c30[c30["IDVF"] == fuel], cp.discount)
    cc["CumulativeShown"] = cc["CumulativeUSD"] * mult
    base_ch = alt.Chart(cc).encode(
        x=alt.X("Year:Q", title="Year", axis=alt.Axis(tickMinStep=1, format="d")),
        y=alt.Y("CumulativeShown:Q", title=f"Cumulative discounted cost ({moeda}/vehicle)",
                axis=alt.Axis(format=",.0f")),  # eixo em unidades inteiras
        color=alt.Color("Vehicle:N", title=None,
                        legend=alt.Legend(orient="bottom", columns=6, labelLimit=0)),
        tooltip=["Vehicle", "Year",
                 alt.Tooltip("CumulativeShown:Q", format=ul.d3("money", fmt))])
    st.altair_chart(ul.chart_locale((base_ch.mark_line(strokeDash=[5, 4], strokeWidth=1.5)
                     + base_ch.mark_point(filled=True, size=55))
                    .properties(**chart_props("Cumulative discounted cost per year"))
                    , fmt), use_container_width=False)
    x = pd.DataFrame(ul.payback({v: g for v, g in cc.groupby("Vehicle")}))
    if len(x):
        x["Cheaper after"] = x["LowerAfter"]
        use.show(x[["A", "B", "Year", "Cheaper after"]], {"Year": "generic"}, fmt,
                 {"Year": "Crossing (year)"})
        st.caption("Year (interpolated) in which a powertrain with a higher purchase cost "
                   "becomes cheaper in the cumulative discounted cost.")
    else:
        st.caption("No crossing between the curves over the vehicle life.")

# ---------------------------------------------------------------- base de cálculo
with tab_x:
    st.markdown(
        f"- **Source:** M6 TCO and LCC Module of the i3ET (reference workbook "
        f"LCA_LV_i3ET_20261207, with the author's corrections); run `{rid}`, tables C29 to "
        f"C31.\n"
        f"- **Energy prices:** energy parity at US$ {n(cp.energy_usd_mj, 'factor')}/MJ unless an "
        f"own price "
        f"is set on T34; electricity mixes home, companies and electrostations.\n"
        f"- **Maintenance & repair:** price × maintenance rate of the year (linear up to the "
        f"14th-year value) × repair factor {n(cp.repair, 'ratio')}.\n"
        f"- **Carbon:** US$ {n(cp.carbon_usd_t, 'money')}/t CO₂e on the GHG of the whole life; "
        f"{MOMENTO[cp.timing == 'AtPurchase']}.\n"
        f"- **Abatement cost:** T45. Divergences from the workbook: docs/05h.")
    st.download_button("Download results (CSV)", c31.to_csv(index=False),
                       file_name=f"{rid}_life_cycle_cost.csv", mime="text/csv")

navigation.link("T34")
navigation.link("T45")
