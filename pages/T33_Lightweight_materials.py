"""T33 · Lightweight materials — the material library of the lightweighting module (M5).

The 45 materials of the workbook's 3-LWP sheet (P44): mechanical properties, substitution
ratios, emissions, cost, sources and review status. The six substitutes used on T32 are
linked to the parameters the calculation reads (P76, P30); the library itself is
consultation only (decision 4 of the author, 07/12/2026).
"""

from __future__ import annotations

import sqlite3

import pandas as pd
import streamlit as st

from ui import flow, navigation, use

flow.begin("Lightweight materials", needs_project=False)
path, ida = use.reading("t33_ida")
conn = sqlite3.connect(path)
try:
    p, origem = use.params(conn, ida)
    lib = pd.read_sql_query("SELECT * FROM P44_LightweightMaterial ORDER BY SeqLM", conn)
    mapa = pd.read_sql_query(
        "SELECT m.*, l.DsLM, l.MaterialType FROM P76_LightweightMaterialMap m "
        "JOIN P44_LightweightMaterial l USING (IDLM) ORDER BY m.SeqLMM", conn)
    nomes_lista = dict(conn.execute("SELECT IDM, DsM FROM P09_Material"))
    fmt = flow.display_format(conn)
finally:
    conn.close()

tab_s, tab_l, tab_r = st.tabs(["Substitutes used on T32", "Library", "Sources and review"])

with tab_s:
    linhas = []
    for r in mapa.itertuples():
        def v(idcp):
            return p(idcp) if isinstance(idcp, str) and idcp else None
        linhas.append(dict(
            Material=nomes_lista.get(r.IDM, "High Strength Low Alloy Steel"),
            Code=r.IDM, Role=r.Role, LibraryMaterial=r.DsLM,
            Share=v(r.ShareIDCP), MSR=v(r.MSRIDCP),
            Cost=v(r.CostIDCP) if isinstance(r.CostIDCP, str) else
            float(lib.loc[lib["IDLM"] == r.IDLM, "CostUSDkg"].iloc[0]),
            Parameters=", ".join(x for x in (r.ShareIDCP, r.MSRIDCP, r.CostIDCP, r.EFRatioIDCP)
                                 if isinstance(x, str) and x)))
    use.show(pd.DataFrame(linhas), {"Share": "share", "MSR": "ratio", "Cost": "ratio"}, fmt,
             {"LibraryMaterial": "Library material", "Share": "Steel share replaced (%)",
              "MSR": "MSR (kg/kg steel)", "Cost": "Cost (US$/kg)"}, all_rows=True)
    st.caption("Body and chassis materials as the workbook's M5 sheet lists them. Only mild "
               "steel is replaced (rule I79); a substitute enters with steel × share × MSR. "
               "The HSLA factor is mild steel's × LW_HSLA_EFR "
               f"({p('LW_HSLA_EFR', 1.2):g}). Shares, ratios and costs are edited on T32 or "
               "T04; materials without a cost parameter use the library cost.")

with tab_l:
    familias = sorted(lib["MaterialType"].dropna().unique())
    a, b = st.columns([2, 3])
    esc = a.multiselect("Material type", familias, default=[f for f in familias
                                                             if f != "Battery"])
    texto = b.text_input("Search", placeholder="e.g. aluminium, CFRP, bumper")
    sel = lib[lib["MaterialType"].isin(esc)] if esc else lib
    if texto:
        alvo = sel[["DsLM", "MaterialClass", "Applications"]].fillna("").agg(" ".join, axis=1)
        sel = sel[alvo.str.contains(texto, case=False)]
    cols = ["DsLM", "MaterialType", "Applications", "DensityGcm3", "YoungModulusGPa",
            "YieldStrengthMPa", "UTSMPa", "MSRChosen", "ReplacementPotential", "CO2ePrimary",
            "CO2eRecycled", "CostUSDkg", "PriceRange"]
    use.show(sel[cols], {"DensityGcm3": "ratio", "YoungModulusGPa": "ratio",
                         "YieldStrengthMPa": "integer", "UTSMPa": "integer",
                         "MSRChosen": "ratio", "ReplacementPotential": "ratio",
                         "CO2ePrimary": "ratio", "CO2eRecycled": "ratio", "CostUSDkg": "ratio"},
             fmt, {"DsLM": "Material", "MaterialType": "Type",
                   "DensityGcm3": "Density (g/cm³)", "YoungModulusGPa": "E (GPa)",
                   "YieldStrengthMPa": "Yield (MPa)", "UTSMPa": "UTS (MPa)",
                   "MSRChosen": "Chosen MSR", "ReplacementPotential": "Replacement potential",
                   "CO2ePrimary": "CO₂e primary (kg/kg)",
                   "CO2eRecycled": "CO₂e recycled (kg/kg)", "CostUSDkg": "Cost (US$/kg)",
                   "PriceRange": "Price range (US$/kg)"})
    st.caption(f"{len(sel)} of {len(lib)} materials. The library CO₂e values are literature "
               "figures for consultation; the calculation uses the emission factor list of "
               "the analysis (T15).")
    if len(sel):
        st.scatter_chart(sel, x="DensityGcm3", y="YieldStrengthMPa", color="MaterialType",
                         height=300, x_label="Density (g/cm³)", y_label="Yield strength (MPa)")
    st.download_button("Download library (CSV)", lib.to_csv(index=False),
                       file_name="lightweight_materials.csv", mime="text/csv")

with tab_r:
    m = st.selectbox("Material", lib["IDLM"],
                     format_func=dict(zip(lib["IDLM"], lib["DsLM"])).get)
    r = lib[lib["IDLM"] == m].iloc[0]
    st.markdown(f"**{r['DsLM']}** · {r['MaterialClass'] or ''}  \n"
                f"Applications: {r['Applications'] or '—'}  \n"
                f"Composition: {r['Composition'] or '—'}")
    st.markdown(f"Review status: **{r['ReviewStatus'] or '—'}**  \n"
                f"{r['ValidationNotes'] or ''}  \n"
                f"Recommended use: {r['RecommendedUse'] or '—'}")
    st.markdown(f"Sources ({r['RefIDs'] or '—'}): {r['Authors'] or ''}. *{r['Title'] or ''}*. "
                f"{r['Source'] or ''}, {r['SourceYear'] or ''}. {r['DOI'] or ''}")
    st.caption(f"Workbook cells: {r['SourceCells']}")

navigation.link("T32")
navigation.link("T15")
