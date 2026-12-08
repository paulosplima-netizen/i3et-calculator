"""Índice das entradas do cálculo para a T04 (ajuste do teste do B6, 08/12/2026).

A T04 continua sendo o lugar de todos os parâmetros escalares (P30). Este módulo diz, para
cada um, em que outras telas ele também aparece ("Also on"), e monta o quadro das entradas
em forma de tabela, que têm editor próprio ("Other inputs of this analysis"). Só consulta:
não grava nada.

Blocos:
    PI1  telas que mostram cada parâmetro de P30
    PI2  entradas tabeladas da análise, com a escolha atual e o atalho
"""

from __future__ import annotations

import functools
import os
import re
import sqlite3

import pandas as pd

from ui import navigation

#: telas que só listam parâmetros (não contam como "também em")
_IGNORAR = {"T04", "T48"}
#: telas que leem os parâmetros dos combustíveis pela P41 (não citam o IDCP no código)
_TELAS_P41 = ("T26", "T27")
_P41_COLS = ("MJIDCP", "GHGIDCP", "GHGRatioIDCP", "ShareIDCP")


# --------------------------------------------------------------------------
# BLOCO PI1 -- telas de cada parâmetro
#   Lê o código de cada tela do menu e procura os IDCP citados entre aspas; os dos
#   combustíveis vêm da P41 (T26, T27).
# --------------------------------------------------------------------------
@functools.lru_cache(maxsize=4)
def _scan(repo: str, ids: frozenset) -> dict[str, tuple[str, ...]]:
    onde: dict[str, list[str]] = {}
    for code, (path, *_r) in navigation.SCREENS.items():
        if code in _IGNORAR:
            continue
        try:
            texto = open(os.path.join(repo, path), encoding="utf-8").read()
        except OSError:
            continue
        for m in set(re.findall(r'"([A-Z][A-Z0-9_]*)"', texto)) & ids:
            onde.setdefault(m, []).append(code)
    return {k: tuple(sorted(v)) for k, v in onde.items()}


def also_on(conn: sqlite3.Connection, repo: str) -> dict[str, tuple[str, ...]]:
    ids = frozenset(r[0] for r in conn.execute("SELECT IDCP FROM P30_ControlParam"))
    out = {k: list(v) for k, v in _scan(repo, ids).items()}
    if conn.execute("SELECT name FROM sqlite_master WHERE name = 'P41_VehicleFuel'").fetchone():
        cols = ", ".join(_P41_COLS)
        for row in conn.execute(f"SELECT {cols} FROM P41_VehicleFuel"):
            for idcp in row:
                if idcp in ids:
                    out.setdefault(idcp, [])
                    out[idcp] += [t for t in _TELAS_P41 if t not in out[idcp]]
    return {k: tuple(sorted(v)) for k, v in out.items()}


# --------------------------------------------------------------------------
# BLOCO PI2 -- entradas tabeladas da análise
# --------------------------------------------------------------------------
def _um(conn, sql, args=()):
    try:
        r = conn.execute(sql, args).fetchone()
    except sqlite3.Error:
        return None
    return r[0] if r else None


def other_inputs(conn: sqlite3.Connection, ida: int) -> pd.DataFrame:
    """Uma linha por entrada tabelada: o que é, a escolha da análise, o que o usuário criou
    ou alterou, e a tela de edição."""
    cur = conn.execute("SELECT * FROM D06_Analysis WHERE IDA = ?", (ida,))
    a = dict(zip([d[0] for d in cur.description], cur.fetchone()))
    veics = [r[0] for r in conn.execute("SELECT IDV FROM D07_AnalysisVehicle WHERE IDA = ?",
                                        (ida,))]
    mpv = _um(conn, "SELECT DsMPV FROM P05_MassParamVersion WHERE IDMPV = ?", (a["IDMPV"],))

    def n(sql, args=()):
        v = _um(conn, sql, args)
        return f"{v} of yours" if v else "none of yours"

    linhas = [
        ("Fuel scenario of the analysis (blends and well-to-wheel factors)",
         a["FuelScenario"], "blend shares and factors on T26 and T27", "T26"),
        ("Test norm (driving cycles)", a["TestNorm"], "cycles second by second", "T19"),
        ("Daily distance curve (utility factor)", a["DistanceCurve"], "—", "T28"),
        ("Emission factor list", a["IDEFV"], n("SELECT COUNT(*) FROM D04_UserEFVersion"),
         "T15"),
        ("Mass estimation parameters (43 subsystems)",
         f"{a['IDMPV']} · {mpv}" if mpv else str(a["IDMPV"]),
         n("SELECT COUNT(*) FROM D20_UserMassParamVersion"), "T13"),
        ("Material recipes", "by powertrain and size",
         n("SELECT COUNT(*) FROM D13_UserRecipe"), "T14"),
        ("Assembly GHG version", a["IDAPV"],
         n("SELECT COUNT(*) FROM D17_UserAssemblyVersion"), "T46"),
        ("Battery models", "by chemistry", n("SELECT COUNT(*) FROM D15_UserBatteryModel"),
         "T46"),
        ("Maintenance items and replacements", "by km",
         n("SELECT COUNT(*) FROM D10_MaintenanceScenario WHERE IDA = ?", (ida,)), "T16"),
        ("End of life", a.get("EoLMethod") or "—", "—", "T17"),
        ("Combined power rule", a["CombinedPowerRule"],
         n("SELECT COUNT(*) FROM D12_CombinedPowerOverride WHERE IDA = ?", (ida,)), "T03"),
        ("Vehicle parameters of the analysis cases", f"{len(veics)} vehicles",
         "dimensions, power, mass and battery of each case", "T10"),
        ("Lightweighting scenario", "on" if a["LightweightingOn"] else "off",
         "shares, ratios and costs: parameters above (M5)", "T32"),
        ("Lightweight materials library", "45 materials", "—", "T33"),
    ]
    return pd.DataFrame(linhas, columns=["Input", "Choice of this analysis",
                                         "Created or edited", "Screen"])
