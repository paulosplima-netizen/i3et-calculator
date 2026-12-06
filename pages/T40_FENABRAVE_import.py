"""T40 · FENABRAVE import (master only).

Shows the licensing edition in the reference base (P48, P47) and matches a new FENABRAVE
bulletin (PDF or text) with the 154-vehicle catalogue. It lists the models that match exactly,
those split by powertrain, those whose units differ and those not in the catalogue. For models
that cover several powertrains it shows every candidate split side by side (reported by the
source, previous edition, PBEV versions); the master picks one or types the units, and saves
the edition. Source: FENABRAVE, Informativo Emplacamentos (all rights reserved; cite).
"""

from __future__ import annotations

import os
import tempfile

import pandas as pd
import streamlit as st

from core import market_data as md
from ui import flow, master

flow.begin("FENABRAVE import", needs_project=False)
master.require_master("FENABRAVE import")

st.caption("Source: FENABRAVE, Informativo Emplacamentos. Cite the source and the period "
           "whenever these data are used.")
with master.reference_conn() as conn:
    no_app = md.adopted_in_app(conn, "FENABRAVE")
    ed = pd.read_sql_query(
        "SELECT IDMSE AS Edition, "
        "CASE WHEN IDMSE = ? THEN 'Yes' ELSE 'No' END AS [Adopted in the app], "
        "PeriodKind AS Kind, PeriodStart AS Start, PeriodEnd AS End, "
        "EditionRef AS Bulletin, RecordCount AS Records, "
        "CASE WHEN IsAdopted = 1 THEN 'Yes' ELSE 'No' END AS Adopted "
        "FROM P48_MarketSalesEdition", conn, params=(no_app,))
with master.reference_conn() as conn_tot:
    quadro_edicoes = pd.DataFrame(md.edition_totals(conn_tot))
st.subheader("Editions in the reference base")
st.dataframe(ed, hide_index=True, use_container_width=True)
st.caption(f"Adopted in the application: **{no_app or 'none'}** (decision of 06/12/2026). "
           "It is the weighting the application uses by default (T42). \"Adopted\" marks the "
           "series of each year; the edition adopted in the application is always the series "
           "of its year. An imported bulletin enters the library without being adopted.")
st.caption("Totals by class: the bulletin subtotals (left) × the units adopted by the model "
           "(right). A difference means the model departs from the bulletin.")
st.dataframe(quadro_edicoes, hide_index=True, use_container_width=True)
st.subheader("Select a bulletin to view or adjust")
rotulos = {f"{r.Edition} · up to {r.End} · {'adopted' if r.Adopted == 'Yes' else 'not adopted'}":
           r.Edition for r in ed.itertuples()}
with master.reference_conn() as conn:
    padrao_ed = md.adopted_edition(conn)
adotada = next((k for k, v in rotulos.items() if v == padrao_ed), None)
nomes_ed = list(rotulos)
escolhida = st.selectbox("Bulletin", nomes_ed,
                         index=nomes_ed.index(adotada) if adotada else 0, key="fen_stored")
idmse = rotulos[escolhida]
if idmse != no_app and st.button(f"Adopt {idmse} in the application", key="fen_adopt_app"):
    with master.reference_write_conn() as wconn:
        md.adopt_in_app(wconn, "FENABRAVE", idmse)
    st.rerun()
if ed.loc[ed["Edition"] == idmse, "Adopted"].iloc[0] == "Yes":
    st.caption("This bulletin is the one adopted for its year: it is the weighting used by the "
               "reference vehicles (T42).")
else:
    st.caption("This bulletin is only in the library. Adopting it makes it the weighting of its "
               "year; the adopted one of that year becomes history.")
    if st.button(f"Adopt {idmse} as the weighting of its year"):
        with master.reference_write_conn() as wconn:
            md.adopt_edition(wconn, idmse)
        st.rerun()
with master.reference_conn() as conn:
    linhas_ed = md.edition_rows(conn, idmse)
sales = pd.DataFrame(linhas_ed).drop(columns=["IDMS"])
adj = sales[sales["Units (source)"] != sales["Units (adopted)"]]
st.caption(f"{len(sales)} models; {len(adj)} with units redistributed between powertrains "
           "(adopted ≠ source).")
tab_all, tab_adj, tab_edit = st.tabs(["All models", "Adjusted by the author",
                                      "Adjust the units of this bulletin"])
with tab_all:
    st.dataframe(sales, hide_index=True, use_container_width=True)
with tab_adj:
    st.dataframe(adj, hide_index=True, use_container_width=True)
with tab_edit:
    st.caption("Move units between the powertrains of a model; the total of each model must "
               "stay the same. Saving here changes the bulletin stored in the reference base.")
    base_ed = pd.DataFrame(linhas_ed)
    conta_ed = base_ed.groupby(["Class", "Brand", "Model"])["IDMS"].transform("count")
    base_ed = base_ed[conta_ed > 1].reset_index(drop=True)
    if base_ed.empty:
        st.info("This bulletin has no model with more than one powertrain.")
    else:
        mostra = base_ed[["Class", "Brand", "Model", "Vehicle", "Powertrain",
                          "Units (adopted)"]]
        editado = st.data_editor(
            mostra, hide_index=True, use_container_width=True, key=f"fen_adj_{idmse}",
            disabled=["Class", "Brand", "Model", "Vehicle", "Powertrain"],
            column_config={"Units (adopted)": st.column_config.NumberColumn(
                "Units (adopted)", min_value=0, step=1)})
        novos = {int(base_ed.loc[i, "IDMS"]): editado.loc[i, "Units (adopted)"]
                 for i in editado.index}
        problemas_ed = md.adjustment_problems(linhas_ed, novos)
        if problemas_ed:
            st.error("The units do not add up: " + "; ".join(problemas_ed))
        if st.button("Save adjusted units to this bulletin", disabled=bool(problemas_ed),
                     key=f"fen_adj_save_{idmse}"):
            with master.reference_write_conn() as wconn:
                n = md.adjust_edition_units(wconn, idmse, novos)
            st.success(f"{n} row(s) changed in {idmse}. On Streamlit Cloud the disk is "
                       "temporary: commit the reference base to publish it to other users.")
            st.rerun()

st.subheader("Match a new bulletin")
up = st.file_uploader("FENABRAVE bulletin (PDF or text)", type=["pdf", "txt"], key="fen_file")
if up is not None:
    if up.name.lower().endswith(".pdf"):
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as fh:
            fh.write(up.getvalue())
            caminho = fh.name
        try:
            texto = md.read_pdf_text(caminho)
        except RuntimeError as exc:
            st.error(str(exc))
            st.stop()
        finally:
            os.unlink(caminho)
    else:
        texto = up.getvalue().decode("utf-8", errors="replace")
    secoes = md.parse_fenabrave_text(texto)
    if not secoes:
        st.warning("No “Ranking dos emplacamentos” table was found in the file.")
        st.stop()
    opcoes = {f"{s.kind} up to {s.period_end} ({len(s.rows)} rows)": s for s in secoes}
    padrao = md.adopted_section(secoes)
    nomes = list(opcoes)
    escolha = st.selectbox("Table", nomes,
                           index=nomes.index(next(n for n, s in opcoes.items() if s is padrao))
                           if padrao else 0)
    sec = opcoes[escolha]
    with master.reference_conn() as conn:
        res = md.match_to_catalog(conn, sec.rows)
    por = {}
    for m in res:
        por[m.row.sales_class + "/" + m.status] = por.get(m.row.sales_class + "/" + m.status,
                                                          0) + 1
    cols = st.columns(5)
    for c, status in zip(cols, ("exact", "split", "differs", "pending", "none"), strict=True):
        c.metric({"exact": "Exact match", "split": "Split by powertrain",
                  "differs": "Units differ", "pending": "Pending (no parameters)",
                  "none": "Not in catalogue"}[status],
                 sum(n for k, n in por.items() if k.endswith("/" + status)))
    tabela = pd.DataFrame([{
        "Class": m.row.sales_class, "Rank": m.row.ranking,
        "Brand": m.row.brand, "Model": m.row.model, "Bulletin units": m.row.units,
        "Catalogue units": m.catalog_units, "Status": m.status,
        "Catalogue IDs": ", ".join(map(str, m.idmvs))} for m in res])
    mostrar = st.radio("Show", ["Needs attention", "All"], horizontal=True)
    if mostrar == "Needs attention":
        tabela = tabela[tabela["Status"].isin(["differs", "none", "pending"])]
    st.dataframe(tabela, hide_index=True, use_container_width=True)
    # ---- modelos do boletim fora da lista de veiculos de mercado (inclusao pelo master)
    faltam = sorted((m for m in res if m.status == "none"), key=lambda m: -m.row.units)
    if faltam:
        st.subheader("Not in the Market Vehicle list")
        st.caption(
            "Models in the bulletin with no vehicle in the Market Vehicle list. Tick the ones to "
            "include and choose powertrain, body and size. Included vehicles are created as "
            "pending: they pair with the bulletin, but stay out of the users' lists and of the "
            "weighting until their parameters are filled in (T09–T11). Models left out are not "
            "saved with the edition (the import is partial).")
        with master.reference_conn() as conn:
            opc = md.classification_options(conn)
        todos = st.checkbox("Select all", key=f"fen_all_{sec.period_end}")
        quadro_falta = pd.DataFrame([{
            "Include": todos, "Class": m.row.sales_class, "Brand": m.row.brand,
            "Model": m.row.model, "Bulletin units": m.row.units, "Powertrain": "ICEV",
            "Body": None, "Size": None, "Regular/Luxury": "Regular"} for m in faltam])
        editado = st.data_editor(
            quadro_falta, hide_index=True, use_container_width=True,
            key=f"fen_missing_{sec.period_end}_{todos}",
            disabled=["Class", "Brand", "Model", "Bulletin units"],
            column_config={
                "Include": st.column_config.CheckboxColumn("Include"),
                "Powertrain": st.column_config.SelectboxColumn(
                    "Powertrain", options=opc["powertrain"], required=True),
                "Body": st.column_config.SelectboxColumn("Body", options=opc["body"]),
                "Size": st.column_config.SelectboxColumn("Size", options=opc["size"]),
                "Regular/Luxury": st.column_config.SelectboxColumn(
                    "Regular/Luxury", options=opc["luxury"], required=True)})
        marcados = editado[editado["Include"]]
        if st.button("Include in the Market Vehicle list", disabled=marcados.empty):
            itens = [{"sales_class": r["Class"], "brand": r["Brand"], "model": r["Model"],
                      "powertrain": r["Powertrain"], "body": r["Body"], "size": r["Size"],
                      "luxury": r["Regular/Luxury"]} for _, r in marcados.iterrows()]
            try:
                with master.reference_write_conn() as wconn:
                    novos = md.add_pending_vehicles(
                        wconn, itens, f"FENABRAVE bulletin {sec.period_end} (T40)")
                st.success(f"Included {len(novos)} vehicle(s) as pending.")
                st.rerun()
            except ValueError as exc:
                st.error(str(exc))
    with master.reference_conn() as conn:
        pend = pd.read_sql_query(
            "SELECT IDMV, DsMV AS Vehicle, IDVPT AS Powertrain, IDVDT AS Body, IDVS AS Size, "
            "SalesClass AS Class, SourceMV AS Source FROM P26_MarketVehicle WHERE IsPending = 1 "
            "ORDER BY IDMV", conn)
    if not pend.empty:
        with st.expander(f"Pending vehicles ({len(pend)}): parameters not filled in yet"):
            st.dataframe(pend, hide_index=True, use_container_width=True)
    # ---- divisao por motorizacao (decisao 9) e gravacao da edicao
    st.subheader("Split by powertrain")
    with master.reference_conn() as conn:
        anterior = (md.adopted_edition(conn, int(sec.period_end[:4]) - 1)
                    or md.adopted_edition(conn))
        linhas = md.split_candidates(conn, res, sec.rows, anterior)
    st.caption("One row per model and powertrain, never grouped. Candidates, in order of "
               "preference: reported by the source → previous edition → PBEV versions. The "
               "powertrains of a model are listed one under the other; only the powertrain "
               "(vehicle) differs. Type units in “Units adopted” to override; the sum of a "
               "model must equal its bulletin total.")
    reconc = st.container()          # preenchido depois da edicao: reflete o que foi digitado
    quadro = pd.DataFrame([{
        "IDMV": ln.idmv, "Model": ln.model, "Vehicle": ln.vehicle,
        "Powertrain": ln.powertrain, "Bulletin total": ln.pool_total,
        "Reported": ln.reported, "Previous edition": ln.previous, "PBEV versions": ln.pbev,
        "Method": ln.method, "Units adopted": ln.units, "Basis": ln.basis}
        for ln in md.sort_split_lines(linhas)])
    so_dividir = st.checkbox("Only models with more than one powertrain", value=True)
    if so_dividir and not quadro.empty:
        conta = quadro.groupby("Model")["IDMV"].transform("count")
        visivel = quadro[conta > 1]
    else:
        visivel = quadro
    editado = st.data_editor(
        visivel, hide_index=True, use_container_width=True, key="split_editor",
        disabled=[c for c in visivel.columns if c != "Units adopted"])
    digitado = {int(r["IDMV"]): int(r["Units adopted"]) for _, r in editado.iterrows()
                if pd.notna(r["Units adopted"])}
    linhas = md.apply_master_units(linhas, digitado)
    problemas = md.validate_split(linhas)
    with reconc:
        st.markdown("**Check: bulletin totals × adopted units**")
        tot_rec = pd.DataFrame(md.reconcile_totals(sec.rows, res, linhas))
        st.dataframe(tot_rec, hide_index=True, use_container_width=True)
        if (tot_rec["Difference"] != 0).any():
            st.error("The adopted units do not match the bulletin totals. Check the models "
                     "below.")
        else:
            st.success("Bulletin totals = adopted units + models not in the catalogue.")
        por_modelo = pd.DataFrame(md.model_checks(linhas))
        if not por_modelo.empty:
            por_modelo = por_modelo.sort_values("Difference", key=abs, ascending=False,
                                                kind="stable")
            st.markdown("**Check by model (models split between powertrains)**")
            st.dataframe(por_modelo, hide_index=True, use_container_width=True)
    if problemas:
        st.error("The split does not add up: " + "; ".join(problemas))
    sem_par = [m for m in res if not m.idmvs]
    if sem_par:
        st.caption(f"{len(sem_par)} bulletin models have no match in the catalogue and are not "
                   "saved (decision 10): " + ", ".join(f"{m.row.brand} {m.row.model}"
                                                      for m in sem_par))
    novo_id = st.text_input("Edition ID", value=f"FEN{sec.period_end[:4]}_{sec.period_end[5:]}")
    st.caption("One series per year: the cumulative January-to-latest-month edition. Saving "
               "it replaces the adopted edition of the same year (the old one stays in the "
               "base as history). Months before December are marked as partial.")
    adotar = st.checkbox(
        "Adopt this edition (use it as the weighting for the reference vehicles)", value=True,
        help="Untick to save it only as history: the edition currently adopted for the year "
             "keeps being used.")
    if st.button("Save edition to the reference base", disabled=bool(problemas)):
        try:
            with master.reference_write_conn() as wconn:
                n = md.save_edition(wconn, novo_id, sec, linhas, up.name, referencia=sec.title,
                                    adotar=None if adotar else False)
            estado = "adopted if it is the latest of the year" if adotar else "not adopted"
            st.success(f"Saved {n} rows as {novo_id} ({estado}). On Streamlit Cloud the "
                       "disk is temporary: commit the reference base to publish it to other "
                       "users.")
        except ValueError as exc:
            st.error(str(exc))
    import io
    buf = io.BytesIO()
    pd.DataFrame([ln.__dict__ for ln in linhas]).to_excel(buf, index=False)
    st.download_button("Export this split to Excel", buf.getvalue(),
                       file_name=f"{novo_id}_split.xlsx",
                       mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
