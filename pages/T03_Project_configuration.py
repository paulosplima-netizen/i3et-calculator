"""T03 · Project Configuration — mode, versions, cases, combined power (docs/06, T03)."""

from __future__ import annotations

import streamlit as st

from core import analysis, power_rule
from core import control_params as cp
from core import market_data as md
from ui import flow, navigation

MAX_CASES = 7
ctx = flow.begin("Project Configuration", edit=True)

with flow.connect(ctx.path) as conn:
    cats = conn.execute("SELECT IDVC, DsVC FROM P29_VehicleCategory ORDER BY IDVC").fetchall()
    # B3: ICEV de referencia da EC -- o SELEÇÃO da categoria (padrao) ou outro ICEV de
    # mercado do mesmo grupo (docs/06, §5.2; docs/15, §9)
    refs: dict[str, list[tuple[int, str]]] = {}
    for idvc, sel_mv, grupo in conn.execute(
            "SELECT IDVC, IDMVSelecao, MarketGroup FROM P29_VehicleCategory"):
        outros = conn.execute(
            "SELECT IDMV, DsMV FROM P26_MarketVehicle WHERE IDVPT = 'ICEV' AND MarketGroup = ? "
            f"AND IDMV <> ? AND {md.ready_vehicles_sql(conn)} ORDER BY DsMV",
            (grupo, sel_mv)).fetchall()
        nome_sel = conn.execute("SELECT DsMV FROM P26_MarketVehicle WHERE IDMV = ?",
                                (sel_mv,)).fetchone()[0]
        refs[idvc] = [(sel_mv, f"{nome_sel} (SELEÇÃO, recorded in the Excel model)")] + outros
    # your own copies (T15, T46, T13) can be chosen next to the reference ones
    efvs = [r[0] for r in conn.execute(
        "SELECT IDEFV FROM P10_EFVersion UNION SELECT IDEFV FROM D04_UserEFVersion "
        "ORDER BY IDEFV")]
    apvs = [r[0] for r in conn.execute(
        "SELECT IDAPV FROM P23_AssemblyParamVersion UNION SELECT IDAPVU FROM "
        "D17_UserAssemblyVersion ORDER BY 1")]
    mpvs = [r[0] for r in conn.execute(
        "SELECT DISTINCT IDMPV FROM P06_MassEstimationParam ORDER BY IDMPV")] + [
        r[0] for r in conn.execute("SELECT IDMPVU FROM D20_UserMassParamVersion ORDER BY 1")]
    market = {r[0]: f"{r[1]} · {r[2]}" for r in conn.execute(
        "SELECT IDMV, DsMV, IDVPT FROM P26_MarketVehicle "
        f"WHERE {md.ready_vehicles_sql(conn)} ORDER BY DsMV COLLATE NOCASE")}
    mpv_names = {r[0]: f"{r[0]} · {r[1]}" + (f" ({r[2]})" if r[2] else "") for r in conn.execute(
        "SELECT IDMPV, DsMPV, DateIDMPV FROM P05_MassParamVersion")}
    mpv_names.update({r[0]: f"{r[0]} · {r[1]} (yours)" for r in conn.execute(
        "SELECT IDMPVU, DsMPVU FROM D20_UserMassParamVersion")})
    fuels = cp.config_options(conn, "X19")
    curves = cp.config_options(conn, "X27")
    fuel_ref, curve_ref = (conn.execute(
        "SELECT DefaultText FROM P30_ControlParam WHERE IDCP = ?", (i,)).fetchone()[0]
        for i in ("X19", "X27"))

st.subheader("New analysis")
st.markdown("**1 · Fixed for this analysis** · chosen once; to change them, create another "
            "analysis")
# O modo fica fora do formulario: trocar de modo reexecuta a pagina e mostra so os
# campos que valem para ele (categoria no EC; veiculos no FC).
mode = st.radio("Mode", ["EC", "FC"], horizontal=True, key="new_mode",
                index=0 if st.session_state.get("pref_mode", "EC") == "EC" else 1,
                captions=["Equalized comparison: six powertrains of one category",
                          "Free comparison: 1 to 7 market vehicles"])
ref_mv = None
if mode == "EC":
    # fora do formulario: a lista de ICEV de referencia depende da categoria
    cat = st.selectbox("Category (EC)", [c[0] for c in cats], format_func=dict(cats).get,
                       key="new_cat")
    opcoes = dict(refs[cat])
    ref_mv = st.selectbox("Reference ICEV", list(opcoes), format_func=opcoes.get,
                          key=f"new_ref_{cat}",
                          help="The other five powertrains are equalized to this vehicle. "
                               "Another ICEV than the SELEÇÃO needs sizing 'Calculated'.")
with st.form("new_analysis"):
    name = st.text_input("Analysis name", value="Analysis 1")
    if mode == "EC":
        picked = []
    else:
        cat = None
        picked = st.multiselect("Vehicles (FC)", list(market), format_func=market.get,
                                default=st.session_state.get("picked_idmv", []),
                                help="Alphabetical. Type part of the name to filter "
                                     "(e.g. dolphin).")
    sizing = st.radio(
        "Sizing of the equalized powertrains (EC)", ["Calculated", "ExcelReference"],
        horizontal=True,
        format_func={"Calculated": "Calculated by the energy module (M3)",
                     "ExcelReference": "Recorded in the Excel model"}.get,
        help="Calculated: power and battery of HEV, SHEV, PHEV, SPHEV and BEV come from the "
             "M3 equalization, for any reference ICEV. Recorded: the values stored in the "
             "Excel model (only for the SELEÇÃO of the category; with another reference "
             "ICEV the five cases stay pending).")
    d1, d2, d3 = st.columns(3)
    idmpv = d1.selectbox("Mass parameters", mpvs, format_func=lambda v: mpv_names.get(v, str(v)),
                         help="Version of the mass estimation parameters (β, governing "
                              "characteristic and reference mass of each of the 43 "
                              "subsystems), used by M1 to estimate the mass of each subsystem "
                              "from the vehicle dimensions and power. 1 · Original is the one "
                              "of the i3ET; your versions are created on T13.")
    idapv = d2.selectbox("Assembly", apvs,
                         help="Version of the assembly GHG: A-EF reads it from the emission "
                              "factor list; A-G22/A-G23 by process (GREET); i3ET-BR23 legacy "
                              "fixed value; your versions from T46.")
    rule = d3.selectbox("Combined power rule", ["Default", "ExcelParity"],
                        format_func={"Default": "Default factors",
                                     "ExcelParity": "Excel parity"}.get)
    eco = st.checkbox("SPHEV Eco")
    st.markdown("**2 · Starting values** · can be changed later on T04 (lightweighting also on "
                "T32); each run freezes the values of that moment")
    c1, c2, c3 = st.columns(3)
    fuel = c1.selectbox("Fuel scenario", fuels,
                        index=fuels.index(fuel_ref) if fuel_ref in fuels else 0,
                        help="Fuel of the use phase and of the graphs (parameter X19). The "
                             "other fuels are also calculated, for comparison (T31).")
    norm = c2.selectbox("Test norm", cp.TEST_NORMS)
    curve = c3.selectbox("Distance curve", curves,
                         index=curves.index(curve_ref) if curve_ref in curves else 0,
                         help="Daily distance profile of the utility factor (parameter X27, "
                              "T28).")
    e1, e2, _e3 = st.columns(3)
    idefv = e1.selectbox("Emission factors", efvs,
                         index=efvs.index("BR23") if "BR23" in efvs else 0)
    e2.write("")
    leve = e2.checkbox("Lightweighting", help="Replace part of the body and chassis mild steel "
                                              "by lighter materials (scenario on T32).")
    go = st.form_submit_button("Create analysis", type="primary", disabled=not ctx.can_edit)

if go:
    cfg = dict(fuel=fuel, norm=norm, curve=curve, idefv=idefv, idmpv=idmpv, idapv=idapv,
               sphev_eco=int(eco), lightweighting=int(leve), power_rule=rule, sizing=sizing)
    try:
        with flow.connect(ctx.path) as conn:
            if mode == "EC":
                ida = analysis.create_ec(conn, name, cat, cfg, idmv_ref=ref_mv)
            else:
                ida = analysis.create_fc(conn, name, cfg, [{"idmv": i} for i in picked],
                                         max_cases=MAX_CASES)
            # combustivel e curva sao os parametros X19 e X27 (os mesmos da T04)
            cp.set_config(conn, ida, "X19", fuel, source="User, T03")
            cp.set_config(conn, ida, "X27", curve, source="User, T03")
        st.session_state[flow.IDA_KEY] = ida
        st.rerun()
    except (ValueError, KeyError) as e:
        st.error(str(e))

st.divider()
with flow.connect(ctx.path) as conn:
    ida = flow.pick_analysis(conn)
    if ida is not None:
        st.info(flow.summary_phrase(conn, ida))
        cases = conn.execute(
            "SELECT IDCase, CaseKey, CaseRole, IDVPT, SizingOrigin FROM D07_AnalysisVehicle "
            "WHERE IDA = ? ORDER BY IDCase", (ida,)).fetchall()
        st.subheader("Cases")
        st.dataframe([dict(zip(["Case", "Key", "Role", "Powertrain", "Sizing origin"], r))
                      for r in cases], hide_index=True, use_container_width=True)
        flow.freeze_and_run(conn, ctx, ida, key="t03_run")

        st.subheader("Material recipe per case")
        st.caption("The recipe sets the material shares of each vehicle. SHEV uses the HEV "
                   "recipes and SPHEV the PHEV ones. A frozen run keeps what it froze; the "
                   "next run freezes the new choice.")
        for idcase, key, _, pt, _ in cases:
            options = analysis.case_recipe_options(conn, ida, idcase)
            current = analysis.case_recipe(conn, ida, idcase)
            a, b = st.columns([1, 3])
            a.write(f"**{key} · {pt}**")
            pick = b.selectbox("Recipe", options, key=f"rcp{ida}_{idcase}",
                               index=options.index(current) if current in options else 0,
                               label_visibility="collapsed", disabled=not ctx.can_edit)
            if pick != current and ctx.can_edit:
                analysis.set_recipe(conn, ida, idcase, pick)
                st.rerun()

        st.subheader("Combined power factors")
        st.caption("P = kICE·P_ICE + kEE·P_EE. Only HEV and PHEV take adjustments; "
                   "the others are fixed.")
        defaults = power_rule.load_defaults(conn)
        st.dataframe([{"Powertrain": pt, "kICE": f.ice, "kEE": f.ee,
                       "Adjustable": "no" if pt in power_rule.FIXED_POWERTRAINS else "yes",
                       "Provisional": "yes" if f.provisional else "no"}
                      for pt, f in defaults.items()],
                     hide_index=True, use_container_width=True)
        overrides = power_rule.load_overrides(conn, ida)
        for idcase, key, _, pt, _ in cases:
            if pt not in ("HEV", "PHEV"):
                continue
            cur = overrides.get(idcase) or defaults[pt]
            a, b, c, d = st.columns([2, 1, 1, 1])
            a.write(f"**{key} · {pt}** ({'custom' if idcase in overrides else 'default'})")
            k_ice = b.number_input("kICE", 0.0, 1.0, float(cur.ice), 0.05,
                                   key=f"kice{idcase}", disabled=not ctx.can_edit)
            k_ee = c.number_input("kEE", 0.0, 1.0, float(cur.ee), 0.05,
                                  key=f"kee{idcase}", disabled=not ctx.can_edit)
            if d.button("Save", key=f"sv{idcase}", disabled=not ctx.can_edit):
                power_rule.set_override(conn, ida, idcase, k_ice, k_ee)
                st.rerun()
            if idcase in overrides and d.button("Restore default", key=f"rs{idcase}",
                                                disabled=not ctx.can_edit):
                power_rule.clear_override(conn, ida, idcase)
                st.rerun()
        navigation.link("T04")
        navigation.link("T41")
