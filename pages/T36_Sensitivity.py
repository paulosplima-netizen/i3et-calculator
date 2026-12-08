"""T36 · Sensitivity — how the results respond to the parameters (E1, docs/23).

Each point is a complete run of the calculator (mass, sizing, energy, use and cost) with the
parameters changed against a frozen base run. The points run in a temporary copy of the
project; only the summary is kept (C36), so a point is never calculated twice.

Views: tornado (P30 min./max.), one at a time ±x% (with elasticity), combined scenarios (the
ten of the workbook's R12 plus the user's own) and a sweep of one parameter.
"""

from __future__ import annotations

import io
import json
from datetime import datetime

import altair as alt
import pandas as pd
import streamlit as st

from core import formatting as fm
from core import sensitivity as se
from ui import flow, use
from ui import lcc as ul

# ------------------------------------------------------------------ BLOCO T36-1 constantes
SAIDAS = {"GHGgkm": ("Cradle-to-grave GHG", "g CO₂e/km", "ratio"),
          "LCCUSDkm": ("Levelized cost", "US$/km", "factor"),
          "CradleToGateKg": ("Cradle-to-gate GHG", "kg CO₂e/vehicle", "ghg"),
          "MassKg": ("Vehicle mass", "kg", "mass"),
          "AbatementUSDt": ("Abatement cost", "US$/t CO₂e", "money")}
MASS_NAME = "Vehicle mass (all cases)"


def chart_props(title: str) -> dict:
    # área do gráfico em 16:9, legenda embaixo numa linha (preferência do autor)
    return dict(width=720, height=405, title=title,
                padding={"left": 80, "top": 10, "right": 10, "bottom": 10},
                autosize=alt.AutoSizeParams(type="pad"))


def legenda(n: int = 6) -> alt.Legend:
    return alt.Legend(orient="bottom", columns=n, labelLimit=0, title=None)


def com_efeito(valor, base=1.0) -> bool:
    """Variação diferente de zero (tolerância relativa, ruído de ponto flutuante fora)."""
    return pd.notna(valor) and abs(valor) > 1e-9 * max(1.0, abs(base or 0.0))


def sem_efeito_txt(nomes: list[str], onde: str) -> None:
    if nomes:
        st.caption(f"No effect on {onde}: " + ", ".join(nomes) + ".")


def xlsx(frames: dict[str, pd.DataFrame]) -> bytes:
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as w:
        for nome, df in frames.items():
            df.to_excel(w, sheet_name=nome[:31], index=False)
    return buf.getvalue()


def downloads(nome: str, df: pd.DataFrame, key: str) -> None:
    a, b = st.columns(2)
    a.download_button("Download (CSV)", df.to_csv(index=False), file_name=f"{nome}.csv",
                      mime="text/csv", key=f"{key}_csv")
    b.download_button("Download (Excel)", xlsx({nome: df}), file_name=f"{nome}.xlsx",
                      key=f"{key}_xlsx")


# ------------------------------------------------------------------ BLOCO T36-2 rodada base
ctx = flow.begin("Sensitivity")
with flow.connect(ctx.path) as conn:
    sel = ul.pick_b6_run(conn, key="t36_run")
    if sel is None:
        st.stop()
    ida, rid = sel
    fmt = flow.display_format(conn)
    snap = json.loads(conn.execute("SELECT InputSnapshot FROM D09_Run WHERE RunID = ?",
                                   (rid,)).fetchone()[0])
    casos = use.cases(conn, ida)
    casos["Vehicle"] = casos["CaseKey"] + "-" + casos["Powertrain"]
    veic = dict(zip(casos["IDCase"], casos["Vehicle"]))
    nomes_comb = use.fuel_names(conn, rid)
    p30 = pd.read_sql_query("SELECT IDCP, DsCP, utCP, IsCalculated, MinValue, MostFrequent, "
                            "MaxValue FROM P30_ControlParam", conn).set_index("IDCP")
    padrao = pd.read_sql_query("SELECT * FROM P79_SensitivityDefault ORDER BY SeqSD", conn)
    p77 = pd.read_sql_query("SELECT * FROM P77_SensitivityScenario ORDER BY SeqSS", conn)
    p78 = pd.read_sql_query("SELECT * FROM P78_SensitivityScenarioValue", conn)
    d23 = pd.read_sql_query("SELECT * FROM D23_UserScenario WHERE IDA = ? ORDER BY IDUS",
                            conn, params=(ida,))
    d24 = pd.read_sql_query("SELECT v.* FROM D24_UserScenarioValue v JOIN D23_UserScenario u "
                            "ON u.IDUS = v.IDUS WHERE u.IDA = ?", conn, params=(ida,))
    combs = [r[0] for r in conn.execute("SELECT DISTINCT IDVF FROM C31_LifeCycleCost "
                                        "WHERE RunID = ? ORDER BY IsAnalysisFuel DESC", (rid,))]
    st.caption(flow.summary_phrase(conn, ida))
    rotulo_base = flow.run_format(conn, ida)(rid)


def nome(idcp: str) -> str:
    if idcp == se.MASS:
        return MASS_NAME
    return f"{p30.at[idcp, 'DsCP']} ({idcp})" if idcp in p30.index else idcp


def faixa(idcp: str) -> tuple[float | None, float | None]:
    if idcp == se.MASS:
        return 0.9, 1.1
    if idcp not in p30.index:
        return None, None
    lo, hi = p30.at[idcp, "MinValue"], p30.at[idcp, "MaxValue"]
    return (None if pd.isna(lo) else float(lo)), (None if pd.isna(hi) else float(hi))


#: parâmetros que podem ser variados: não calculados com valor no instantâneo, mais o fator
#: de utilização (pelo valor informado) e a massa
#: (e os do conjunto padrão, conferidos no cálculo: docs/23, seção 8.3)
livres = list(dict.fromkeys(
    [i for i in p30.index if (not p30.at[i, "IsCalculated"] or i == se.UF)
     and isinstance(se.base_value(snap, i), (int, float))]
    + [i for i in padrao["IDCP"] if i == se.MASS
       or isinstance(se.base_value(snap, i), (int, float))]))
com_faixa = [i for i in livres if None not in faixa(i)]

# ------------------------------------------------------------------ BLOCO T36-3 configuração
a, b, c = st.columns([2, 2, 2])
fuel = a.selectbox("Fuel / electricity scenario", combs,
                   format_func=lambda k: nomes_comb.get(k, k), key="t36_fuel")
saida = b.selectbox("Output", list(SAIDAS), format_func=lambda k: SAIDAS[k][0],
                    key="t36_out")
conjunto = c.radio("Parameters", ["Default (R10 + cost)", "Free choice"], horizontal=True,
                   key="t36_set")
titulo, un, classe = SAIDAS[saida]
if conjunto == "Free choice":
    ids = st.multiselect("Parameters to vary", livres,
                         default=[i for i in padrao["IDCP"] if i in livres],
                         format_func=nome, key="t36_ids")
else:
    ids = [i for i in padrao["IDCP"] if i in livres]
if not ids:
    st.info("Choose at least one parameter.")
    st.stop()
st.caption(f"Base run {rotulo_base}"
           + ("" if rotulo_base.endswith(rid) else f" (`{rid}`)")
           + ". Each point is a complete run (mass, sizing, energy, use, cost) with the "
             "parameter changed; the result of a point is kept and not calculated again. "
             "About 1 s per point.")


def calcular(points: list[se.Point], key: str) -> list[dict] | None:
    """Os pontos já calculados aparecem direto; os que faltam esperam o botão."""
    with flow.connect(ctx.path) as conn:
        falta = se.missing(conn, rid, points)
        if falta and not ctx.can_edit:
            st.info(f"{falta} point(s) not calculated yet; this project is read-only.")
            return None
        if falta and not st.button(f"Calculate {falta} point(s)", key=key, type="primary"):
            return None
        barra = st.progress(0.0, text="Running…") if falta else None

        def prog(i, n):
            barra.progress(i / max(n, 1), text=f"Point {i + 1} of {n}")
        linhas = se.compute(conn, rid, points, progress=prog if falta else None)
        if barra:
            barra.empty()
    return [x for x in linhas if x["IDVF"] == fuel]


def com_veiculo(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["Vehicle"] = df["IDCase"].map(veic)
    return df


tab_t, tab_p, tab_s, tab_v, tab_x = st.tabs(
    ["Tornado", "One at a time (±x%)", "Scenarios", "Sweep", "Calculation basis"])

# ------------------------------------------------------------------ BLOCO T36-4 tornado
with tab_t:
    tid = [i for i in ids if i in com_faixa]
    sem = [i for i in ids if i not in com_faixa]
    if sem:
        st.caption("Without a min./max. range in P30 (only in ±x%): "
                   + ", ".join(nome(i) for i in sem))
    ed = pd.DataFrame([dict(IDCP=i, Parameter=nome(i), Low=faixa(i)[0],
                            Base=se.base_value(snap, i), High=faixa(i)[1]) for i in tid])
    with st.expander("Ranges (edit for this study; P30 does not change)"):
        ed = st.data_editor(ed, disabled=["IDCP", "Parameter", "Base"], hide_index=True,
                            key=f"t36_rng_{conjunto}", use_container_width=True)
    pts = se.tornado_points(snap, {r.IDCP: (float(r.Low), float(r.High))
                                   for r in ed.itertuples() if pd.notna(r.Low)
                                   and pd.notna(r.High)})
    linhas = calcular(pts, "t36_go_t") if pts else None
    if linhas:
        d = com_veiculo(pd.DataFrame(se.deltas(linhas, saida)))
        v = st.selectbox("Vehicle", list(veic.values()), key="t36_tv")
        dv = d[d["Vehicle"] == v].sort_values("Spread", ascending=False)
        dv["Parameter"] = dv["Label"].map(nome)
        # só os parâmetros com efeito nesta saída e neste veículo; os demais numa linha
        efeito = [com_efeito(r.Spread, r.Base) for r in dv.itertuples()]
        nulos = list(dv.loc[[not e for e in efeito], "Parameter"])
        dv = dv[efeito]
        longo = dv.melt(id_vars=["Parameter", "Spread"], value_vars=["lowDelta", "highDelta"],
                        var_name="Level", value_name="Delta")
        longo["Level"] = longo["Level"].map({"lowDelta": "Low value",
                                             "highDelta": "High value"})
        ordem = list(dv["Parameter"])
        st.altair_chart(ul.chart_locale(alt.Chart(longo).mark_bar(size=26).encode(
            y=alt.Y("Parameter:N", sort=ordem, title=None, axis=alt.Axis(labelLimit=320)),
            x=alt.X("Delta:Q", title=f"Change in {titulo} ({un})"),
            color=alt.Color("Level:N", sort=["Low value", "High value"], legend=legenda(2)),
            tooltip=["Parameter", "Level", alt.Tooltip("Delta:Q", format=ul.d3(classe, fmt))])
            .properties(**chart_props(f"{titulo} — {v} (base "
                                      f"{fm.fmt(float(dv['Base'].iloc[0]), classe, fmt)} {un})"
                                      if len(dv) else titulo)), fmt),
            use_container_width=False)
        sem_efeito_txt(nulos, f"the {titulo.lower().replace('ghg', 'GHG')} of {v}")
        tab = d.pivot_table(index="Label", columns="Vehicle", values="Spread",
                            sort=False).reset_index()
        tab.insert(0, "Parameter", tab.pop("Label").map(nome))
        vs = list(veic.values())
        algum = tab[vs].apply(lambda r: any(com_efeito(x) for x in r), axis=1)
        st.markdown(f"**Range of the change ({un}) by vehicle**")
        use.show(tab[algum], {k: classe for k in vs}, fmt)
        sem_efeito_txt(list(tab.loc[~algum, "Parameter"]), "this output for any vehicle")
        exp = d.assign(Parameter=d["Label"].map(nome))[
            ["Parameter", "Vehicle", "lowInput", "highInput", "Base", "low", "high",
             "lowDelta", "highDelta", "Spread"]]
        downloads(f"{rid}_tornado_{saida}_{fuel}", exp, "t36_dt")

# ------------------------------------------------------------------ BLOCO T36-5 ±x%
with tab_p:
    pct = st.number_input("Change (±%)", 1.0, 50.0, 10.0, 1.0, key="t36_pct") / 100.0
    pts = se.percent_points(snap, ids, pct)
    linhas = calcular(pts, "t36_go_p")
    if linhas:
        d = com_veiculo(pd.DataFrame(se.deltas(linhas, saida)))
        d["Parameter"] = d["Label"].map(nome)
        d["InBase"] = d["Label"].map(lambda i: se.base_value(snap, i))
        for lv in ("low", "high"):
            d[lv + "Elast"] = [se.elasticity(r.Base, getattr(r, lv), r.InBase,
                                             getattr(r, lv + "Input"))
                               for r in d.itertuples()]
        d["Elasticity"] = d[["lowElast", "highElast"]].mean(axis=1)
        d["AbsElasticity"] = d["Elasticity"].abs()
        # parâmetros sem efeito em nenhum veículo saem do gráfico e da tabela
        com = d.groupby("Parameter", sort=False)["Elasticity"].apply(
            lambda x: any(com_efeito(v) for v in x))
        nulos_p = list(com.index[~com])
        d_todos, d = d, d[d["Parameter"].isin(com.index[com])]
        st.altair_chart(ul.chart_locale(alt.Chart(d).mark_bar().encode(
            y=alt.Y("Parameter:N", title=None, axis=alt.Axis(labelLimit=320),
                    sort=alt.EncodingSortField("AbsElasticity", op="max", order="descending")),
            x=alt.X("Elasticity:Q", title="Elasticity (Δ% output ÷ Δ% parameter)"),
            yOffset="Vehicle:N",
            color=alt.Color("Vehicle:N", sort=list(veic.values()), legend=legenda()),
            tooltip=["Parameter", "Vehicle", alt.Tooltip("Elasticity:Q", format=".3f")])
            .properties(**chart_props(f"Elasticity of {titulo} (±{pct:.0%})")), fmt),
            use_container_width=False)
        t = d.pivot_table(index="Parameter", columns="Vehicle", values="Elasticity",
                          sort=False).reset_index()
        use.show(t, {k: "ratio" for k in veic.values()}, fmt)
        sem_efeito_txt(nulos_p, "this output for any vehicle")
        st.caption("Elasticity compares parameters of different units: 0.5 means the output "
                   "changes 0.5% for each 1% of the parameter (mean of −x% and +x%). Shares "
                   "and efficiencies are cut at 1 (an efficiency of 0.97 + 10% stays 1.0).")
        exp = d_todos[["Parameter", "Vehicle", "InBase", "lowInput", "highInput", "Base",
                       "low", "high", "lowDelta", "highDelta", "Elasticity"]]
        downloads(f"{rid}_percent_{saida}_{fuel}", exp, "t36_dp")

# ------------------------------------------------------------------ BLOCO T36-6 cenários
with tab_s:
    cen = {r.IDSS: (r.DsSS, [(v.IDCP, float(v.Value), v.Mode)
                             for v in p78[p78["IDSS"] == r.IDSS].itertuples()])
           for r in p77.itertuples()}
    for r in d23.itertuples():
        cen[r.IDUS] = (f"{r.DsUS} (user)", [(v.IDCP, float(v.Value), v.Mode)
                                           for v in d24[d24["IDUS"] == r.IDUS].itertuples()])
    escolha = st.multiselect("Scenarios", list(cen), default=list(cen),
                             format_func=lambda k: f"{k} · {cen[k][0]}", key="t36_cen")
    pts = [se.Point("Scenario", k, "scenario", se.scenario_changes(snap, cen[k][1]))
           for k in escolha]
    linhas = calcular(pts, "t36_go_s") if pts else None
    if linhas:
        d = com_veiculo(pd.DataFrame(linhas))
        d["Scenario"] = d["Label"].where(d["Method"] != "Base", "Base run")
        st.altair_chart(ul.chart_locale(alt.Chart(d).mark_bar().encode(
            x=alt.X("Scenario:N", sort=["Base run", *escolha], title=None),
            y=alt.Y(f"{saida}:Q", title=f"{titulo} ({un})"),
            xOffset=alt.XOffset("Vehicle:N", sort=list(veic.values())),
            color=alt.Color("Vehicle:N", sort=list(veic.values()), legend=legenda()),
            tooltip=["Scenario", "Vehicle",
                     alt.Tooltip(f"{saida}:Q", format=ul.d3(classe, fmt))])
            .properties(**chart_props(f"{titulo} by scenario")), fmt),
            use_container_width=False)
        t = d.pivot_table(index="Scenario", columns="Vehicle", values=saida,
                          sort=False).reset_index()
        w = se.winners([dict(x, Label=x["Label"] if x["Method"] != "Base" else "Base run")
                        for x in linhas], saida)
        t["Lowest"] = t["Scenario"].map(lambda s: veic.get(w.get(s)))
        use.show(t, {k: classe for k in veic.values()}, fmt, all_rows=True)
        st.caption("Lowest = the vehicle with the lowest value of the output in the scenario. "
                   "R12 scenarios: F favourable, N nominal, U unfavourable; C combustion, "
                   "E electric. Their values (workbook Monte Carlo Model Z:AI) enter as ratios "
                   "to the nominal applied on the base run; the utility factor as an absolute "
                   "value.")
        downloads(f"{rid}_scenarios_{saida}_{fuel}", t, "t36_ds")
    with st.expander("Scenario contents"):
        lin = [dict(Scenario=k, Parameter=nome(i), Mode=m, Value=v,
                    Applied=dict(se.scenario_changes(snap, [(i, v, m)])).get(i))
               for k, (_d, vals) in cen.items() for i, v, m in vals]
        use.show(pd.DataFrame(lin), {"Value": "ratio", "Applied": "ratio"}, fmt)
    with st.expander("New combined scenario", expanded=False):
        if not ctx.can_edit:
            st.info("This project is read-only.")
        else:
            nm = st.text_input("Name", key="t36_nsn")
            base_ed = pd.DataFrame(dict(Parameter=pd.Series(dtype="str"),
                                        Mode=pd.Series(dtype="str"),
                                        Value=pd.Series(dtype="float")))
            ed = st.data_editor(base_ed, num_rows="dynamic", key="t36_nsv",
                                use_container_width=True, column_config={
                                    "Parameter": st.column_config.SelectboxColumn(
                                        options=livres, required=True),
                                    "Mode": st.column_config.SelectboxColumn(
                                        options=["Ratio", "Absolute"], required=True,
                                        default="Ratio"),
                                    "Value": st.column_config.NumberColumn(required=True)})
            st.caption("Ratio multiplies the value of the base run (1.1 = +10%); Absolute "
                       "replaces it. Vehicle mass is always a ratio.")
            if st.button("Save scenario", key="t36_save"):
                ok = ed.dropna()
                if not nm.strip() or ok.empty:
                    st.warning("Give a name and at least one parameter.")
                else:
                    with flow.connect(ctx.path) as conn:
                        n = conn.execute("SELECT COUNT(*) FROM D23_UserScenario").fetchone()[0]
                        idus = f"US-{n + 1}"
                        while conn.execute("SELECT 1 FROM D23_UserScenario WHERE IDUS = ?",
                                           (idus,)).fetchone():
                            n += 1
                            idus = f"US-{n + 1}"
                        conn.execute("INSERT INTO D23_UserScenario (IDUS, IDA, DsUS, "
                                     "CreatedAt) VALUES (?,?,?,?)",
                                     (idus, ida, nm.strip(),
                                      datetime.now().isoformat(timespec="seconds")))
                        conn.executemany(
                            "INSERT OR REPLACE INTO D24_UserScenarioValue (IDUS, IDCP, Value, "
                            "Mode) VALUES (?,?,?,?)",
                            [(idus, r.Parameter, float(r.Value),
                              "Ratio" if r.Parameter == se.MASS else r.Mode)
                             for r in ok.itertuples()])
                    st.rerun()
        if len(d23) and ctx.can_edit:
            apagar = st.selectbox("Delete a user scenario", [None, *d23["IDUS"]],
                                  format_func=lambda k: "—" if k is None else
                                  f"{k} · {cen[k][0]}", key="t36_del")
            if apagar and st.button("Delete", key="t36_delb"):
                with flow.connect(ctx.path) as conn:
                    conn.execute("DELETE FROM D24_UserScenarioValue WHERE IDUS = ?", (apagar,))
                    conn.execute("DELETE FROM D23_UserScenario WHERE IDUS = ?", (apagar,))
                st.rerun()

# ------------------------------------------------------------------ BLOCO T36-7 varredura
with tab_v:
    a, b, c, e = st.columns([3, 1.3, 1.3, 1])
    par = a.selectbox("Parameter", ids, format_func=nome, key="t36_sp")
    lo0, hi0 = faixa(par)
    bv = se.base_value(snap, par)
    lo = b.number_input("From", value=float(lo0 if lo0 is not None else bv * 0.8),
                        format="%.6g", key=f"t36_slo_{par}")
    hi = c.number_input("To", value=float(hi0 if hi0 is not None else bv * 1.2),
                        format="%.6g", key=f"t36_shi_{par}")
    npt = e.number_input("Points", 5, 10, 6, key="t36_sn")
    linhas = calcular(se.sweep_points(par, lo, hi, int(npt)), "t36_go_v") if hi > lo else None
    if hi <= lo:
        st.warning("'To' must be greater than 'From'.")
    if linhas:
        d = com_veiculo(pd.DataFrame([x for x in linhas if x["Method"] == "Sweep"]))
        d = d.sort_values("Value")
        base_ch = alt.Chart(d).encode(
            x=alt.X("Value:Q", title=nome(par)),
            y=alt.Y(f"{saida}:Q", title=f"{titulo} ({un})", scale=alt.Scale(zero=False)),
            color=alt.Color("Vehicle:N", sort=list(veic.values()), legend=legenda()),
            tooltip=["Vehicle", alt.Tooltip("Value:Q", format=".4~g"),
                     alt.Tooltip(f"{saida}:Q", format=ul.d3(classe, fmt))])
        regra = alt.Chart(pd.DataFrame(dict(x=[bv]))).mark_rule(strokeDash=[3, 3],
                                                              color="gray").encode(x="x:Q")
        st.altair_chart(ul.chart_locale(
            (base_ch.mark_line(strokeDash=[5, 4], strokeWidth=1.5)
             + base_ch.mark_point(filled=True, size=55) + regra)
            .properties(**chart_props(f"{titulo} along {par}")), fmt),
            use_container_width=False)
        st.caption("Dashed vertical line: value of the base run.")
        x = se.crossings({k: list(zip(g["Value"], g[saida])) for k, g in d.groupby("IDCase")})
        if x:
            cx = pd.DataFrame(x)
            cx["A"], cx["B"] = cx["A"].map(veic), cx["B"].map(veic)
            cx["Lower above"] = cx["LowerAfter"].map(veic)
            use.show(cx[["A", "B", "X", "Lower above"]], {"X": "ratio"}, fmt,
                     {"X": f"Crossing ({par})"})
            st.caption("Value of the parameter (linear interpolation between sweep points) "
                       "at which two vehicles have the same output; 'Lower above' is the one "
                       "lower beyond it.")
        else:
            st.caption("No crossing between the vehicles in this range.")
        t = d.pivot_table(index="Value", columns="Vehicle", values=saida,
                          sort=False).reset_index()
        downloads(f"{rid}_sweep_{par}_{saida}_{fuel}", t, "t36_dv")

# ------------------------------------------------------------------ BLOCO T36-8 base
with tab_x:
    st.markdown(
        f"- **Base run:** `{rid}` (frozen). Each point copies its input snapshot, changes the "
        f"parameters and recomputes the derived ones as an edit on T04 would (e.g. the HEV and "
        f"PHEV efficiencies from the LPS factors).\n"
        f"- **Utility factor (X30):** it is calculated, so it is varied as an entered value "
        f"(UF_METHOD = Entered), as on T28.\n"
        f"- **Vehicle mass:** a factor on the mass of each case in the base run, entered as the "
        f"manual mass adjustment of T38; the calibration splits it between body and chassis, "
        f"and the battery and motor are sized again for the heavier vehicle.\n"
        f"- **Battery lifespan (X75):** as in the i3ET, it changes only the cost of the battery "
        f"replacement (M6). The GHG of the replacement uses the maintenance interval of the "
        f"traction battery (T16).\n"
        f"- **Default set:** the parameters of the workbook's R10 sheet plus the cost ones "
        f"(table P79). Free choice: any parameter that is not calculated.\n"
        f"- **Domain:** shares and efficiencies are cut at [0, 1]; other values at ≥ 0.\n"
        f"- **Storage:** the points run in a temporary copy of the project; only the summary "
        f"by point, case and fuel stays in the project (C36). The workbook's R10 and R12 "
        f"numbers are pasted from an older version and are not used for comparison "
        f"(docs/23).")
