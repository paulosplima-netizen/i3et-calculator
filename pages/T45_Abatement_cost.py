"""T45 · Abatement cost — cost of each tonne of CO₂e avoided against a comparator (M6, B6).

abatement = −(levelized cost of the alternative − of the comparator) × 10⁶ ÷ (g CO₂e/km of
the alternative − of the comparator), as the i3ET (M6 row 216). By default the valued carbon
is left out of the costs (otherwise it would be counted twice); the value with carbon is
shown alongside. Reads C31 of a frozen run.
"""

from __future__ import annotations

import altair as alt
import pandas as pd
import streamlit as st

from core import formatting as fm
from core import lcc
from ui import flow, navigation, use
from ui import lcc as ul

FLAGS = {"EmitsMore": "emits more than the comparator: not applicable",
         "DoubleGain": "cheaper and cleaner (double gain)",
         "Unstable": f"Δ GHG below {lcc.UNSTABLE_GKM:g} g/km: unstable",
         "Ok": "", "Base": "comparator"}

ctx = flow.begin("Abatement cost")
with flow.connect(ctx.path) as conn:
    sel = ul.pick_b6_run(conn, key="t45_run")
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
    st.caption(flow.summary_phrase(conn, ida))

cenarios = list(dict.fromkeys(c31["IDVF"]))
analise = c31.loc[c31["IsAnalysisFuel"] == 1, "IDVF"]
f0 = cenarios.index(analise.iloc[0]) if len(analise) else 0
veics = list(dict.fromkeys(c31.sort_values("IDCase")["Vehicle"]))
icev = next((v for v in veics if v.endswith("-ICEV")), veics[0])

st.markdown("**Comparator**")
a, b = st.columns(2)
base_v = a.selectbox("Vehicle", veics, index=veics.index(icev), key="t45_bv")
base_f = b.selectbox("Fuel", cenarios, index=f0, format_func=lambda k: nomes.get(k, k),
                     key="t45_bf")
st.markdown("**Alternatives**")
a, b, c = st.columns([2, 2, 1.4])
alt_f = a.selectbox("Fuel of the alternatives", cenarios, index=f0,
                    format_func=lambda k: nomes.get(k, k), key="t45_af")
carbono = b.toggle("Include the valued carbon in the costs", value=False,
                   help="Off (default): the cost difference leaves out the carbon cost, which "
                        "would otherwise count the avoided emissions twice. On: the i3ET "
                        "definition (M6 row 216).")
with c:
    moeda, mult = ul.currency(cp, "t45_moeda", fmt)

base = c31[(c31["Vehicle"] == base_v) & (c31["IDVF"] == base_f)].iloc[0].to_dict()
linhas = []
for r in c31[c31["IDVF"] == alt_f].sort_values("IDCase").to_dict("records"):
    if r["Vehicle"] == base_v and alt_f == base_f:
        continue
    v = lcc.abatement(r, base, with_carbon=carbono)
    linhas.append(dict(Vehicle=r["Vehicle"],
                       dCost=(lcc.cost_km(r, carbono) - lcc.cost_km(base, carbono)) * mult,
                       dGHG=r["GHGgkm"] - base["GHGgkm"],
                       Abatement=None if v is None else v * mult,
                       Flag=FLAGS[lcc.abatement_flag(r, base, with_carbon=carbono)]))
t = pd.DataFrame(linhas)
st.caption(f"Comparator {base_v} with {nomes.get(base_f, base_f)}: levelized cost "
           f"{fm.fmt(base['LCCUSDkm'] * mult, 'factor', fmt)} {moeda}/km, cradle to grave "
           f"{fm.fmt(base['GHGgkm'], 'ratio', fmt)} g CO₂e/km.")
if not len(t):
    st.info("Choose a different comparator or fuel: there is nothing to compare.")
    st.stop()
use.show(t, {"dCost": "factor", "dGHG": "ratio", "Abatement": "money"}, fmt,
         {"dCost": f"Δ cost ({moeda}/km)", "dGHG": "Δ GHG (g CO₂e/km)",
          "Abatement": f"Abatement cost ({moeda}/t CO₂e)", "Flag": "Note"})

# curva de custo marginal de abatimento: largura = redução (g/km), altura = custo por t
ok = t[(t["dGHG"] < 0) & t["Abatement"].notna()].sort_values("Abatement").copy()
if len(ok):
    ok["Reduction"] = -ok["dGHG"]
    ok["x1"] = ok["Reduction"].cumsum()
    ok["x0"] = ok["x1"] - ok["Reduction"]
    st.altair_chart(ul.chart_locale(alt.Chart(ok).mark_rect(stroke="white").encode(
        x=alt.X("x0:Q", title="Emission reduction against the comparator (g CO₂e/km)"),
        x2="x1:Q", y=alt.Y("Abatement:Q", title=f"Abatement cost ({moeda}/t CO₂e)"),
        y2=alt.datum(0),
        color=alt.Color("Vehicle:N", title=None, sort=list(ok["Vehicle"]),
                        legend=alt.Legend(orient="bottom", columns=6, labelLimit=0)),
        tooltip=["Vehicle", alt.Tooltip("Reduction:Q", format=ul.d3("ratio", fmt)),
                 alt.Tooltip("Abatement:Q", format=ul.d3("money", fmt))])
        .properties(width=720, height=405, title="Marginal abatement cost curve",
                    padding={"left": 80, "top": 10, "right": 10, "bottom": 10},
                    autosize=alt.AutoSizeParams(type="pad")), fmt),
        use_container_width=False)
    st.caption("Each bar is an alternative: width = g CO₂e/km avoided against the "
               "comparator, height = cost of each tonne avoided, cheapest first. The "
               "alternatives are not additive: each one replaces the comparator.")
st.caption("Small differences in emissions make the abatement cost very large and sensitive "
           "(with ethanol E100 the ICEV already emits little). Compare with the ICEV on "
           "gasoline to see the cost of each alternative against the fossil vehicle. "
           "Corrective maintenance emissions (T34) also change the denominator.")
navigation.link("T35")
navigation.link("T34")
