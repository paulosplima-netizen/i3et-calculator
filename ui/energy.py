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
    rid = st.selectbox("Run", rodadas, index=len(rodadas) - 1, key="b3_run")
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
def show(df: pd.DataFrame, classes: dict[str, str], f: fm.Format,
         names: dict[str, str] | None = None, *, index: bool = False) -> None:
    """st.dataframe com unidades e casas decimais do formato do projeto."""
    names = names or {}
    proprias = {c: q for c, q in classes.items() if q in fm.CLASSES}
    out = fm.frame(df, proprias, f)
    cfg = {}
    for col, q in classes.items():
        if col not in out.columns:
            continue
        if q == "integer":
            opc = {"format": "%.0f"}
        elif q == "sci":
            opc = {"format": "%.2e"}
        else:
            opc = fm.column_format(q, f)
        cfg[names.get(col, col)] = st.column_config.NumberColumn(**opc)
    st.dataframe(out.rename(columns=names), hide_index=not index, use_container_width=True,
                 column_config=cfg or None)
