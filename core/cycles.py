"""Ciclos de teste e normas do M3 (B3). Sem Streamlit, sem estado.

Lê `P37_TestCycle`, `P38_TestCyclePoint` e `P39_TestNorm` (docs/15, §3 a §5) e devolve as
séries segundo a segundo e a composição das normas, com os pesos efetivos do projeto
(parâmetros `M3E47` e `M3E48` de `P30`, quando o projeto os altera em `D08`).

Blocos:
    CY1  leitura dos ciclos e das normas (de uma conexão ou das tabelas já carregadas)
    CY2  série de um ciclo
    CY3  estatísticas de um ciclo (linhas 13 a 22 das guias EID/PD da planilha)
    CY4  agregação por norma (guias '<motorização>_Test Cycles')
"""

from __future__ import annotations

from dataclasses import dataclass

# --------------------------------------------------------------------------
# BLOCO CY1 -- leitura
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class Cycle:
    idtc: str
    name: str
    kind: str
    speed: tuple[float, ...]        # km/h, um valor por segundo (1..N)
    accel: tuple[float, ...]        # m/s², gravada como na planilha (coluna E)


@dataclass(frozen=True)
class NormPart:
    idtc: str
    seq: int
    weight: float
    weight_idcp: str | None


def load_cycles(conn) -> dict[str, Cycle]:
    """Os ciclos de P37/P38. `conn` é uma conexão sqlite3 aberta."""
    nomes = {r[0]: (r[1], r[2]) for r in conn.execute(
        "SELECT IDTC, DsTC, Kind FROM P37_TestCycle")}
    pts: dict[str, list[tuple[float, float]]] = {k: [] for k in nomes}
    for idtc, v, a in conn.execute(
            "SELECT IDTC, SpeedKmh, AccelMs2 FROM P38_TestCyclePoint ORDER BY IDTC, Second"):
        pts[idtc].append((float(v), float(a)))
    return {k: Cycle(k, nomes[k][0], nomes[k][1], tuple(p[0] for p in pts[k]),
                     tuple(p[1] for p in pts[k])) for k in nomes}


def load_norms(conn, params: dict[str, float] | None = None) -> dict[str, list[NormPart]]:
    """Composição de cada norma. O peso do ciclo 1 vem do parâmetro `WeightIDCP` (valor do
    projeto em `params`, se houver); o do ciclo 2 é 1 menos ele (M3 E47/E48, guias
    '_Test Cycles' E2:H2). Sem parâmetro, vale o peso gravado em P39."""
    params = params or {}
    normas: dict[str, list[NormPart]] = {}
    for idtn, idtc, seq, w, idcp in conn.execute(
            "SELECT IDTN, IDTC, SeqTN, Weight, WeightIDCP FROM P39_TestNorm ORDER BY IDTN, SeqTN"):
        normas.setdefault(idtn, []).append(NormPart(idtc, int(seq), float(w), idcp))
    for partes in normas.values():
        if len(partes) == 2 and partes[0].weight_idcp in params:
            w1 = float(params[partes[0].weight_idcp])
            partes[0] = NormPart(partes[0].idtc, 1, w1, partes[0].weight_idcp)
            partes[1] = NormPart(partes[1].idtc, 2, 1 - w1, partes[1].weight_idcp)
    return normas


# --------------------------------------------------------------------------
# BLOCO CY2 -- série de um ciclo
# --------------------------------------------------------------------------
def series(cycle: Cycle) -> list[dict]:
    """[{second, speed_kmh, accel_ms2}] para gráficos e exportação (T19)."""
    return [dict(second=i + 1, speed_kmh=v, accel_ms2=a)
            for i, (v, a) in enumerate(zip(cycle.speed, cycle.accel))]


# --------------------------------------------------------------------------
# BLOCO CY3 -- estatísticas de um ciclo
#   Mesmas contas das linhas 13 a 22 (coluna C) das guias EID e PD da planilha:
#   distância = soma de v/3,6 + a/2; tempo = número de segundos; tempo parado = segundos
#   com v = 0; médias de aceleração e desaceleração sobre o tempo TOTAL (F44, G44).
# --------------------------------------------------------------------------
def statistics(cycle: Cycle) -> dict[str, float]:
    v, a = cycle.speed, cycle.accel
    n = len(v)
    dist_m = sum(vi / 3.6 + ai / 2 for vi, ai in zip(v, a))
    moving = sum(1 for vi in v if vi > 0)
    pos = [x for x in a if x > 0]
    neg = [x for x in a if x < 0]
    return dict(
        DistanceKm=dist_m / 1000,
        TotalTimeS=float(n),
        IdleTimeS=float(n - moving),
        AvgSpeedKmh=3.6 * dist_m / n,
        AvgDrivingSpeedKmh=3.6 * dist_m / moving if moving else 0.0,
        MaxSpeedKmh=max(v),
        AvgAccelMs2=sum(pos) / n,
        MaxAccelMs2=max(pos) if pos else 0.0,
        AvgDecelMs2=sum(neg) / n,
        MaxDecelMs2=min(neg) if neg else 0.0,
    )


# --------------------------------------------------------------------------
# BLOCO CY4 -- agregação por norma
#   Regra das guias '_Test Cycles' (colunas I e J): soma para distância e tempos; maior
#   (ou menor, na desaceleração) para os extremos; média ponderada para o resto.
# --------------------------------------------------------------------------
SUM_KEYS = {"DistanceKm", "TotalTimeS", "IdleTimeS"}
MAX_KEYS = {"MaxSpeedKmh", "MaxAccelMs2", "MaxPowerKW"}
MIN_KEYS = {"MaxDecelMs2"}


def aggregate(parts: list[tuple[float, dict[str, float]]]) -> dict[str, float]:
    """Combina os resultados de cada ciclo de uma norma: [(peso, resultado)]."""
    if len(parts) == 1:
        return dict(parts[0][1])
    out: dict[str, float] = {}
    for k in parts[0][1]:
        vals = [r[k] for _, r in parts]
        if k in SUM_KEYS:
            out[k] = sum(vals)
        elif k in MAX_KEYS:
            out[k] = max(vals)
        elif k in MIN_KEYS:
            out[k] = min(vals)
        else:
            out[k] = sum(w * r[k] for w, r in parts)
    return out
