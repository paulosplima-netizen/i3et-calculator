"""T39 · PBEV INMETRO import (master only).

The PBEV INMETRO library: the PBEV/INMETRO tables saved in the reference base (the one that
came from the Excel model and each table the master imports). One of them is the table
adopted in the application (P74, decision of 06/12/2026); an imported table enters the
library without being adopted. A table is chosen from the library, its
title can be edited, it is viewed with the main columns or all of them, and each market
vehicle is associated with one of its records (decisions of 03/12/2026). Importing a new
table compares it with the chosen one and saves it to the library, even before the
associations are complete; saving recommends, for each vehicle, the record that matches its
association in the previous table (with an alert when it does not make sense) and, for the
other vehicles, the most similar record among those whose propulsion type fits the
powertrain. Source: PBEV/INMETRO (Creative Commons BY-ND 3.0; cite the source and the
edition).

Blocks:
    T39.1  the PBEV INMETRO library, the adopted table and the chosen table's title
    T39.2  records of the chosen table (main columns, or all of them)
    T39.3  market vehicles x records of the chosen table (recommend, choose, save)
    T39.4  import a new table: compare with the chosen one and save it to the library
"""

from __future__ import annotations

import os
import tempfile

import pandas as pd
import streamlit as st

from core import market_data as md
from ui import flow, master

flow.begin("PBEV INMETRO import", needs_project=False)
master.require_master("PBEV INMETRO import")

st.caption("Source: Programa Brasileiro de Etiquetagem Veicular (PBEV), INMETRO. Cite the "
           "source and the edition whenever these data are used.")
aviso = st.session_state.pop("pbev_msg", None)
if aviso:
    st.success(aviso)


def records_frame(registros: list[dict], todas: bool) -> pd.DataFrame:
    """Records as a table: the main columns, or all of them (main ones first)."""
    colunas = md.PBEV_MAIN_FIELDS + ([c for c in md.PBEV_FIELD_NAMES
                                      if c not in md.PBEV_MAIN_FIELDS] if todas else [])
    df = pd.DataFrame(registros, columns=(["IDPBR"] if todas else []) + colunas)
    return df.rename(columns=md.PBEV_LABELS)


# --------------------------------------------------------------------------
# BLOCK T39.1 -- the PBEV INMETRO library, the adopted table and the title
# --------------------------------------------------------------------------
with master.reference_conn() as conn:
    biblioteca = md.pbev_editions(conn)
    com_registro = dict(conn.execute(
        "SELECT IDPBE, COUNT(*) FROM P73_PBEVAssociation WHERE IDPBR IS NOT NULL "
        "GROUP BY IDPBE"))
    n_veiculos = len(md.market_vehicles_for_link(conn))
    adotada = md.adopted_in_app(conn, "PBEV")
st.subheader("PBEV INMETRO library")
st.dataframe(pd.DataFrame([{
    "Title": e["Title"], "Adopted in the app": "Yes" if e["IDPBE"] == adotada else "No",
    "Edition ID": e["IDPBE"], "Year": str(e["Year"]), "Version": e["Version"] or "",
    "Records": e["Records"],
    "Market vehicles associated": f"{com_registro.get(e['IDPBE'], 0)} of {n_veiculos}",
    "Imported": e["Imported"] or "", "Source": e["Source"]} for e in biblioteca]),
    hide_index=True, use_container_width=True)

titulos = {e["IDPBE"]: e["Title"] for e in biblioteca}
st.caption("Adopted in the application: "
           + (f"**{titulos[adotada]}**" if adotada in titulos else "none")
           + ". It is the reference for the recommendations of the next import and, when the "
             "energy module (M3) exists, the table the energy use is read from. An imported "
             "table enters the library without being adopted.")
if "pbev_select_next" in st.session_state:          # tabela recem-gravada: ja vem escolhida
    st.session_state["pbev_edition"] = st.session_state.pop("pbev_select_next")
ordem_ed = sorted(titulos, key=lambda i: i != adotada)  # a adotada primeiro
edicao = st.selectbox("PBEV INMETRO table", ordem_ed,
                      format_func=lambda i: titulos[i] + ("  (adopted)" if i == adotada else ""),
                      key="pbev_edition")
if edicao != adotada and st.button("Adopt this table in the application",
                                   key="pbev_adopt"):
    with master.reference_write_conn() as wconn:
        md.adopt_in_app(wconn, "PBEV", edicao)
    st.session_state["pbev_msg"] = (f"'{titulos[edicao]}' is now the PBEV INMETRO table "
                                    "adopted in the application. On Streamlit Cloud the disk "
                                    "is temporary: commit the reference base to publish it.")
    st.rerun()
with st.expander("Edit the title of this table"):
    novo_titulo = st.text_input("Title", value=titulos[edicao], key=f"pbev_title_{edicao}")
    if st.button("Save title", key="pbev_save_title"):
        try:
            with master.reference_write_conn() as wconn:
                md.rename_pbev_edition(wconn, edicao, novo_titulo)
        except ValueError as exc:
            st.error(str(exc))
        else:
            st.session_state["pbev_msg"] = "Title saved."
            st.rerun()

# --------------------------------------------------------------------------
# BLOCK T39.2 -- records of the chosen table
# --------------------------------------------------------------------------
todas = st.checkbox("Show all columns", key="pbev_all_cols",
                    help="Off (compact): category, brand, model, version, engine and "
                         "propulsion type. On: every column of the PBEV INMETRO table.")
with master.reference_conn() as conn:
    registros = md.pbev_records(conn, edicao)
filtro = st.text_input("Filter by brand or model", key="pbev_filter")
vistos = [r for r in registros
          if not filtro or md.norm(filtro) in md.norm(f"{r['Brand']} {r['Model']}")]
st.caption(f"{titulos[edicao]}: {len(vistos)} of {len(registros)} records.")
st.dataframe(records_frame(vistos, todas), hide_index=True, use_container_width=True)

# --------------------------------------------------------------------------
# BLOCK T39.3 -- market vehicles x records of the chosen table
# --------------------------------------------------------------------------
st.subheader("Market vehicles × records of this table")
st.caption("Each market vehicle is associated with one record of the table. Origin: Workbook "
           "(the association in the Excel model), Previous (the record that matches the "
           "association in the adopted table), Suggested (the most similar record among "
           "those whose propulsion type fits the powertrain) or Master (chosen here). "
           "Alerts point to recommendations that may not make sense.")
with master.reference_conn() as conn:
    assoc = md.associations(conn, edicao)
cont: dict[str, int] = {}
for a in assoc:
    cont[a["LinkOrigin"] or "—"] = cont.get(a["LinkOrigin"] or "—", 0) + 1
n_alerta = sum(1 for a in assoc if a["Alert"])
st.caption(f"{len(assoc)} market vehicles: "
           + ", ".join(f"{cont.get(o, 0)} {o}" for o in md.LINK_ORIGINS)
           + f", {cont.get('—', 0)} without association; {n_alerta} with an alert.")
so_pendentes = st.checkbox("Only vehicles with an alert or without a record",
                           key="pbev_only_open")
tab = pd.DataFrame([{"Market vehicle": a["DsMV"], "Powertrain": a["IDVPT"],
                     "PBEV INMETRO record": a["Record"] or "—", "Origin": a["LinkOrigin"] or "—",
                     "Similarity": a["Similarity"], "Alert": a["Alert"] or "",
                     "Note": a["NotesLink"] or ""}
                    for a in assoc if not so_pendentes or a["Alert"] or a["IDPBR"] is None])
st.dataframe(tab, hide_index=True, use_container_width=True)

sem = [a for a in assoc if a["LinkOrigin"] is None]
if sem and st.button(f"Recommend records for the {len(sem)} vehicles without association",
                     key="pbev_suggest"):
    with master.reference_write_conn() as wconn:
        n = md.write_suggestions(wconn, edicao)
    st.session_state["pbev_msg"] = (f"{n} association(s) recommended. Review the alerts; "
                                    "vehicles with no similar record stay without one.")
    st.rerun()

st.markdown("**Change the association of a market vehicle**")
rotulos = {a["IDMV"]: f"{a['DsMV']} ({a['IDVPT']})"
           + (f" — {a['LinkOrigin']}" if a["LinkOrigin"] else " — no association")
           + (" ⚠" if a["Alert"] else "")
           for a in assoc}
idmv = st.selectbox("Market vehicle", list(rotulos), format_func=rotulos.get,
                    key="pbev_mv")
atual = next(a for a in assoc if a["IDMV"] == idmv)
if atual["Alert"]:
    st.warning(atual["Alert"])
qualquer = st.checkbox("List records of any propulsion type", key="pbev_any",
                       help="Off: only records whose propulsion type fits the powertrain.")
ordem = md.ranked_records(atual, registros, so_compativeis=not qualquer)
opcoes = [None] + [r["IDPBR"] for _, r in ordem]
if atual["IDPBR"] is not None and atual["IDPBR"] not in opcoes:
    # o registro associado nao e compativel: aparece na lista, para o master ver o que troca
    reg_atual = next((r for r in registros if r["IDPBR"] == atual["IDPBR"]), None)
    if reg_atual:
        ordem.insert(0, (md.similarity(atual["Brand"], atual["Model"], reg_atual["Brand"],
                                       reg_atual["Model"]), reg_atual))
        opcoes.insert(1, atual["IDPBR"])
sims = {r["IDPBR"]: s for s, r in ordem}
nomes = {r["IDPBR"]: md.record_label(r) for _, r in ordem}
indice = opcoes.index(atual["IDPBR"]) if atual["IDPBR"] in opcoes else 0
escolhido = st.selectbox(
    "PBEV INMETRO record (most similar first)", opcoes, index=indice, key=f"pbev_rec_{idmv}",
    format_func=lambda i: "— no PBEV INMETRO record for this vehicle —" if i is None
    else f"{nomes[i]}   ·  similarity {sims[i]:.2f}")
nota = st.text_input("Note (optional)", value=atual["NotesLink"] or "", key=f"pbev_note_{idmv}")
if st.button("Save association", key="pbev_save_link"):
    with master.reference_write_conn() as wconn:
        md.save_association(wconn, idmv, edicao, escolhido, "Master",
                            sims.get(escolhido) if escolhido is not None else None,
                            nota or None)
    st.session_state["pbev_msg"] = ("Association saved. On Streamlit Cloud the disk is "
                                    "temporary: commit the reference base to publish it.")
    st.rerun()

# --------------------------------------------------------------------------
# BLOCK T39.4 -- import a new table
# --------------------------------------------------------------------------
st.subheader("Import a new PBEV INMETRO table")
up = st.file_uploader("PBEV INMETRO table (PDF from Inmetro)", type=["pdf"], key="pbev_pdf")
if up is not None:
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as fh:
        fh.write(up.getvalue())
        caminho = fh.name
    try:
        with st.spinner("Reading the table…"):
            lidos = md.parse_pbev_rows(md.read_pdf_tables(caminho))
    except RuntimeError as exc:
        st.error(str(exc))
        st.stop()
    finally:
        os.unlink(caminho)
    novos = [md.record_dict(r) for r in lidos]

    st.markdown("**Save this table to the library**")
    st.caption("The table is saved with all its records (repeated keys included) and its "
               "title appears in the PBEV INMETRO library at once, even if the associations "
               "are not complete; it is not adopted in the application until you adopt it. "
               "Each market vehicle receives a recommendation: the record that matches its "
               "association in the adopted table (Previous, with an alert when "
               "it does not make sense) or the most similar record (Suggested). Review and "
               "change them above, at any time.")
    c1, c2 = st.columns(2)
    ano = c1.number_input("Year", min_value=2000, max_value=2100, step=1,
                          value=max([e["Year"] for e in biblioteca] or [2025]) + 1)
    versao = c2.text_input("Version (as published by Inmetro)", key="pbev_version")
    padrao_id = f"PBEV{int(ano)}" + (f"_{versao.strip().replace(' ', '')}"
                                     if versao.strip() else "")
    c3, c4 = st.columns(2)
    titulo = c3.text_input("Title", value=f"PBEV INMETRO {int(ano)}"
                           + (f" {versao.strip()}" if versao.strip() else "")
                           + f" ({up.name})", key="pbev_new_title")
    novo_id = c4.text_input("Edition ID", value=padrao_id, key="pbev_new_id")
    if st.button("Save to the library", key="pbev_save_ed", type="primary"):
        try:
            with master.reference_write_conn() as wconn:
                res = md.save_pbev_edition(wconn, novo_id.strip(), int(ano), lidos,
                                           versao.strip() or None,
                                           fonte=f"PBEV/INMETRO, file {up.name}",
                                           titulo=titulo)
        except ValueError as exc:
            st.error(str(exc))
        else:
            st.session_state["pbev_msg"] = (
                f"'{titulo}' saved to the library: {res['records']} records, "
                f"{res['suggested']} associations recommended. On Streamlit Cloud the disk is "
                "temporary: commit the reference base to publish it.")
            st.session_state["pbev_select_next"] = novo_id.strip()
            st.rerun()

    dup = md.duplicate_keys(lidos)
    with master.reference_conn() as conn:
        dif = md.diff_pbev(conn, lidos, edicao)
    st.markdown(f"**Compared with: {titulos[edicao]}**")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Records in the file", len(lidos))
    c2.metric("Added", len(dif["added"]))
    c3.metric("Removed", len(dif["removed"]))
    c4.metric("Energy use changed", len(dif["changed"]))
    st.caption(f"{len(dup)} keys repeat in the file (brand, model, version, engine, "
               "transmission). Names are compared after normalisation; spelling edits appear "
               "as one added and one removed.")
    por_chave_novo = {md.record_key(r): r for r in novos}
    por_chave_base = {md.record_key(r): r for r in registros}
    tab_f, tab_a, tab_r, tab_c = st.tabs(["All records in the file", "Added", "Removed",
                                          "Changed"])
    with tab_f:
        st.dataframe(records_frame(novos, todas), hide_index=True, use_container_width=True)
    with tab_a:
        st.dataframe(records_frame([por_chave_novo[k] for k in dif["added"]], todas),
                     hide_index=True, use_container_width=True)
    with tab_r:
        st.dataframe(records_frame([por_chave_base[k] for k in dif["removed"]], todas),
                     hide_index=True, use_container_width=True)
    with tab_c:
        mud = records_frame([por_chave_novo[k] for k in dif["changed"]], todas)
        mud.insert(len(mud.columns), "Energy use in the chosen table (MJ/km)",
                   [por_chave_base[k].get("ConsumoEnergetico_MJ_km") for k in dif["changed"]])
        mud.insert(len(mud.columns), "Energy use in the file (MJ/km)",
                   [por_chave_novo[k].get("ConsumoEnergetico_MJ_km") for k in dif["changed"]])
        st.dataframe(mud, hide_index=True, use_container_width=True)
