"""Rodada: congelar, executar e gravar o resultado (Fase A, passo 4).

Congelar grava em D09 um JSON canonico de tudo o que entra no calculo e o seu
SHA-256. Executar calcula cada caso (menos os Pending) com o nucleo e grava R45.
Duas rodadas com o mesmo `InputHash` e o mesmo `ParamBaseHash` dao o mesmo R45
(regra I24).

Blocos:
    RN1  verificacao previa
    RN2  congelar
    RN3  executar
    RN4  gravar R45

Este modulo nao importa streamlit.
"""

from __future__ import annotations

import copy
import datetime as dt
import hashlib
import json
import secrets
import sqlite3

from . import (
    b1_choices,
    b3_run,
    use_run,
    calc,
    control_params,
    ef_edit,
    lcc_run,
    lightweighting,
    loader,
    power_rule,
    provenance,
    user_assets,
    user_mass_params,
    user_recipes,
)
from . import battery as battery_mod
from .log import Log
from .validate import check_analysis

#: Indicadores calculados pelo nucleo (P51.CalcStatus = Calculated) e de onde
#: vem cada um: IDVP de D03, ou um dos nomes especiais.
_GC_INDICATORS = {"O10": 2, "O11": 3, "O12": 15, "O13": 7, "O14": 8, "O15": 27, "O16": 14,
                  "O17": 31, "O19": 5}


def _rows(conn, sql, args=()):
    cur = conn.execute(sql, args)
    names = [d[0] for d in cur.description]
    return [dict(zip(names, r)) for r in cur.fetchall()]


# --------------------------------------------------------------------------
# BLOCO RN1 -- verificacao previa
#   Devolve : lista de problemas (vazia: pode congelar); as regras I16 a I23 e
#             I28 ficam em validate.check_analysis.
# --------------------------------------------------------------------------
def precheck(conn: sqlite3.Connection, ida: int) -> list[str]:
    return check_analysis(conn, ida)


# --------------------------------------------------------------------------
# BLOCO RN2 -- congelar
#   Le      : D06, D07, D02, D03, D12, P30/D08 e a base.
#   Devolve : RunID. Grava M01 e D09 (Status Frozen).
# --------------------------------------------------------------------------
def _snapshot(conn, ida: int, *, calculator_version: str, base_hash: str,
              reference_workbook: str) -> dict:
    d06 = _rows(conn, "SELECT * FROM D06_Analysis WHERE IDA = ?", (ida,))[0]
    defaults, fits = power_rule.load_defaults(conn), power_rule.load_fits(conn)
    overrides = power_rule.load_overrides(conn, ida)
    cases = []
    for c in _rows(conn, "SELECT * FROM D07_AnalysisVehicle WHERE IDA = ? ORDER BY IDCase", (ida,)):
        f = power_rule.effective_factors(
            c["IDVPT"], rule=d06["CombinedPowerRule"], case_key=c["CaseKey"],
            idcase=c["IDCase"], defaults=defaults, fits=fits, overrides=overrides)
        cases.append({
            "case": c,
            "vehicle": _rows(conn, "SELECT * FROM D01_Vehicle WHERE IDV = ?", (c["IDV"],))[0],
            "alternative": _rows(conn, "SELECT * FROM D02_EvaluationAlternative "
                                 "WHERE IDV = ? AND IDEA = ?", (c["IDV"], c["IDEA"]))[0],
            "params": _rows(conn, "SELECT IDVP, GC, GCText, IsCalculated FROM "
                            "D03_VehicleParamValue WHERE IDV = ? ORDER BY IDVP", (c["IDV"],)),
            "power_factors": {"ice": f.ice, "ee": f.ee, "origin": f.origin,
                              "provisional": f.provisional},
        })
    eff = control_params.effective_values(conn, ida, d06["ParamProfile"])
    snap = {"analysis": d06, "cases": cases,
            "control_params": {k: [e.value, e.text, e.source] for k, e in sorted(eff.items())},
            "versions": {"calculator": calculator_version, "param_base_hash": base_hash,
                         "reference_workbook": reference_workbook}}
    usadas = sorted({c["alternative"]["IDVMR"] for c in cases
                     if str(c["alternative"]["IDVMR"]).startswith(user_recipes.PREFIX)})
    if usadas:                      # I30: a rodada guarda o hash das participacoes usadas
        snap["user_recipes"] = {i: user_recipes.shares_hash(conn, i) for i in usadas}
    versoes_ef = sorted({d06["IDEFV"]} | {c["alternative"]["IDEFV"] for c in cases})
    usadas_ef = {i: ef_edit.factors_hash(conn, i) for i in versoes_ef
                 if ef_edit.needs_hash(conn, i)}
    if usadas_ef:                   # I53: hash dos fatores efetivos das listas do usuario/alteradas
        snap["emission_factors"] = usadas_ef
    versoes_u = {}
    for c in cases:                 # I53: montagens (UA-) e parametros de massa (UM-) usados
        a = c["alternative"]
        if str(a["IDAPV"]).startswith("UA-"):
            versoes_u[a["IDAPV"]] = user_assets.assembly_hash(conn, a["IDAPV"])
        if str(a["IDMPV"]).startswith(user_mass_params.PREFIX):
            versoes_u[a["IDMPV"]] = user_mass_params.params_hash(conn, a["IDMPV"])
    if versoes_u:
        snap["user_versions"] = versoes_u
    escolhas = b1_choices.load(conn, ida)
    if escolhas is not None:        # sem escolha, o instantaneo e o mesmo de antes do B1
        snap["b1"] = escolhas
    if b3_run.needs_b3(d06, cases):  # B3: entradas do M3 da equalizacao (core/b3_run.py)
        snap["b3"] = b3_run.snapshot_inputs(conn, d06, cases)
    if use_run.available(conn):     # B4: entradas da fase de uso (core/use_run.py)
        snap["b4"] = use_run.snapshot_inputs(conn, d06, cases)
    return snap


def m3_snapshot(db_path: str, snap: dict) -> dict:
    """O instantaneo que o M3 usa: o fator de utilizacao da rodada (B4, I73: calculado pela curva
    ou informado em UF_ENTERED) entra no lugar de X30. Sem B4, o proprio instantaneo."""
    if not snap.get("b4"):
        return snap
    conn = sqlite3.connect(db_path)
    try:
        u = use_run.utility_factor(conn, use_run.params(snap))
    finally:
        conn.close()
    return use_run.with_uf(snap, u["UF"])


def canonical(obj) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def freeze(conn: sqlite3.Connection, ida: int, *, calculator_version: str,
           reference_workbook: str, project_name: str | None = None) -> str:
    problems = precheck(conn, ida)
    if problems:
        raise ValueError("cannot freeze: " + "; ".join(problems))
    base_hash = conn.execute(
        "SELECT Value FROM M00_BaseInfo WHERE Key = 'ParamBaseHash'").fetchone()[0]
    snap = canonical(_snapshot(conn, ida, calculator_version=calculator_version,
                               base_hash=base_hash, reference_workbook=reference_workbook))
    now = dt.datetime.now().isoformat(timespec="seconds")
    run_id = "RUN-" + dt.datetime.now().strftime("%Y%m%d%H%M%S") + "-" + secrets.token_hex(2)
    seq = conn.execute("SELECT COALESCE(MAX(RunSeq), 0) + 1 FROM D09_Run WHERE IDA = ?",
                       (ida,)).fetchone()[0]
    conn.execute("INSERT INTO M01_RunMetadata (RunID, RunTimestamp, CalculatorVersion, "
                 "ParamBaseHash, ProjectName, ValidationStatus) VALUES (?,?,?,?,?,'Frozen')",
                 (run_id, now, calculator_version, base_hash, project_name))
    conn.execute(
        "INSERT INTO D09_Run (RunID, IDA, RunSeq, FrozenAt, InputSnapshot, InputHash, "
        "ParamBaseHash, ReferenceWorkbook, CalculatorVersion, Status) "
        "VALUES (?,?,?,?,?,?,?,?,?,'Frozen')",
        (run_id, ida, seq, now, snap, hashlib.sha256(snap.encode("utf-8")).hexdigest(),
         base_hash, reference_workbook, calculator_version))
    conn.commit()
    return run_id


# --------------------------------------------------------------------------
# BLOCO RN2b -- nome da rodada (08/12/2026)
#   Rótulo livre do usuário (D09.RunName). Não entra no InputHash: o que foi congelado não
#   muda; só o nome pelo qual a rodada aparece nas telas. Único dentro da análise.
# --------------------------------------------------------------------------
RUN_NAME_MAX = 60


def has_names(conn: sqlite3.Connection) -> bool:
    return "RunName" in {r[1] for r in conn.execute("PRAGMA table_info(D09_Run)")}


def set_name(conn: sqlite3.Connection, run_id: str, name: str | None) -> None:
    """Dá (ou tira, com vazio) o nome de uma rodada."""
    if not has_names(conn):
        raise ValueError("this project file is older than version 0.17: open it once to "
                         "update it before naming runs")
    nome = (name or "").strip() or None
    if nome and len(nome) > RUN_NAME_MAX:
        raise ValueError(f"The run name must have at most {RUN_NAME_MAX} characters.")
    row = conn.execute("SELECT IDA FROM D09_Run WHERE RunID = ?", (run_id,)).fetchone()
    if row is None:
        raise KeyError(f"unknown run: {run_id}")
    if nome and conn.execute(
            "SELECT 1 FROM D09_Run WHERE IDA = ? AND RunID <> ? AND lower(RunName) = lower(?)",
            (row[0], run_id, nome)).fetchone():
        raise ValueError(f"Another run of this analysis is already named '{nome}'.")
    conn.execute("UPDATE D09_Run SET RunName = ? WHERE RunID = ?", (nome, run_id))


def label(run_seq: int, run_id: str, name: str | None) -> str:
    """Como a rodada aparece nas telas: 'S3 · nome' ou, sem nome, 'S3 · RunID'."""
    return f"S{run_seq} · {name}" if name else f"S{run_seq} · {run_id}"


def labels(conn: sqlite3.Connection, ida: int | None = None) -> dict[str, str]:
    """{RunID: rótulo} das rodadas (de uma análise ou de todas)."""
    col = "RunName" if has_names(conn) else "NULL"
    sql = f"SELECT RunID, RunSeq, {col} FROM D09_Run"
    args: tuple = ()
    if ida is not None:
        sql += " WHERE IDA = ?"
        args = (ida,)
    return {r[0]: label(r[1], r[0], r[2]) for r in conn.execute(sql, args)}


# --------------------------------------------------------------------------
# BLOCO RN3 -- executar
#   Calcula cada caso do instantaneo congelado, nao o estado atual do projeto.
#   `db_path` e o arquivo do projeto (o nucleo le as tabelas de parametros dele).
# --------------------------------------------------------------------------
def stale_versions(conn: sqlite3.Connection, snap: dict) -> list[str]:
    """Versoes do usuario cujo conteudo mudou depois do congelamento (I53)."""
    stale = [i for i, h in snap.get("emission_factors", {}).items()
             if ef_edit.factors_hash(conn, i) != h]
    for i, h in snap.get("user_versions", {}).items():
        atual = (user_assets.assembly_hash(conn, i) if i.startswith("UA-")
                 else user_mass_params.params_hash(conn, i))
        if atual != h:
            stale.append(i)
    return stale


def _check_i53(conn: sqlite3.Connection, snap: dict) -> None:
    stale = stale_versions(conn, snap)
    if stale:                                                          # I53
        raise ValueError("I53: " + ", ".join(stale) + " changed after "
                         "this run was frozen; freeze the analysis again (T41)")


def _compute_cases(db_path: str, snap: dict):
    """Calcula todos os casos do instantaneo; devolve (base, ef_table, cp_values, results)."""
    base = loader.load_sqlite(db_path)
    ef_table = loader.effective_emission_factors(base)
    log = Log()
    results = {}
    cp_values = {k: v[0] for k, v in snap["control_params"].items()}
    lw = lightweighting.settings(lightweighting.load_rules(base), b3_run._params(snap))
    for c in snap["cases"]:
        if c["case"]["SizingOrigin"] == "Pending":
            continue
        alt, pf = c["alternative"], c["power_factors"]
        mb = b1_choices.mass_basis(c["case"], c["params"])
        gc = {p["IDVP"]: float(p["GC"] or 0.0) for p in c["params"]}
        supplied = {p["IDVP"] for p in c["params"] if not p["IsCalculated"]}
        battery = next((p["GCText"] for p in c["params"] if p["IDVP"] == 32), None)
        battery = battery if battery not in (None, "", "ND") else None
        res = calc.calculate_vehicle(
            base, gc, powertrain=c["vehicle"]["IDVPT"], battery_id=battery,
            idmpv=alt["IDMPV"], idvmr=alt["IDVMR"], idefv=alt["IDEFV"], idapv=alt["IDAPV"],
            boundary=alt["Boundary"], ef_table=ef_table, supplied=supplied,
            power_factors=(pf["ice"], pf["ee"]),
            mass_adjustment_kg=float(c["case"].get("MassAdjustmentKg") or 0.0),
            body_share=b1_choices.body_share(c["case"].get("MassBodyShare")),
            declared_mass_kg=mb["declared_kg"], auto_calibrate=mb["auto"],
            generic_battery=battery_mod.generic_model(base.get("P58"), battery, cp_values),
            lightweighting=lw, log=log)
        res["mass_calibration"]["BodyShareReference"] = b1_choices.reference_body_share(
            base, alt["IDVMR"])
        results[c["case"]["CaseKey"]] = (c, res)
    if snap.get("b3"):              # B3: equalizacao dos casos Calculated (RN3b)
        results = b3_run.equalize_cases(db_path, base, ef_table, cp_values, results,
                                        m3_snapshot(db_path, snap), lightweighting=lw)
    return base, ef_table, cp_values, results


def recompute(conn: sqlite3.Connection, db_path: str, run_id: str) -> dict:
    """Recalcula, sem gravar, os resultados de uma rodada congelada ({CaseKey: (caso, res)}).

    Serve as telas que mostram o detalhe (grupo, material, bateria, montagem) que a rodada nao
    grava. O instantaneo e o mesmo da execucao, entao o resultado e o mesmo; se uma lista ou
    versao do usuario mudou depois do congelamento, levanta ValueError (I53).
    """
    snap = json.loads(conn.execute("SELECT InputSnapshot FROM D09_Run WHERE RunID = ?",
                                   (run_id,)).fetchone()[0])
    _check_i53(conn, snap)
    return _compute_cases(db_path, snap)[3]


def execute(conn: sqlite3.Connection, db_path: str, run_id: str) -> dict:
    snap = json.loads(conn.execute("SELECT InputSnapshot FROM D09_Run WHERE RunID = ?",
                                   (run_id,)).fetchone()[0])
    _check_i53(conn, snap)
    try:
        base, ef_table, cp_values, results = _compute_cases(db_path, snap)
    except Exception:
        conn.execute("UPDATE D09_Run SET Status = 'Failed' WHERE RunID = ?", (run_id,))
        conn.commit()
        raise
    write_results(conn, run_id, results, snap)
    write_b1(conn, run_id, base, ef_table, results, cp_values, snap.get("b1"),
             cp_texts=texts(snap))
    if snap.get("b3"):
        b3_run.write(conn, run_id, results, m3_snapshot(db_path, snap))
    if snap.get("b4"):              # B4: fase de uso e berco ao tumulo (C23 a C27)
        use_run.write(conn, run_id, results, snap)
    write_lightweighting(conn, run_id, results, snap)
    if snap.get("b4"):              # B6: custo de ciclo de vida (C29 a C31), depois de C24 a C28
        lcc_run.write(conn, run_id, results, snap)
    return results


# --------------------------------------------------------------------------
# BLOCO RN3c -- B5 (C28): efeito da reducao de massa por caso e material
# --------------------------------------------------------------------------
def write_lightweighting(conn: sqlite3.Connection, run_id: str, results: dict,
                         snap: dict) -> int:
    conn.execute("DELETE FROM C28_LightweightingEffect WHERE RunID = ?", (run_id,))
    ida, n = snap["analysis"]["IDA"], 0
    for _key, (c, res) in results.items():
        eff = res.get("lightweighting")
        if eff is None or not len(eff):
            continue
        for r in eff.itertuples():
            conn.execute(
                "INSERT INTO C28_LightweightingEffect (RunID, IDA, IDCase, IDM, OriginalKg, "
                "ReducedKg, EF, OriginalGHGKg, ReducedGHGKg, CostUSDkg, OriginalCostUSD, "
                "ReducedCostUSD) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                (run_id, ida, c["case"]["IDCase"], r.IDM, r.OriginalKg, r.ReducedKg, r.EF,
                 r.OriginalGHGKg, r.ReducedGHGKg, r.CostUSDkg, r.OriginalCostUSD,
                 r.ReducedCostUSD))
            n += 1
    conn.commit()
    return n


# --------------------------------------------------------------------------
# BLOCO RN3b -- B1 (C15, C16, C34, C35)
#   Com as escolhas padrao (core/b1_results.Options); as escolhas do usuario
#   (D10, D06) entram quando as telas T12-T18 existirem.
# --------------------------------------------------------------------------
def texts(snap: dict) -> dict[str, str]:
    """Valores em texto dos parâmetros de controle do instantâneo ({IDCP: texto})."""
    return {k: v[1] for k, v in snap["control_params"].items() if v[1] is not None}


def b1_frames(base, ef_table, results, cp_values, choices=None, cp_texts=None) -> dict:
    """C15, C16, C34 e C35 de cada caso ({CaseKey: (caso, quadros)}), sem gravar."""
    from . import b1_results
    base_options = b1_choices.options(choices, cp_values, cp_texts)
    out = {}
    for key, (c, res) in results.items():
        case = c["case"]
        options = copy.copy(base_options)
        mb = b1_choices.mass_basis(case, c["params"])
        options.declared_mass_kg = mb["declared_kg"]
        options.declared_source = mb["source"]
        options.mass_basis = mb["basis"]
        ef = b1_results.ef_for(ef_table, c["alternative"]["IDEFV"])
        out[key] = (c, b1_results.compute(res, base, ef, options,
                                          boundary=c["alternative"]["Boundary"]))
    return out


def write_b1(conn, run_id, base, ef_table, results, cp_values, choices=None,
             cp_texts=None) -> None:
    from . import b1_results
    if "P31" not in base or conn.execute(
            "SELECT name FROM sqlite_master WHERE name = 'C35_VehicleLifeStage'"
    ).fetchone() is None:
        return
    for c, frames in b1_frames(base, ef_table, results, cp_values, choices,
                               cp_texts).values():
        case = c["case"]
        b1_results.write_db(conn, run_id, ida=case["IDA"], idcase=case["IDCase"],
                            idv=case["IDV"], idea=case["IDEA"], frames=frames)
    conn.commit()


def report_tables(conn: sqlite3.Connection, db_path: str, run_id: str):
    """As tabelas do relatorio (R00..R44, mais R12..R15 do B1) de uma rodada congelada.

    Recalcula a partir do instantaneo (sem gravar), valida e devolve (R, log). Levanta
    ValueError se uma lista ou versao do usuario mudou depois do congelamento (I53).
    """
    from . import report, validate
    snap = json.loads(conn.execute("SELECT InputSnapshot FROM D09_Run WHERE RunID = ?",
                                   (run_id,)).fetchone()[0])
    _check_i53(conn, snap)
    base, ef_table, cp_values, results = _compute_cases(db_path, snap)
    log = Log()
    validate.check_base(base, log)
    by_scenario = {(c["case"]["IDV"], c["case"]["IDEA"]): res for c, res in results.values()}
    for (idv, idea), res in sorted(by_scenario.items()):
        validate.check_result(res, log, context=f"IDV {idv} / IDEA {idea}")
    b1 = None
    if "P31" in base:
        b1 = {(c["case"]["IDV"], c["case"]["IDEA"]): fr
              for c, fr in b1_frames(base, ef_table, results, cp_values,
                                     snap.get("b1"), texts(snap)).values()}
    return report.build(base, by_scenario, log=log, b1=b1), log


# --------------------------------------------------------------------------
# BLOCO RN4 -- gravar R45
#   Indicadores calculados: origem Calculated. Indicadores que so existem na
#   planilha: ExcelReference, so para a configuracao gravada (P52).
# --------------------------------------------------------------------------
def write_results(conn: sqlite3.Connection, run_id: str, results: dict, snap: dict) -> None:
    status = dict(conn.execute("SELECT IDInd, CalcStatus FROM P51_OutputIndicator "
                               "WHERE IsHeader = 0"))
    refs = {}
    for case_key, idind, val, txt in conn.execute(
            "SELECT CaseKey, IDInd, Value, ValueText FROM P52_ExcelReferenceValue "
            "WHERE RefSet IN ('CP_OUT_EC','CP_OUT_FC')"):
        refs[(case_key, idind)] = (val, txt)
    conn.execute("DELETE FROM R45_PowertrainSummary WHERE RunID = ?", (run_id,))
    by_case = {c["case"]["CaseKey"]: c for c in snap["cases"]}
    for key, c in by_case.items():
        pt = c["case"]["IDVPT"]
        recorded = c["case"]["SizingOrigin"] == "ExcelReference"
        out = results.get(key)
        for idind, st in status.items():
            val = txt = None
            if st == "Calculated" and out is not None:
                _, res = out
                gc = res["gc"]
                if idind in _GC_INDICATORS:
                    val = float(gc[_GC_INDICATORS[idind]])
                elif idind == "O9":
                    txt = c["vehicle"]["DsV"]
                elif idind == "O18":
                    txt = next((p["GCText"] for p in c["params"] if p["IDVP"] == 32), None)
                elif idind == "O28":
                    txt = c["alternative"]["IDVMR"]
                elif idind == "O20":
                    val = float(res["totals"]["MassIDV"])   # massa calculada, nao a de entrada
                elif idind == "O29":
                    val = float(res["totals"]["GHGCradleToGate"])
                else:
                    continue
            seal = provenance.classify(st, is_recorded_case=recorded,
                                       has_reference=(key, idind) in refs)
            if seal.origin == provenance.EXCEL_REFERENCE:
                val, txt = refs[(key, idind)]
            elif st == "Calculated" and out is not None:
                seal = provenance.Seal(provenance.CALCULATED)
            else:
                continue
            if val is None and txt is None:
                continue
            conn.execute("INSERT INTO R45_PowertrainSummary (RunID, CaseKey, IDVPT, IDInd, "
                         "Value, ValueText, ValueOrigin) VALUES (?,?,?,?,?,?,?)",
                         (run_id, key, pt, idind, val, txt, seal.origin))
    conn.execute("UPDATE D09_Run SET Status = 'Calculated' WHERE RunID = ?", (run_id,))
    conn.execute("UPDATE M01_RunMetadata SET ValidationStatus = 'Calculated' WHERE RunID = ?",
                 (run_id,))
    conn.commit()
