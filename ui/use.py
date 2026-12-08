"""Apoio comum às telas do M4 (B4): T26 a T31. Sem lógica de cálculo.

Blocos:
    UU1  parâmetros efetivos (análise escolhida ou valores de referência)
    UU2  rodada com resultados do M4 (C23 a C27)
    UU3  rótulos
"""

from __future__ import annotations

import json
import sqlite3

import streamlit as st

from core import control_params
from core import fuels as fu
from core import sizing as sz
from core import use_run
from ui import energy, flow, state

# --------------------------------------------------------------------------
# BLOCO UU1 -- parâmetros efetivos
# --------------------------------------------------------------------------


def params(conn: sqlite3.Connection, ida: int | None) -> tuple[sz.Params, dict]:
    """(valores efetivos, origem de cada um). Sem análise: os valores de referência."""
    if ida is None:
        p = sz.params_from_base(conn)
        return p, {k: "Reference" for k in p.values}
    prof = conn.execute("SELECT ParamProfile FROM D06_Analysis WHERE IDA = ?",
                        (ida,)).fetchone()[0]
    eff = control_params.effective_values(conn, ida, prof)
    return (sz.Params({k: (e.value if e.value is not None else e.text) for k, e in eff.items()}),
            {k: e.source for k, e in eff.items()})


def reading(key: str) -> tuple[str, int | None]:
    """(arquivo lido, análise). Com projeto aberto e análise, os valores adotados nela; sem
    projeto, a base de referência e os valores de referência (as telas de dados abrem sem
    projeto)."""
    path = energy.reading_path()
    if not state.project_path():
        st.caption("No project open: reference values.")
        return path, None
    with flow.connect(path) as conn:
        if not flow.analyses(conn):
            return path, None
        return path, flow.pick_analysis(conn, key=key)


# --------------------------------------------------------------------------
# BLOCO UU2 -- rodada com o M4
# --------------------------------------------------------------------------
def b4_runs(conn: sqlite3.Connection, ida: int) -> list[str]:
    return [r[0] for r in conn.execute(
        "SELECT DISTINCT r.RunID FROM D09_Run r JOIN C23_UtilityFactor c USING (RunID) "
        "WHERE r.IDA = ? ORDER BY r.RunSeq", (ida,))]


def pick_b4_run(conn: sqlite3.Connection) -> tuple[int, str] | None:
    ida = flow.pick_analysis(conn)
    if ida is None:
        return None
    rodadas = b4_runs(conn, ida)
    if not rodadas:
        st.info("This analysis has no run with the use-phase module (M4) yet: it was frozen "
                "before version 0.14. Freeze and run it again on T41.")
        return None
    rid = st.selectbox("Run", rodadas, index=len(rodadas) - 1, key="b4_run",
                       format_func=flow.run_format(conn, ida))
    return ida, rid


# --------------------------------------------------------------------------
# BLOCO UU3 -- rótulos
# --------------------------------------------------------------------------
def fuel_names(conn: sqlite3.Connection, rid: str | None = None,
               p: sz.Params | None = None) -> dict[str, str]:
    """Rótulos dos energéticos com o teor das misturas: o congelado na rodada `rid`, os
    valores `p` ou, sem nenhum dos dois, os de referência."""
    if rid is not None:
        snap = json.loads(conn.execute("SELECT InputSnapshot FROM D09_Run WHERE RunID = ?",
                                       (rid,)).fetchone()[0])
        p = use_run.params(snap)
    if p is None:
        p = sz.params_from_base(conn)
    return fu.labels(fu.load_rules(conn), p)


cases = energy.cases
show = energy.show
