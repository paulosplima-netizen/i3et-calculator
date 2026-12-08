"""Apoio comum às telas do M6 (B6): T34, T35 e T45. Sem lógica de cálculo.

Blocos:
    UL1  rodada com resultados do M6 (C29 a C31)
    UL2  moeda de exibição (US$ ou R$ pelo câmbio congelado)
    UL3  custo acumulado descontado e anos de compensação
"""

from __future__ import annotations

import json
import sqlite3

import altair as alt
import pandas as pd
import streamlit as st

from core import formatting as fm
from core import lcc
from core import use_phase as up
from core import use_run
from ui import flow


# --------------------------------------------------------------------------
# BLOCO UL1 -- rodada com o M6
# --------------------------------------------------------------------------
def b6_runs(conn: sqlite3.Connection, ida: int) -> list[str]:
    if conn.execute("SELECT name FROM sqlite_master WHERE name = 'C31_LifeCycleCost'"
                    ).fetchone() is None:
        return []
    return [r[0] for r in conn.execute(
        "SELECT DISTINCT r.RunID FROM D09_Run r JOIN C31_LifeCycleCost c USING (RunID) "
        "WHERE r.IDA = ? ORDER BY r.RunSeq", (ida,))]


def pick_b6_run(conn: sqlite3.Connection, key: str = "b6_run") -> tuple[int, str] | None:
    ida = flow.pick_analysis(conn)
    if ida is None:
        return None
    rodadas = b6_runs(conn, ida)
    if not rodadas:
        st.info("This analysis has no run with the life-cycle cost module (M6) yet: it was "
                "frozen before version 0.16. Freeze and run it again on T41 or T03.")
        return None
    rid = st.selectbox("Run", rodadas, index=len(rodadas) - 1, key=key,
                       format_func=flow.run_format(conn, ida))
    return ida, rid


def run_params(conn: sqlite3.Connection, rid: str):
    snap = json.loads(conn.execute("SELECT InputSnapshot FROM D09_Run WHERE RunID = ?",
                                   (rid,)).fetchone()[0])
    p = use_run.params(snap)
    return p, lcc.cost_params(p)


# --------------------------------------------------------------------------
# BLOCO UL2 -- moeda
# --------------------------------------------------------------------------
def currency(cp: lcc.CostParams, key: str, f: fm.Format = fm.DEFAULT) -> tuple[str, float]:
    """(símbolo, multiplicador sobre US$). O cálculo é em US$, como a planilha; R$ usa o
    câmbio congelado na rodada (F153)."""
    moeda = st.radio("Currency", ["US$", "R$"], horizontal=True, key=key,
                     help=f"Calculated in US$, as the i3ET; R$ at the frozen exchange rate "
                          f"({fm.fmt(cp.exchange, 'money', f)} R$/US$, parameter F153).")
    return moeda, (cp.exchange if moeda == "R$" else 1.0)


def chart_locale(chart, f: fm.Format):
    """Separadores do formato do projeto (T47) nos eixos e dicas dos gráficos."""
    return chart.configure(locale=alt.Locale(number=dict(
        decimal=f.decimal_sep, thousands=f.thousands_sep, grouping=[3], currency=["", ""])))


def d3(qclass: str, f: fm.Format) -> str:
    """Formato d3 (eixos e dicas) com as casas decimais da classe no formato do projeto."""
    d = f.decimals.get(qclass)
    return ",.10~g" if d is None else f",.{d}f"


# --------------------------------------------------------------------------
# BLOCO UL3 -- custo acumulado descontado
# --------------------------------------------------------------------------
def cumulative_cost(c30: pd.DataFrame, discount: float) -> pd.DataFrame:
    """Custo acumulado descontado por ano: VP(ano 0..t) da coluna TotalUSD."""
    d = c30.sort_values("Year").copy()
    d["PV"] = d["TotalUSD"] / (1 + discount) ** d["Year"]
    d["CumulativeUSD"] = d.groupby(["IDCase", "IDVF"])["PV"].cumsum()
    return d


def payback(curvas: dict[str, pd.DataFrame]) -> list[dict]:
    """Anos (interpolados) em que a curva acumulada de uma motorização passa a ficar abaixo
    da de outra; mesma conta das emissões da T31 (core.use_phase.crossings)."""
    conv = {k: [dict(Km=float(r.Year), Year=float(r.Year), CumulativeKg=float(r.CumulativeUSD))
                for r in v.sort_values("Year").itertuples()] for k, v in curvas.items()}
    return up.crossings(conv)
