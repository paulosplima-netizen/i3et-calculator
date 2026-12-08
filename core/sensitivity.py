"""E1 · sensibilidade (T36): cada ponto é uma rodada completa do aplicativo com parâmetros
alterados em relação a uma rodada congelada (a base). Sem Streamlit.

As alterações passam pelas mesmas regras de uma edição na T04: o valor entra nos parâmetros
efetivos do instantâneo e os derivados são recalculados (core.control_params.derive, por
exemplo as eficiências do HEV e do PHEV pelos fatores LPS); o fator de utilização, que é
calculado, é variado pela opção de valor informado (UF_METHOD = Entered), como na T28. As
rodadas dos pontos são feitas numa cópia temporária do projeto, que é descartada: o projeto
do usuário só recebe o resumo (C36). docs/23.

Blocos:
    SE1  instantâneo de um ponto (alterações + derivados)
    SE2  execução dos pontos numa cópia do projeto e resumo dos resultados
    SE3  planos de pontos: tornado (mín./máx.), ±x%, cenários e varredura
    SE4  gravação e leitura do resumo (C36)
    SE5  leituras: tornado, elasticidade, vencedor por cenário, cruzamentos da varredura
"""

from __future__ import annotations

import copy
import hashlib
import json
import math
import os
import shutil
import sqlite3
import tempfile
from dataclasses import dataclass

from core import control_params, run

#: parâmetro especial: massa de todos os casos (R10 "vehicle weight"), multiplicador. Entra
#: como o ajuste manual de massa da T38 (D07.MassAdjustmentKg = (fator − 1) × massa da base),
#: que a calibração reparte entre carroceria e chassi (regra do B1)
MASS = "VEHICLE_MASS"
#: fator de utilização: calculado; a sensibilidade usa o valor informado
UF = "X30"


# --------------------------------------------------------------------------
# BLOCO SE1 -- instantâneo de um ponto
# --------------------------------------------------------------------------
def point_snapshot(base: dict, changes: dict[str, float],
                   base_mass: dict[int, float] | None = None) -> dict:
    """Cópia do instantâneo da rodada base com `changes` ({IDCP: valor}; MASS: fator sobre
    `base_mass`, a massa de cada caso na rodada base)."""
    snap = copy.deepcopy(base)
    cp = snap["control_params"]
    for idcp, valor in changes.items():
        if idcp == MASS:
            for c in snap["cases"]:
                m = (base_mass or {}).get(c["case"]["IDCase"])
                if m:
                    c["case"]["MassAdjustmentKg"] = (float(c["case"].get("MassAdjustmentKg")
                                                           or 0.0) + (valor - 1.0) * m)
            continue
        if idcp == UF:
            cp["UF_METHOD"] = [None, "Entered", "Sensitivity"]
            cp["UF_ENTERED"] = [float(valor), None, "Sensitivity"]
            continue
        if idcp not in cp:
            raise KeyError(f"{idcp} is not a parameter of this run")
        cp[idcp] = [float(valor), None, "Sensitivity"]
    eff = {k: control_params.Effective(k, v, t, s, False) for k, (v, t, s) in cp.items()}
    snap["control_params"] = {k: [e.value, e.text, e.source]
                              for k, e in sorted(control_params.derive(eff).items())}
    return snap


def point_hash(base_rid: str, changes: dict[str, float]) -> str:
    chave = json.dumps({"base": base_rid, "changes": sorted(changes.items())})
    return hashlib.sha256(chave.encode()).hexdigest()[:16]


# --------------------------------------------------------------------------
# BLOCO SE2 -- execução numa cópia do projeto
#   Uma cópia por lote; cada ponto vira uma rodada nela (congelada com o instantâneo do
#   ponto) e o resumo é lido das tabelas C. A cópia é apagada no fim.
# --------------------------------------------------------------------------
@dataclass
class Scratch:
    path: str
    conn: sqlite3.Connection
    seq: int = 1000


def open_scratch(conn: sqlite3.Connection) -> Scratch:
    d = tempfile.mkdtemp(prefix="i3et_sens_")
    path = os.path.join(d, "scratch.sqlite")
    dst = sqlite3.connect(path)
    conn.backup(dst)
    dst.execute("PRAGMA foreign_keys = OFF")
    return Scratch(path, dst)


def close_scratch(s: Scratch) -> None:
    s.conn.close()
    shutil.rmtree(os.path.dirname(s.path), ignore_errors=True)


def _run_snapshot(s: Scratch, ida: int, snap: dict) -> str:
    s.seq += 1
    rid = f"SENS-{s.seq}"
    texto = run.canonical(snap)
    s.conn.execute("INSERT INTO M01_RunMetadata (RunID, RunTimestamp, CalculatorVersion, "
                   "ParamBaseHash, ProjectName, ValidationStatus) VALUES (?,?,?,?,?,'Frozen')",
                   (rid, "sensitivity", "sensitivity", "-", None))
    s.conn.execute(
        "INSERT INTO D09_Run (RunID, IDA, RunSeq, FrozenAt, InputSnapshot, InputHash, "
        "ParamBaseHash, ReferenceWorkbook, CalculatorVersion, Status) "
        "VALUES (?,?,?,?,?,?,?,?,?,'Frozen')",
        (rid, ida, s.seq, "sensitivity", texto, hashlib.sha256(texto.encode()).hexdigest(),
         "-", "-", "sensitivity"))
    return rid


OUTPUTS = ("GHGgkm", "CradleToGateKg", "MassKg", "LCCUSDkm", "AbatementUSDt")


def summarize(c: sqlite3.Connection, rid: str, results: dict) -> list[dict]:
    """Resumo por caso e combustível: berço ao túmulo (g/km), berço ao portão (kg), massa
    (kg), custo nivelado (US$/km) e abatimento (US$/t, sem carbono)."""
    massa = {cs["case"]["IDCase"]: float(r["C10"]["FinalMassKg"].sum())
             for cs, r in results.values() if "C10" in r}
    tem_c31 = c.execute("SELECT name FROM sqlite_master WHERE name = 'C31_LifeCycleCost'"
                        ).fetchone() is not None
    custo = {}
    if tem_c31:
        custo = {(a, b): (x, y) for a, b, x, y in c.execute(
            "SELECT IDCase, IDVF, LCCUSDkm, AbatementUSDt FROM C31_LifeCycleCost "
            "WHERE RunID = ?", (rid,))}
    out = []
    for idcase, idvf, gkm, prod in c.execute(
            "SELECT IDCase, IDVF, TotalGkm, ProductionKg FROM C26_CradleToGrave "
            "WHERE RunID = ?", (rid,)):
        lcc_, abat = custo.get((idcase, idvf), (None, None))
        out.append(dict(IDCase=idcase, IDVF=idvf, GHGgkm=gkm, CradleToGateKg=prod,
                        MassKg=massa.get(idcase), LCCUSDkm=lcc_, AbatementUSDt=abat))
    return out


def run_point(s: Scratch, ida: int, base_snap: dict, changes: dict[str, float],
              base_mass: dict[int, float] | None = None) -> list[dict]:
    rid = _run_snapshot(s, ida, point_snapshot(base_snap, changes, base_mass))
    results = run.execute(s.conn, s.path, rid)
    linhas = summarize(s.conn, rid, results)
    s.conn.commit()
    return linhas


# --------------------------------------------------------------------------
# BLOCO SE3 -- planos de pontos
#   Cada ponto: (método, rótulo do parâmetro, nível, alterações). O nível é "low"/"high"
#   (tornado e ±x%), o nome do cenário ou o valor da varredura.
# --------------------------------------------------------------------------
@dataclass(frozen=True)
class Point:
    method: str          # Tornado, Percent, Scenario, Sweep, Base
    label: str           # IDCP, MASS ou nome do cenário
    level: str           # low, high, valor ou nome
    changes: tuple       # ((IDCP, valor), ...)

    @property
    def change_dict(self) -> dict[str, float]:
        return dict(self.changes)


def base_value(snap: dict, idcp: str) -> float | None:
    if idcp == MASS:
        return 1.0
    v = snap["control_params"].get(idcp)
    return None if v is None else v[0]


def tornado_points(snap: dict, ranges: dict[str, tuple[float, float]]) -> list[Point]:
    pts = []
    for idcp, (lo, hi) in ranges.items():
        pts.append(Point("Tornado", idcp, "low", ((idcp, lo),)))
        pts.append(Point("Tornado", idcp, "high", ((idcp, hi),)))
    return pts


def percent_points(snap: dict, ids: list[str], pct: float) -> list[Point]:
    pts = []
    for idcp in ids:
        b = base_value(snap, idcp)
        if b is None:
            continue
        pts.append(Point("Percent", idcp, "low", ((idcp, b * (1 - pct)),)))
        pts.append(Point("Percent", idcp, "high", ((idcp, b * (1 + pct)),)))
    return pts


def domain(conn: sqlite3.Connection, idcp: str) -> tuple[float, float]:
    """Domínio físico de um parâmetro: participações e eficiências (unidade '%') em [0, 1];
    os demais e a massa, não negativos. Um ±x% ou uma faixa editada que saia dele é
    cortada no limite (uma eficiência de 0,97 + 10% não vira 1,067)."""
    if idcp == MASS:
        return (0.0, math.inf)
    r = conn.execute("SELECT utCP FROM P30_ControlParam WHERE IDCP = ?", (idcp,)).fetchone()
    return (0.0, 1.0) if r and (r[0] or "").strip() == "%" else (0.0, math.inf)


def clip_points(conn: sqlite3.Connection, points: list[Point]) -> list[Point]:
    """Corta os valores de cada ponto no domínio do parâmetro (domain)."""
    out = []
    for p in points:
        ch = []
        for idcp, v in p.changes:
            if idcp == MASS:            # fator: a massa resultante não pode ser negativa
                ch.append((idcp, max(0.0, v)))
                continue
            lo, hi = domain(conn, idcp)
            ch.append((idcp, min(max(v, lo), hi)))
        out.append(Point(p.method, p.label, p.level, tuple(ch)))
    return out


def scenario_changes(snap: dict, values: list[tuple[str, float, str]]) -> tuple:
    """values: [(IDCP, valor, modo)]; modo Ratio = multiplica o valor da base; Absolute."""
    out = []
    for idcp, v, modo in values:
        b = base_value(snap, idcp)
        out.append((idcp, b * v if modo == "Ratio" and b is not None else v))
    return tuple(out)


def sweep_points(idcp: str, lo: float, hi: float, n: int) -> list[Point]:
    n = max(2, int(n))
    return [Point("Sweep", idcp, f"{lo + (hi - lo) * i / (n - 1):.10g}",
                  ((idcp, lo + (hi - lo) * i / (n - 1)),)) for i in range(n)]


# --------------------------------------------------------------------------
# BLOCO SE4 -- calcular um plano com cache e gravar o resumo em C36
# --------------------------------------------------------------------------
def cached(conn: sqlite3.Connection, base_rid: str, h: str) -> list[dict] | None:
    cur = conn.execute("SELECT IDCase, IDVF, GHGgkm, CradleToGateKg, MassKg, LCCUSDkm, "
                       "AbatementUSDt FROM C36_SensitivityPoint WHERE BaseRunID = ? "
                       "AND PointHash = ?", (base_rid, h))
    cols = [d[0] for d in cur.description]
    linhas = [dict(zip(cols, r)) for r in cur]
    return linhas or None


def compute(conn: sqlite3.Connection, base_rid: str, points: list[Point],
            progress=None) -> list[dict]:
    """Calcula os pontos que ainda não estão em C36 (numa cópia do projeto) e devolve todos
    os resultados, um por ponto × caso × combustível. `progress(i, n)` opcional."""
    snap = json.loads(conn.execute("SELECT InputSnapshot FROM D09_Run WHERE RunID = ?",
                                   (base_rid,)).fetchone()[0])
    ida = snap["analysis"]["IDA"]
    todos = [Point("Base", "Base", "base", ())] + clip_points(conn, list(points))
    faltam = [p for p in todos if cached(conn, base_rid, point_hash(base_rid, p.change_dict))
              is None]
    s = open_scratch(conn) if faltam else None
    try:
        for i, p in enumerate(faltam):
            if progress:
                progress(i, len(faltam))
            h = point_hash(base_rid, p.change_dict)
            massa = None
            if MASS in p.change_dict:           # a base é o primeiro ponto: já calculada
                massa = {x["IDCase"]: x["MassKg"] for x in
                         cached(conn, base_rid, point_hash(base_rid, {})) or []}
            linhas = run_point(s, ida, snap, p.change_dict, massa)
            conn.executemany(
                "INSERT OR REPLACE INTO C36_SensitivityPoint (BaseRunID, PointHash, IDA, "
                "Changes, IDCase, IDVF, GHGgkm, CradleToGateKg, MassKg, LCCUSDkm, "
                "AbatementUSDt) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                [(base_rid, h, ida, json.dumps(sorted(p.change_dict.items())), x["IDCase"],
                  x["IDVF"], x["GHGgkm"], x["CradleToGateKg"], x["MassKg"], x["LCCUSDkm"],
                  x["AbatementUSDt"]) for x in linhas])
            conn.commit()
    finally:
        if s is not None:
            close_scratch(s)
    out = []
    for p in todos:
        for x in cached(conn, base_rid, point_hash(base_rid, p.change_dict)) or []:
            out.append(dict(Method=p.method, Label=p.label, Level=p.level,
                            Value=p.changes[0][1] if len(p.changes) == 1 else None, **x))
    return out


def missing(conn: sqlite3.Connection, base_rid: str, points: list[Point]) -> int:
    """Quantos pontos (com a base) ainda não estão em C36."""
    todos = [Point("Base", "Base", "base", ())] + clip_points(conn, list(points))
    return sum(cached(conn, base_rid, point_hash(base_rid, p.change_dict)) is None
               for p in todos)


# --------------------------------------------------------------------------
# BLOCO SE5 -- leituras dos resultados (tornado, elasticidade, vencedor, cruzamentos)
#   Recebem as linhas de compute() de um combustível e uma saída (OUTPUTS).
# --------------------------------------------------------------------------
def deltas(rows: list[dict], output: str) -> list[dict]:
    """Uma linha por parâmetro × caso: base, valor no nível baixo e alto, Δ e amplitude."""
    base = {x["IDCase"]: x[output] for x in rows if x["Method"] == "Base"}
    acc: dict[tuple[str, int], dict] = {}
    for x in rows:
        if x["Method"] == "Base" or x["Level"] not in ("low", "high"):
            continue
        d = acc.setdefault((x["Label"], x["IDCase"]),
                           dict(Label=x["Label"], IDCase=x["IDCase"],
                                Base=base.get(x["IDCase"])))
        d[x["Level"]] = x[output]
        d[x["Level"] + "Input"] = x["Value"]
    out = []
    for d in acc.values():
        b = d["Base"]
        for lv in ("low", "high"):
            d[lv + "Delta"] = (None if d.get(lv) is None or b is None else d[lv] - b)
        ds = [v for v in (d.get("lowDelta"), d.get("highDelta")) if v is not None]
        d["Spread"] = max([0.0, *ds]) - min([0.0, *ds])    # largura da barra do tornado
        out.append(d)
    return out


def elasticity(out_base: float | None, out_point: float | None, in_base: float | None,
               in_point: float | None) -> float | None:
    """(Δ% da saída) ÷ (Δ% da entrada); None quando uma das bases é zero ou falta."""
    if None in (out_base, out_point, in_base, in_point) or not out_base or not in_base \
            or in_point == in_base:
        return None
    return ((out_point - out_base) / out_base) / ((in_point - in_base) / in_base)


def winners(rows: list[dict], output: str) -> dict[str, int]:
    """{rótulo do ponto: IDCase de menor valor da saída} (menor GEE, custo ou massa)."""
    best: dict[str, tuple[float, int]] = {}
    for x in rows:
        v = x[output]
        if v is None:
            continue
        if x["Label"] not in best or v < best[x["Label"]][0]:
            best[x["Label"]] = (v, x["IDCase"])
    return {k: v[1] for k, v in best.items()}


def crossings(curves: dict[int, list[tuple[float, float]]]) -> list[dict]:
    """Valores do parâmetro em que duas curvas se cruzam (interpolação linear entre pontos
    vizinhos da varredura). curves = {IDCase: [(x, y), ...]} com os mesmos x."""
    out = []
    ids = sorted(curves)
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            pa, pb = sorted(curves[a]), sorted(curves[b])
            for (x0, ya0), (x1, ya1), (_, yb0), (_, yb1) in zip(pa, pa[1:], pb, pb[1:]):
                d0, d1 = ya0 - yb0, ya1 - yb1
                if d0 == 0 and d1 == 0:
                    continue
                if d0 == 0 or d0 * d1 < 0:
                    x = x0 if d0 == 0 else x0 + (x1 - x0) * d0 / (d0 - d1)
                    out.append(dict(A=a, B=b, X=x,
                                    LowerAfter=a if d1 < d0 else b))
    return out
