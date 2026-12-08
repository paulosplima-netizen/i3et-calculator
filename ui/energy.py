"""Apoio comum às telas do M3 (B3): T19 a T25 e T44. Sem lógica de cálculo.

Blocos:
    UE1  base de leitura (o projeto aberto ou, sem projeto, a base de referência)
    UE2  rodada com resultados do M3 (C17 a C22) da análise escolhida
    UE3  rótulos dos casos
    UE4  tabelas no formato de exibição do projeto (T47)
"""

from __future__ import annotations

import sqlite3

import pandas as pd
import streamlit as st

from core import formatting as fm
from ui import flow, state

POWERTRAINS = ["ICEV", "HEV", "SHEV", "PHEV", "SPHEV", "BEV"]


# --------------------------------------------------------------------------
# BLOCO UE1 -- base de leitura
# --------------------------------------------------------------------------
def reading_path() -> str:
    """O projeto aberto; sem projeto, a base de referência (só leitura)."""
    return state.project_path() or state.reference_db_path()


# --------------------------------------------------------------------------
# BLOCO UE2 -- rodada com resultados do M3
# --------------------------------------------------------------------------
def b3_runs(conn: sqlite3.Connection, ida: int) -> list[str]:
    return [r[0] for r in conn.execute(
        "SELECT DISTINCT r.RunID FROM D09_Run r JOIN C22_EqualizationLog c USING (RunID) "
        "WHERE r.IDA = ? ORDER BY r.RunSeq", (ida,))]


def pick_b3_run(conn: sqlite3.Connection) -> tuple[int, str] | None:
    """Análise e rodada com equalização calculada. Explica e devolve None quando não há."""
    ida = flow.pick_analysis(conn)
    if ida is None:
        return None
    rodadas = b3_runs(conn, ida)
    if not rodadas:
        st.info("This analysis has no run with the energy module yet. Create an equalized "
                "comparison (EC) with sizing **Calculated by the energy module (M3)** on "
                "T03, then freeze and run it on T41.")
        return None
    rid = st.selectbox("Run", rodadas, index=len(rodadas) - 1, key="b3_run",
                       format_func=flow.run_format(conn, ida))
    return ida, rid


# --------------------------------------------------------------------------
# BLOCO UE3 -- casos
# --------------------------------------------------------------------------
def cases(conn: sqlite3.Connection, ida: int) -> pd.DataFrame:
    return pd.read_sql_query(
        "SELECT IDCase, CaseKey, CaseRole, IDVPT AS Powertrain, SizingOrigin "
        "FROM D07_AnalysisVehicle WHERE IDA = ? ORDER BY IDCase", conn, params=(ida,))


# --------------------------------------------------------------------------
# BLOCO UE4 -- tabelas no formato de exibição do projeto (T47)
#   classes: {coluna: classe de grandeza de core.formatting}; duas classes só desta
#   camada: "integer" (sem casas) e "sci" (notação científica, variações relativas).
# --------------------------------------------------------------------------
def _text(q: str, f: fm.Format):
    """Função que escreve um valor já escalado com as casas e os separadores da T47."""
    def escreve(v):
        if v is None or (isinstance(v, float) and v != v):
            return "—"
        if q == "integer":
            return fm._swap(f"{float(v):,.0f}", f)
        if q == "sci":
            return fm._swap(f"{float(v):.2e}", f)
        return fm.fmt(v, q, f, convert=False)
    return escreve


def show(df: pd.DataFrame, classes: dict[str, str], f: fm.Format,
         names: dict[str, str] | None = None, *, index: bool = False,
         all_rows: bool = False) -> None:
    """st.dataframe com unidades, casas decimais e separador de milhares do formato do
    projeto. Os valores continuam numéricos (a ordenação por coluna segue o número); só o
    texto exibido é formatado. `all_rows` mostra todas as linhas sem barra de rolagem."""
    names = names or {}
    proprias = {c: q for c, q in classes.items() if q in fm.CLASSES}
    out = fm.frame(df, proprias, f).rename(columns=names)
    fmts = {names.get(c, c): _text(q, f) for c, q in classes.items()
            if c in df.columns and pd.api.types.is_numeric_dtype(out[names.get(c, c)])}
    altura = (len(out) + 1) * 35 + 3 if all_rows else None
    st.dataframe(out.style.format(fmts), hide_index=not index, use_container_width=True,
                 height=altura)
