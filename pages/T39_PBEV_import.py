"""T39 · PBEV import (master only).

Shows the PBEV/INMETRO editions in the reference base, the records of each edition and the
association of each market vehicle to one PBEV record per edition. A new edition (the PDF
published by Inmetro) is imported, compared with the base and saved; saving suggests the
associations by name similarity, among records whose propulsion type fits the vehicle's
powertrain, and the master confirms or changes them (decision of 03/12/2026). Source:
PBEV/INMETRO (Creative Commons BY-ND 3.0; cite the source and the edition).

Blocks:
    T39.1  editions in the reference base
    T39.2  records of an edition (main columns, or all of them)
    T39.3  market vehicles x PBEV records (suggest, choose, save)
    T39.4  import a new edition: compare with the base and save
"""

from __future__ import annotations

import os
import tempfile

import pandas as pd
import streamlit as st

from core import market_data as md
from ui import flow, master

flow.begin("PBEV import", needs_project=False)
master.require_master("PBEV import")

st.caption("Source: Programa Brasileiro de Etiquetagem Veicular (PBEV), INMETRO. Cite the "
           "source and the edition whenever these data are used.")


def records_frame(registros: list[dict], todas: bool) -> pd.DataFrame:
    """Records as a table: the main columns, or all of them (main ones first)."""
    colunas = md.PBEV_MAIN_FIELDS + ([c for c in md.PBEV_FIELD_NAMES
                                      if c not in md.PBEV_MAIN_FIELDS] if todas else [])
    df = pd.DataFrame(registros, columns=(["IDPBR"] if todas else []) + colunas)
    return df.rename(columns=md.PBEV_LABELS)


# --------------------------------------------------------------------------
# BLOCK T39.1 -- editions in the reference base
# --------------------------------------------------------------------------
with master.reference_conn() as conn:
    ed = pd.read_sql_query("SELECT IDPBE AS Edition, EditionYear AS Year, EditionVersion AS "
                           "Version, RecordCount AS Records, ImportedAt AS Imported, "
                           "SourcePBE AS Source FROM P36_PBEVEdition "
                           "ORDER BY EditionYear DESC, ImportedAt DESC, IDPBE", conn)
st.subheader("Editions in the reference base")
st.dataframe(ed, hide_index=True, use_container_width=True)

todas = st.checkbox("Show all columns", key="pbev_all_cols",
                    help="Off: category, brand, model, version, engine and propulsion type. "
                         "On: every column of the PBEV table.")

# --------------------------------------------------------------------------
# BLOCK T39.2 -- records of an edition
# --------------------------------------------------------------------------
st.subheader("PBEV table")
edicao = st.selectbox("Edition", ed["Edition"].tolist(), key="pbev_edition")
with master.reference_conn() as conn:
    registros = md.pbev_records(conn, edicao)
filtro = st.text_input("Filter by brand or model", key="pbev_filter")
vistos = [r for r in registros
          if not filtro or md.norm(filtro) in md.norm(f"{r['Brand']} {r['Model']}")]
st.caption(f"{len(vistos)} of {len(registros)} records.")
st.dataframe(records_frame(vistos, todas), hide_index=True, use_container_width=True)

# --------------------------------------------------------------------------
# BLOCK T39.3 -- market vehicles x PBEV records
# --------------------------------------------------------------------------
st.subheader("Market vehicles × PBEV records")
st.caption("Each market vehicle is associated with one record of the edition. Origin: "
           "Workbook (the association in the Excel model), Suggested (proposed by the import, "
           "by name similarity among records whose propulsion type fits the powertrain) or "
           "Master (chosen here).")
with master.reference_conn() as conn:
    assoc = md.associations(conn, edicao)
tab = pd.DataFrame([{"Market vehicle": a["DsMV"], "Powertrain": a["IDVPT"],
                     "PBEV record": a["Record"] or "—", "Origin": a["LinkOrigin"] or "—",
                     "Similarity": a["Similarity"]} for a in assoc])
cont = tab["Origin"].value_counts().to_dict()
st.caption(f"{len(assoc)} market vehicles: "
           + ", ".join(f"{cont.get(o, 0)} {o}" for o in md.LINK_ORIGINS)
           + f", {cont.get('—', 0)} without association.")
st.dataframe(tab, hide_index=True, use_container_width=True)

sem = [a for a in assoc if a["LinkOrigin"] is None]
if sem and st.button(f"Suggest associations for the {len(sem)} vehicles without one",
                     key="pbev_suggest"):
    with master.reference_write_conn() as wconn:
        n = md.write_suggestions(wconn, edicao)
    st.success(f"{n} association(s) suggested. Review them below; vehicles with no similar "
               "record stay without association.")
    st.rerun()

st.markdown("**Choose the PBEV record of a market vehicle**")
rotulos = {a["IDMV"]: f"{a['DsMV']} ({a['IDVPT']})"
           + (f" — {a['LinkOrigin']}" if a["LinkOrigin"] else " — no association")
           for a in assoc}
idmv = st.selectbox("Market vehicle", list(rotulos), format_func=rotulos.get,
                    key="pbev_mv")
atual = next(a for a in assoc if a["IDMV"] == idmv)
qualquer = st.checkbox("List records of any propulsion type", key="pbev_any",
                       help="Off: only records whose propulsion type fits the powertrain.")
ordem = md.ranked_records(atual, registros, so_compativeis=not qualquer)
opcoes = [None] + [r["IDPBR"] for _, r in ordem]
sims = {r["IDPBR"]: s for s, r in ordem}
nomes = {r["IDPBR"]: md.record_label(r) for _, r in ordem}
indice = opcoes.index(atual["IDPBR"]) if atual["IDPBR"] in opcoes else 0
escolhido = st.selectbox(
    "PBEV record (most similar first)", opcoes, index=indice, key=f"pbev_rec_{idmv}",
    format_func=lambda i: "— no PBEV record for this vehicle —" if i is None
    else f"{nomes[i]}   ·  similarity {sims[i]:.2f}")
nota = st.text_input("Note (optional)", value=atual["NotesLink"] or "", key=f"pbev_note_{idmv}")
if st.button("Save association", key="pbev_save_link"):
    with master.reference_write_conn() as wconn:
        md.save_association(wconn, idmv, edicao, escolhido, "Master",
                            sims.get(escolhido) if escolhido is not None else None,
                            nota or None)
    st.success("Association saved. On Streamlit Cloud the disk is temporary: commit the "
               "reference base to publish it to other users.")
    st.rerun()

# --------------------------------------------------------------------------
# BLOCK T39.4 -- import a new edition
# --------------------------------------------------------------------------
st.subheader("Import a new edition")
up = st.file_uploader("PBEV table (PDF from Inmetro)", type=["pdf"], key="pbev_pdf")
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
    dup = md.duplicate_keys(lidos)
    with master.reference_conn() as conn:
        dif = md.diff_pbev(conn, lidos, edicao)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Records in the file", len(lidos))
    c2.metric(f"Added vs {edicao}", len(dif["added"]))
    c3.metric(f"Removed vs {edicao}", len(dif["removed"]))
    c4.metric("Energy use changed", len(dif["changed"]))
    st.caption(f"{len(dup)} keys repeat in the file (brand, model, version, engine, "
               "transmission); all records are kept when the edition is saved. Names are "
               "compared after normalisation; spelling edits appear as one added and one "
               "removed.")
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
        mud.insert(len(mud.columns), f"Energy use in {edicao} (MJ/km)",
                   [por_chave_base[k].get("ConsumoEnergetico_MJ_km") for k in dif["changed"]])
        mud.insert(len(mud.columns), "Energy use in the file (MJ/km)",
                   [por_chave_novo[k].get("ConsumoEnergetico_MJ_km") for k in dif["changed"]])
        st.dataframe(mud, hide_index=True, use_container_width=True)

    st.markdown("**Save this edition to the reference base**")
    c1, c2, c3 = st.columns(3)
    ano = c1.number_input("Year", min_value=2000, max_value=2100, step=1,
                          value=int(ed["Year"].max()) + 1 if len(ed) else 2026)
    versao = c2.text_input("Version (as published by Inmetro)", key="pbev_version")
    novo_id = c3.text_input("Edition ID", value=f"PBEV{int(ano)}"
                            + (f"_{versao.strip().replace(' ', '')}" if versao.strip() else ""))
    st.caption("Saving keeps every record of the file (repeated keys included) and suggests "
               "the association of each market vehicle with a record of the new edition; "
               "review the suggestions in 'Market vehicles × PBEV records'. The other "
               "editions and their associations do not change.")
    if st.button("Save edition to the reference base", key="pbev_save_ed"):
        try:
            with master.reference_write_conn() as wconn:
                res = md.save_pbev_edition(wconn, novo_id.strip(), int(ano), lidos,
                                           versao.strip() or None,
                                           fonte=f"PBEV/INMETRO, file {up.name}")
        except ValueError as exc:
            st.error(str(exc))
        else:
            st.success(f"Edition {novo_id} saved: {res['records']} records, "
                       f"{res['suggested']} associations suggested. On Streamlit Cloud the "
                       "disk is temporary: commit the reference base to publish it.")
