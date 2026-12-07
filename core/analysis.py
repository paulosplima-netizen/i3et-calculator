"""Analise: casos e veiculos do projeto (Fase A, passo 4).

Cria a configuracao (D06), os casos (D07) e, para cada caso, o veiculo (D01),
seus parametros (D03) e a alternativa de avaliacao (D02).

    EC  comparacao equalizada: seis casos, um por motorizacao. Para as
        configuracoes gravadas na planilha (SELEÇÃO da categoria) o
        dimensionamento vem do bloco auxiliar (P52, conjunto MV_AUX), com
        SizingOrigin = ExcelReference. Com outro ICEV de referencia, so o caso
        REF e calculavel; os demais ficam Pending ate o M3.
        B3 (0.13): com cfg['sizing'] = 'Calculated' (padrao, decisao 2 do autor de
        06/12/2026), as cinco motorizacoes equalizadas sao dimensionadas pelo M3
        (SizingOrigin = Calculated) com qualquer ICEV de referencia; o gravado na
        planilha fica para comparacao (cfg['sizing'] = 'ExcelReference').
    FC  comparacao livre: de 1 a `max_cases` casos, parametros do catalogo
        (P26/P27), SizingOrigin = Manufacturer.

A receita de materiais e escolha do usuario, entre as da motorizacao e do porte
(SHEV usa as do HEV; SPHEV, as do PHEV, como a planilha).

Blocos:
    AN1  criar EC
    AN2  criar FC
    AN3  gerar casos em D01 a D03
    AN4  receitas oferecidas

Este modulo nao importa streamlit.
"""

from __future__ import annotations

import sqlite3

from core.params import HYBRID_COMBINATION

#: Ordem das motorizacoes em EC.
EC_ORDER = ("ICEV", "HEV", "SHEV", "PHEV", "SPHEV", "BEV")

#: Motorizacao cujas receitas a planilha usa quando a propria nao tem.
RECIPE_SOURCE = {"SHEV": "HEV", "SPHEV": "PHEV"}

#: Parametros de veiculo que o nucleo calcula (P07.ParamClass End ou Res).
_COMPUTED_CLASSES = ("End", "Res")

_VP_MAX = 40       # IDVP 2 a 40 vem da planilha; 41 e 42 sao do nucleo
BATTERY_IDVP = 32

#: Parametros de carroceria e geometria: iguais nas seis configuracoes gravadas de cada
#: categoria (conferido nas 36 do bloco auxiliar). Numa EC calculada com outro ICEV de
#: referencia, vem do veiculo de referencia; os da motorizacao vem da configuracao gravada.
BODY_IDVP = frozenset({6, 7, 8, 9, 10, 11, 12, 13, 14, 27, 28})

#: Fontes do dimensionamento em EC (cfg['sizing']).
SIZING_SOURCES = ("Calculated", "ExcelReference")


# --------------------------------------------------------------------------
# BLOCO AN4 -- receitas oferecidas
#   Devolve : IDs de P15 da motorizacao do caso (as do HEV para SHEV, as do PHEV
#             para SPHEV), com as da mesma carroceria e porte primeiro.
# --------------------------------------------------------------------------
def recipes_for(conn: sqlite3.Connection, idvpt: str, idvdt: str | None = None,
                idvs: str | None = None) -> list[str]:
    pt = RECIPE_SOURCE.get(idvpt, idvpt)
    rows = conn.execute(
        "SELECT IDVMR, IDVDT, IDVS FROM P15_VehicleMaterialRecipe WHERE IDVPT = ? "
        "ORDER BY IDVMR", (pt,)).fetchall()
    if conn.execute("SELECT name FROM sqlite_master WHERE name = 'D13_UserRecipe'").fetchone():
        from . import user_recipes
        validas = set(user_recipes.valid_ids(conn))
        rows += [r for r in conn.execute(
            "SELECT IDVMRU, IDVDT, IDVS FROM D13_UserRecipe WHERE IDVPT = ? ORDER BY IDVMRU",
            (pt,)) if r[0] in validas]
    rows.sort(key=lambda r: (r[1] != idvdt, r[2] != idvs, r[0]))
    return [r[0] for r in rows]


# --------------------------------------------------------------------------
# BLOCO AN3 -- gerar casos
#   Cria D01, D03 e D02 de um veiculo. Devolve (IDV, IDEA).
# --------------------------------------------------------------------------
# --------------------------------------------------------------------------
# BLOCO AN4 -- receita de materiais por caso (B0, item 5)
#   Le      : D07, D01, D02, P15.
#   Faz     : `case_recipe_options` lista as receitas oferecidas ao caso (as da
#             motorizacao; SHEV usa as do HEV e SPHEV as do PHEV, na ordem de
#             `recipes_for`); `set_recipe` grava a escolha em D02.IDVMR. Rodadas ja
#             congeladas nao mudam: a proxima rodada congela a nova escolha.
# --------------------------------------------------------------------------
def _case_vehicle(conn, ida: int, idcase: int):
    row = conn.execute(
        "SELECT a.IDV, a.IDVPT, v.IDVDT, v.IDVS FROM D07_AnalysisVehicle a "
        "JOIN D01_Vehicle v USING (IDV) WHERE a.IDA = ? AND a.IDCase = ?",
        (ida, idcase)).fetchone()
    if row is None:
        raise ValueError(f"Case {idcase} does not exist in analysis {ida}")
    return row


def case_recipe(conn: sqlite3.Connection, ida: int, idcase: int) -> str | None:
    idv = _case_vehicle(conn, ida, idcase)[0]
    row = conn.execute("SELECT IDVMR FROM D02_EvaluationAlternative WHERE IDV = ?",
                       (idv,)).fetchone()
    return row[0] if row else None


def case_recipe_options(conn: sqlite3.Connection, ida: int, idcase: int) -> list[str]:
    _, pt, dt, vs = _case_vehicle(conn, ida, idcase)
    options = recipes_for(conn, pt, dt, vs)
    current = case_recipe(conn, ida, idcase)
    return options if current in options or current is None else [current, *options]


def set_recipe(conn: sqlite3.Connection, ida: int, idcase: int, idvmr: str) -> None:
    idv = _case_vehicle(conn, ida, idcase)[0]
    if idvmr not in case_recipe_options(conn, ida, idcase):
        raise ValueError(f"Recipe {idvmr} is not offered for case {idcase}")
    conn.execute("UPDATE D02_EvaluationAlternative SET IDVMR = ? WHERE IDV = ?", (idvmr, idv))


def _computed_idvps(conn: sqlite3.Connection) -> set[int]:
    return {r[0] for r in conn.execute(
        "SELECT IDVP FROM P07_VehicleParam WHERE ParamClass IN (?, ?)", _COMPUTED_CLASSES)}


def _new_vehicle(conn, *, name, idvpt, idvdt, idvs, idlr, params, idvmr, d06,
                 informed: frozenset[int] = frozenset()) -> tuple[int, int]:
    idv = (conn.execute("SELECT COALESCE(MAX(IDV), 0) FROM D01_Vehicle").fetchone()[0]) + 1
    conn.execute("INSERT INTO D01_Vehicle (IDV, DsV, IDVPT, IDVDT, IDVS, IDLR, IsUserDefined) "
                 "VALUES (?,?,?,?,?,?,0)", (idv, name, idvpt, idvdt, idvs, idlr))
    computed = _computed_idvps(conn)
    for idvp, in conn.execute("SELECT IDVP FROM P07_VehicleParam ORDER BY IDVP"):
        val, txt = params.get(idvp, (0.0, None))
        if idvp == 41 and idvp not in params:
            val = 1.0 if idvpt in HYBRID_COMBINATION else 0.0   # existencia do modulo
        conn.execute("INSERT INTO D03_VehicleParamValue (IDV, IDVP, GC, GCText, IsCalculated) "
                     "VALUES (?,?,?,?,?)",
                     (idv, idvp, float(val or 0.0), txt,
                      int(idvp in computed and idvp not in informed)))
    conn.execute("INSERT INTO D02_EvaluationAlternative "
                 "(IDV, IDEA, IDMPV, IDVMR, IDEFV, IDAPV, Boundary) VALUES (1*?,1,?,?,?,?,?)",
                 (idv, d06["IDMPV"], idvmr, d06["IDEFV"], d06["IDAPV"], d06["Boundary"]))
    return idv, 1


def _market_params(conn, idmv: int) -> dict[int, tuple]:
    """Parametros de um veiculo de mercado como {IDVP: (valor, texto)}."""
    out = {}
    for idvp, val, txt in conn.execute(
            "SELECT m.IDVP, p.Value, p.ValueText FROM P27_MarketVehicleParam p "
            "JOIN P54_MarketParam m USING (IDMP) WHERE p.IDMV = ? AND m.IDVP IS NOT NULL "
            "AND m.IDVP <= ?", (idmv, _VP_MAX)):
        out[idvp] = (val or 0.0, txt)
    return out


#: Indicadores da tabela de saidas (Control Panel BP:BU, que le o M2 ET:EY) que sao
#: entradas do veiculo: P51.IDInd -> IDVP. A tabela de saidas e a gravacao de
#: referencia da rodada; o bloco auxiliar (MV_AUX) guarda outro estado, com
#: dimensionamento e bateria diferentes (docs/08, passo 5).
_OUTPUT_INPUTS = {"O10": 2, "O11": 3, "O13": 7, "O14": 8, "O15": 27, "O16": 14,
                  "O17": 31, "O19": 5}
_BATTERY_INDICATOR = "O18"


#: IDVP que a rodada gravada passa como informados: o motor de partida do M2
#: (0,03 x P_ICE) difere da equacao do M1 (0,04), e a planilha prevalece.
_RECORDED_INFORMED = frozenset({18})


def _recorded_params(conn, case_key: str) -> tuple[dict[int, tuple], str | None]:
    """Parametros gravados do caso e o nome da receita.

    Base: bloco auxiliar (P52, MV_AUX). Por cima, as entradas que o M2 usa de fato
    (M2_IN) e o dimensionamento e a bateria da tabela de saidas (CP_OUT_EC).
    """
    params, recipe = {}, None
    for idmp, val, txt in conn.execute(
            "SELECT IDMP, Value, ValueText FROM P52_ExcelReferenceValue "
            "WHERE RefSet = 'MV_AUX' AND CaseKey = ?", (case_key,)):
        if idmp is None:
            recipe = txt
        elif idmp <= _VP_MAX:
            params[idmp] = (val or 0.0, txt)
    for idmp, val, txt in conn.execute(
            "SELECT IDMP, Value, ValueText FROM P52_ExcelReferenceValue "
            "WHERE RefSet = 'M2_IN' AND CaseKey = ?", (case_key,)):
        if idmp is not None and idmp <= _VP_MAX and (val is not None or txt):
            params[idmp] = (val or 0.0, txt)
    for idind, val, txt in conn.execute(
            "SELECT IDInd, Value, ValueText FROM P52_ExcelReferenceValue "
            "WHERE RefSet = 'CP_OUT_EC' AND CaseKey = ?", (case_key,)):
        if idind in _OUTPUT_INPUTS and val is not None:
            params[_OUTPUT_INPUTS[idind]] = (val, None)
        elif idind == _BATTERY_INDICATOR and txt not in (None, "", "-"):
            params[BATTERY_IDVP] = (0.0, txt)
    return params, recipe


def _pick_recipe(conn, wanted: str | None, idvpt, idvdt, idvs) -> str:
    offered = recipes_for(conn, idvpt, idvdt, idvs)
    if not offered:
        raise ValueError(f"no material recipe for powertrain {idvpt}")
    if wanted and wanted in offered:
        return wanted
    sheet = conn.execute("SELECT 1 FROM P15_VehicleMaterialRecipe WHERE IDVMR = ?",
                         (wanted,)).fetchone() if wanted else None
    return wanted if sheet else offered[0]


def _insert_d06(conn, *, name, mode, idvc, idmv_ref, cfg) -> int:
    ida = conn.execute("SELECT COALESCE(MAX(IDA), 0) FROM D06_Analysis").fetchone()[0] + 1
    conn.execute(
        "INSERT INTO D06_Analysis (IDA, DsA, Mode, AnalysisType, IDVC, IDMVRef, FuelScenario, "
        "TestNorm, DistanceCurve, IDEFV, IDMPV, IDAPV, Boundary, SPHEVEco, LightweightingOn, "
        "ParamProfile, CombinedPowerRule) VALUES (?,?,?,'GHG_LCA_LCC',?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (ida, name, mode, idvc, idmv_ref, cfg["fuel"], cfg["norm"], cfg["curve"], cfg["idefv"],
         cfg["idmpv"], cfg["idapv"], cfg.get("boundary", "MAT_ASM"), int(cfg.get("sphev_eco", 0)),
         int(cfg.get("lightweighting", 0)), cfg.get("profile", "Expert"),
         cfg.get("power_rule", "Default")))
    return ida


def _d06(conn, ida) -> dict:
    cur = conn.execute("SELECT * FROM D06_Analysis WHERE IDA = ?", (ida,))
    return dict(zip([d[0] for d in cur.description], cur.fetchone()))


# --------------------------------------------------------------------------
# BLOCO AN1 -- criar EC
#   cfg : fuel, norm, curve, idefv, idmpv, idapv [, boundary, profile, power_rule,
#         sphev_eco]; recipes: {CaseKey: IDVMR} opcional (escolha do usuario).
#   Devolve : IDA.
# --------------------------------------------------------------------------
def create_ec(conn: sqlite3.Connection, name: str, idvc: str, cfg: dict, *,
              idmv_ref: int | None = None, recipes: dict[str, str] | None = None) -> int:
    recipes = recipes or {}
    cat = conn.execute("SELECT CaseDigit, IDMVSelecao FROM P29_VehicleCategory WHERE IDVC = ?",
                       (idvc,)).fetchone()
    if cat is None:
        raise KeyError(f"unknown category: {idvc}")
    digit, selecao = cat
    ref = idmv_ref or selecao
    recorded = ref == selecao
    ida = _insert_d06(conn, name=name, mode="EC", idvc=idvc, idmv_ref=ref, cfg=cfg)
    d06 = _d06(conn, ida)
    _, dt, vs, lr = conn.execute(
        "SELECT IDVPT, IDVDT, IDVS, IDLR FROM P26_MarketVehicle WHERE IDMV = ?", (ref,)).fetchone()
    pts = dict(conn.execute("SELECT CaseKey, IDVPT FROM P56_CombinedPowerFit "
                            "WHERE CaseKey LIKE ?", (f"A{digit}_",)).fetchall())
    keys = sorted(pts, key=lambda k: EC_ORDER.index(pts[k]))
    if len(keys) != 6:
        raise ValueError(f"category {idvc} has {len(keys)} recorded configurations, expected 6")
    sizing = cfg.get("sizing", "Calculated")
    if sizing not in SIZING_SOURCES:
        raise ValueError(f"unknown sizing source: {sizing}")
    for n, key in enumerate(keys, start=1):
        pt = pts[key]
        if recorded:
            params, sheet_recipe = _recorded_params(conn, key)
            origin = "ExcelReference" if (n == 1 or sizing == "ExcelReference") \
                else "Calculated"
        elif n == 1 or sizing == "ExcelReference":
            params, sheet_recipe = _market_params(conn, ref), None
            origin = "Manufacturer" if n == 1 else "Pending"
        else:
            # B3: motorizacao da configuracao gravada da categoria, carroceria do veiculo de
            # referencia; potencias e bateria vem da equalizacao (core.equalization)
            params, sheet_recipe = _recorded_params(conn, key)
            mercado = _market_params(conn, ref)
            params.update({k: v for k, v in mercado.items() if k in BODY_IDVP})
            origin = "Calculated"
        idvmr = _pick_recipe(conn, recipes.get(key, sheet_recipe), pt, dt, vs)
        idv, idea = _new_vehicle(conn, name=f"{key} {pt}", idvpt=pt, idvdt=dt, idvs=vs, idlr=lr,
                                 params=params, idvmr=idvmr, d06=d06,
                                 informed=_RECORDED_INFORMED if recorded else frozenset())
        conn.execute(
            "INSERT INTO D07_AnalysisVehicle (IDA, IDCase, CaseKey, CaseRole, IDVPT, IDMV, IDV, "
            "IDEA, SizingOrigin) VALUES (?,?,?,?,?,?,?,?,?)",
            (ida, n, key, "REF" if n == 1 else "EQ", pt, ref if n == 1 else None, idv, idea,
             origin))
    return ida


# --------------------------------------------------------------------------
# BLOCO AN2 -- criar FC
#   cases : lista de dicts {idmv, fuel (opcional), idvmr (opcional)}.
# --------------------------------------------------------------------------
def create_fc(conn: sqlite3.Connection, name: str, cfg: dict, cases: list[dict], *,
              max_cases: int) -> int:
    if not 1 <= len(cases) <= 7:
        raise ValueError("a free comparison has from 1 to 7 cases")
    if len(cases) > max_cases:
        raise ValueError(f"at most {max_cases} cases are accepted in this version")
    ida = _insert_d06(conn, name=name, mode="FC", idvc=None, idmv_ref=None, cfg=cfg)
    d06 = _d06(conn, ida)
    for n, case in enumerate(cases, start=1):
        row = conn.execute("SELECT DsMV, IDVPT, IDVDT, IDVS, IDLR FROM P26_MarketVehicle "
                           "WHERE IDMV = ?", (case["idmv"],)).fetchone()
        if row is None:
            raise KeyError(f"unknown market vehicle: {case['idmv']}")
        dsmv, pt, dt, vs, lr = row
        idvmr = _pick_recipe(conn, case.get("idvmr"), pt, dt, vs)
        idv, idea = _new_vehicle(conn, name=dsmv, idvpt=pt, idvdt=dt, idvs=vs, idlr=lr,
                                 params=_market_params(conn, case["idmv"]), idvmr=idvmr, d06=d06)
        conn.execute(
            "INSERT INTO D07_AnalysisVehicle (IDA, IDCase, CaseKey, CaseRole, IDVPT, IDMV, IDV, "
            "IDEA, FuelBlend, SizingOrigin) VALUES (?,?,?,'FC',?,?,?,?,?,'Manufacturer')",
            (ida, n, f"SV{n}", pt, case["idmv"], idv, idea, case.get("fuel")))
    return ida
