"""T32 · Lightweighting — replacing mild steel of body and chassis by lighter materials (M5).

The scenario is set per analysis (decision 2 of the author, 07/12/2026): the switch is the
analysis' LightweightingOn (parameter X130) and the shares, substitution ratios and costs are
parameters of P30, also editable on T04. With lightweighting on, the run lightens the vehicle
before its totals and the equalization resizes motor, generator and battery, as the
workbook's circular equalization does (rules I79 to I84). Results of a run are in C28; the
before/after view compares two runs of the same analysis; the sweep re-runs the analysis at
several steel shares (as the workbook's R11) without saving.
"""

from __future__ import annotations

import json

import pandas as pd
import streamlit as st

from core import control_params as cp
from core import lw_sweep
from ui import flow, navigation, use

SUBS = [("HSLA", "HSLA steel", "X132", "X139", "X123"),
        ("4a", "Aluminium sheet", "X133", "X140", "X124"),
        ("4b", "Aluminium extrusion", "X134", "X141", "X125"),
        ("12", "CFRP", "X135", "X142", "X126"),
        ("14", "GFRP", "X136", "X143", "X127"),
        ("8", "Magnesium", "X137", "X144", "X128")]

ctx = flow.begin("Lightweighting", edit=True)
with flow.connect(ctx.path) as conn:
    ida = flow.pick_analysis(conn)
    if ida is None:
        st.stop()
    prof = conn.execute("SELECT ParamProfile FROM D06_Analysis WHERE IDA = ?",
                        (ida,)).fetchone()[0]
    eff = cp.effective_values(conn, ida, prof)
    fmt = flow.display_format(conn)
    runs = [r["RunID"] for r in flow.runs(conn, ida) if r["Status"] == "Calculated"]
    casos = use.cases(conn, ida)
    # situação da redução em cada rodada (a que ficou congelada no instantâneo)
    leve = {}
    for rid_ in runs:
        cpv = json.loads(conn.execute("SELECT InputSnapshot FROM D09_Run WHERE RunID = ?",
                                      (rid_,)).fetchone()[0])["control_params"].get("X130")
        leve[rid_] = bool(cpv) and str(cpv[1]).lower() == "yes"
    nome_run = flow.run_format(conn, ida)


def rotulo(rid_: str) -> str:
    return f"{nome_run(rid_)} · lightweighting {'on' if leve.get(rid_) else 'off'}"


ligado = eff["X130"].text == "Yes"
tab_s, tab_r, tab_c, tab_w = st.tabs(["Scenario", "Material balance", "Before and after",
                                      "Steel replacement sweep"])

# ---------------------------------------------------------------- cenário
with tab_s:
    a, b = st.columns([1, 3])
    novo = a.toggle("Lightweighting on", value=ligado, disabled=not ctx.can_edit,
                    help="Parameter X130, the analysis' LightweightingOn (also on T03 and "
                         "T04). The next run freezes the new value.")
    if ctx.can_edit and novo != ligado:
        with flow.connect(ctx.path) as conn:
            cp.set_config(conn, ida, "X130", "Yes" if novo else "No", source="User, T32")
        st.rerun()
    b.caption("Part of the mild steel of body and chassis (groups A and B) is replaced. "
              "Each substitute takes a share of that steel and enters with steel × share × MSR "
              "(kg of material per kg of steel removed).")
    tab = pd.DataFrame([dict(Code=k, Substitute=nome, Share=float(eff[s].value or 0.0),
                             MSR=float(eff[m].value or 0.0), Cost=float(eff[c].value or 0.0))
                        for k, nome, s, m, c in SUBS])
    edit = st.data_editor(
        tab, hide_index=True, use_container_width=True, disabled=["Code", "Substitute"]
        if ctx.can_edit else True, key=f"t32_ed_{ida}",
        column_config={"Share": st.column_config.NumberColumn(
            "Steel share replaced", min_value=0.0, max_value=1.0, step=0.0001, format="%.4f"),
            "MSR": st.column_config.NumberColumn("MSR (kg/kg steel)", min_value=0.0,
                                                 step=0.001, format="%.3f"),
            "Cost": st.column_config.NumberColumn("Cost (US$/kg)", min_value=0.0,
                                                  step=0.0001, format="%.4f")})
    total = float(edit["Share"].sum())
    st.metric("Steel replaced (X131)", f"{total:.1%}")
    if total > 1 + 1e-12:
        st.error("The shares add up to more than 100% of the steel (rule I79).")
    mudou = not edit[["Share", "MSR", "Cost"]].equals(tab[["Share", "MSR", "Cost"]])
    if ctx.can_edit and mudou and total <= 1 + 1e-12 and st.button("Save scenario",
                                                                    type="primary"):
        mudancas = [(idcp, float(v)) for (_k, _n, s, m, c), row in zip(SUBS, edit.itertuples())
                    for idcp, v in ((s, row.Share), (m, row.MSR), (c, row.Cost))
                    if abs(float(v) - float(eff[idcp].value or 0.0)) > 1e-15]
        # os teores que diminuem primeiro: a soma nunca passa de 100% no meio da gravação
        mudancas.sort(key=lambda x: x[1] - float(eff[x[0]].value or 0.0))
        with flow.connect(ctx.path) as conn:
            for idcp, v in mudancas:
                cp.set_value(conn, ida, idcp, prof, value=v, source="User, T32")
            conn.commit()
        st.rerun()
    st.caption(f"Workbook default: aluminium sheet 1/3 and extrusion 1/6 of the steel (50% in "
               f"all). HSLA factor = mild steel × LW_HSLA_EFR ({eff['LW_HSLA_EFR'].value:g}). "
               "Library and sources on T33. Freeze and run on T41 or T03.")
    if not ligado:
        st.info("Lightweighting is off in this analysis: the run uses the original vehicle.")

# ---------------------------------------------------------------- balanço por material
c28 = pd.DataFrame()
if runs:
    with tab_r:
        rid = st.selectbox("Run", runs, index=len(runs) - 1, key="t32_run", format_func=rotulo)
        with flow.connect(ctx.path) as conn:
            c28 = pd.read_sql_query("SELECT * FROM C28_LightweightingEffect WHERE RunID = ?",
                                    conn, params=(rid,))
        if not len(c28):
            st.info("This run was calculated with lightweighting off. Turn it on, then "
                    "freeze and run again.")
        else:
            c28 = c28.merge(casos, on="IDCase")
            resumo = (c28.assign(dG=c28["ReducedGHGKg"] - c28["OriginalGHGKg"],
                                 dC=c28["ReducedCostUSD"].fillna(0)
                                 - c28["OriginalCostUSD"].fillna(0))
                      .groupby(["CaseKey", "Powertrain"], as_index=False)
                      .agg(OriginalKg=("OriginalKg", "sum"), ReducedKg=("ReducedKg", "sum"),
                           DeltaGHG=("dG", "sum"), DeltaCost=("dC", "sum")))
            resumo["DeltaKg"] = resumo["ReducedKg"] - resumo["OriginalKg"]
            use.show(resumo[["CaseKey", "Powertrain", "OriginalKg", "ReducedKg", "DeltaKg",
                             "DeltaGHG", "DeltaCost"]],
                     {"OriginalKg": "mass", "ReducedKg": "mass", "DeltaKg": "mass",
                      "DeltaGHG": "ghg", "DeltaCost": "integer"}, fmt,
                     {"OriginalKg": "Body + chassis before (kg)",
                      "ReducedKg": "Body + chassis after (kg)", "DeltaKg": "Δ mass (kg)",
                      "DeltaGHG": "Δ material GHG (kg CO₂e)",
                      "DeltaCost": "Δ raw-material cost (US$)"})
            caso = st.selectbox("Vehicle", resumo["CaseKey"] + "-" + resumo["Powertrain"])
            d = c28[(c28["CaseKey"] + "-" + c28["Powertrain"]) == caso]
            d = d[(d["OriginalKg"] > 0) | (d["ReducedKg"] > 0)]
            use.show(d[["IDM", "OriginalKg", "ReducedKg", "EF", "OriginalGHGKg",
                        "ReducedGHGKg", "CostUSDkg", "OriginalCostUSD", "ReducedCostUSD"]],
                     {"OriginalKg": "mass", "ReducedKg": "mass", "EF": "factor",
                      "OriginalGHGKg": "ghg", "ReducedGHGKg": "ghg", "CostUSDkg": "ratio",
                      "OriginalCostUSD": "integer", "ReducedCostUSD": "integer"}, fmt,
                     {"IDM": "Material", "OriginalKg": "Before (kg)", "ReducedKg": "After (kg)",
                      "EF": "EF (kg CO₂e/kg)", "OriginalGHGKg": "GHG before (kg CO₂e)",
                      "ReducedGHGKg": "GHG after (kg CO₂e)", "CostUSDkg": "Cost (US$/kg)",
                      "OriginalCostUSD": "Cost before (US$)",
                      "ReducedCostUSD": "Cost after (US$)"})
            st.caption("Body and chassis only, as the workbook's M5 sheet. The raw-material "
                       "cost enters the life-cycle cost with module M6.")
            st.download_button("Download C28 (CSV)", c28.to_csv(index=False),
                               file_name=f"{rid}_lightweighting.csv", mime="text/csv")

    # ------------------------------------------------------------ antes e depois
    with tab_c:
        st.caption("Compare two runs of this analysis, typically one with lightweighting off "
                   "and one with it on.")
        a, b = st.columns(2)
        sem = [r for r in runs if not leve[r]]
        com = [r for r in runs if leve[r]]
        i0 = runs.index(sem[-1]) if sem else 0
        i1 = runs.index(com[-1]) if com else len(runs) - 1
        r0 = a.selectbox("Run before", runs, index=i0, key=f"t32_r0_{ida}", format_func=rotulo)
        r1 = b.selectbox("Run after", runs, index=i1, key=f"t32_r1_{ida}", format_func=rotulo)
        if r0 == r1:
            st.warning("The same run is chosen twice.")
        elif leve[r0] == leve[r1]:
            st.warning(f"Both runs were calculated with lightweighting "
                       f"{'on' if leve[r0] else 'off'}: to see its effect, compare a run with "
                       "it off and a run with it on (turn the switch on the Scenario tab, then "
                       "freeze and run).")
        with flow.connect(ctx.path) as conn:
            def tabela(rid):
                bat = pd.read_sql_query(
                    "SELECT IDCase, BatteryKWh FROM C21_BatterySizing WHERE RunID = ? AND "
                    "Iteration = (SELECT MAX(Iteration) FROM C21_BatterySizing WHERE RunID = ?)",
                    conn, params=(rid, rid))
                en = pd.read_sql_query(
                    "SELECT IDCase, OperatingMassKg, EnergyWeightedMJkm FROM C19_EnergyIntensity "
                    "WHERE RunID = ? AND Run = 'EID'", conn, params=(rid,))
                lc = pd.read_sql_query(
                    "SELECT g.IDCase, g.ProductionKg, g.UseGkm, g.TotalGkm FROM "
                    "C26_CradleToGrave g JOIN C24_UsePhaseEnergy e USING (RunID, IDCase, IDVF) "
                    "WHERE g.RunID = ? AND e.IsAnalysisFuel = 1", conn, params=(rid,))
                return casos[["IDCase", "CaseKey", "Powertrain"]].merge(
                    en, on="IDCase", how="left").merge(bat, on="IDCase", how="left").merge(
                    lc, on="IDCase", how="left")
            t0, t1 = tabela(r0), tabela(r1)
        cols = ["OperatingMassKg", "BatteryKWh", "EnergyWeightedMJkm", "ProductionKg",
                "UseGkm", "TotalGkm"]
        comp = t0[["CaseKey", "Powertrain"]].copy()
        for c in cols:
            comp[c + "_0"] = t0[c]
            comp[c + "_1"] = t1[c]
            comp[c + "_d"] = t1[c] - t0[c]
        classes = {"OperatingMassKg": "mass", "BatteryKWh": "ratio",
                   "EnergyWeightedMJkm": "ratio", "ProductionKg": "ghg", "UseGkm": "ratio",
                   "TotalGkm": "ratio"}
        rot = {"OperatingMassKg": "Operating mass (kg)", "BatteryKWh": "Battery (kWh)",
               "EnergyWeightedMJkm": "Energy (MJ/km)",
               "ProductionKg": "Production (kg CO₂e)", "UseGkm": "Use (g CO₂e/km)",
               "TotalGkm": "Cradle to grave (g CO₂e/km)"}
        escolha = st.multiselect("Indicators", cols, default=["OperatingMassKg", "BatteryKWh",
                                                             "TotalGkm"],
                                 format_func=rot.get)
        mostrar = ["CaseKey", "Powertrain"] + [c + s for c in escolha for s in ("_0", "_1",
                                                                                "_d")]
        use.show(comp[mostrar], {c + s: classes[c] for c in escolha for s in ("_0", "_1", "_d")},
                 fmt, {c + s: f"{rot[c]} {lab}" for c in escolha
                       for s, lab in (("_0", "· before"), ("_1", "· after"), ("_d", "· Δ"))})
        st.caption("Energy and battery come from the energy module (EC with sizing calculated "
                   "by M3); cradle to grave uses the analysis fuel.")

    # ------------------------------------------------------------ varredura
    with tab_w:
        rid = runs[-1]
        with flow.connect(ctx.path) as conn:
            snap = json.loads(conn.execute("SELECT InputSnapshot FROM D09_Run WHERE RunID = ?",
                                           (rid,)).fetchone()[0])
        txt = st.text_input("Steel shares replaced (%)", "0, 20, 40, 60",
                            help="Total share of the body and chassis mild steel replaced. The "
                                 "proportion between the chosen substitutes is kept (only "
                                 "aluminium sheet if none is chosen), as the workbook's R11.")
        try:
            pontos = [float(x) / 100 for x in txt.replace(";", ",").split(",") if x.strip()]
        except ValueError:
            pontos = []
        pontos = [x for x in pontos if 0 <= x <= 1][:10]
        st.caption(f"Run {rid} · {len(pontos)} points · each point re-runs the analysis "
                   "(about 3 s). Nothing is saved.")
        chave = ("t32w", rid, tuple(pontos))
        if pontos and st.button("Run sweep", type="primary"):
            barra = st.progress(0.0)
            st.session_state[chave] = pd.DataFrame(
                lw_sweep.sweep(ctx.path, snap, pontos, progress=barra.progress))
        df = st.session_state.get(chave)
        if df is not None and len(df):
            df["Vehicle"] = df["CaseKey"] + "-" + df["Powertrain"]
            use.show(df[["SteelReplaced", "CaseKey", "Powertrain", "DeltaMassKg",
                         "OperatingMassKg", "BatteryKWh", "EnergyMJkm", "CradleToGateKg",
                         "UseGkm", "DeltaCostUSD"]],
                     {"SteelReplaced": "share", "DeltaMassKg": "mass",
                      "OperatingMassKg": "mass", "BatteryKWh": "ratio", "EnergyMJkm": "ratio",
                      "CradleToGateKg": "ghg", "UseGkm": "ratio", "DeltaCostUSD": "integer"},
                     fmt, {"SteelReplaced": "Steel replaced (%)", "DeltaMassKg": "Δ mass (kg)",
                           "OperatingMassKg": "Operating mass (kg)",
                           "BatteryKWh": "Battery (kWh)", "EnergyMJkm": "Energy (MJ/km)",
                           "CradleToGateKg": "Cradle to gate (kg CO₂e)",
                           "UseGkm": "Use (g CO₂e/km)",
                           "DeltaCostUSD": "Δ raw-material cost (US$)"})
            for y, rot_y in (("EnergyMJkm", "Energy (MJ/km)"),
                             ("CradleToGateKg", "Cradle to gate (kg CO₂e)"),
                             ("UseGkm", "Use (g CO₂e/km)")):
                if df[y].notna().any():
                    st.line_chart(df.pivot_table(index="SteelReplaced", columns="Vehicle",
                                                 values=y), height=220, y_label=rot_y,
                                  x_label="Steel replaced (fraction)")
            st.download_button("Download sweep (CSV)", df.to_csv(index=False),
                               file_name=f"{rid}_lightweighting_sweep.csv", mime="text/csv")
else:
    for t in (tab_r, tab_c, tab_w):
        with t:
            st.info("No calculated run yet: freeze and run the analysis on T41 or T03.")

navigation.link("T33")
navigation.link("T41")
