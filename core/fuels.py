"""Energéticos do veículo e misturas (M4, B4). Sem Streamlit, sem estado.

Reproduz o 'M4 GHG CTG Module', linhas 6 a 37: conteúdo energético e fator do poço à roda de
cada energético, a partir dos parâmetros de P30 indicados em P41_VehicleFuel (docs/17, §3).

Blocos:
    FU1  regras (P41)
    FU2  propriedades de cada energético (componentes e misturas)
"""

from __future__ import annotations

from dataclasses import dataclass

# --------------------------------------------------------------------------
# BLOCO FU1 -- regras
# --------------------------------------------------------------------------


def load_rules(conn) -> dict[str, dict]:
    cur = conn.execute("SELECT * FROM P41_VehicleFuel ORDER BY SeqVF")
    cols = [d[0] for d in cur.description]
    return {r[0]: dict(zip(cols, r)) for r in cur}


def scenarios(rules: dict[str, dict]) -> list[str]:
    """Cenários de combustível da fase de uso, na ordem da planilha (E100, gasolina C,
    gasolina A, diesel B, gás veicular)."""
    return [k for k, r in rules.items() if r["ScenarioLabel"]]


def scenario_of(rules: dict[str, dict], label: str) -> str:
    """O cenário cujo rótulo é o combustível da análise (X19); E100 se não houver."""
    return next((k for k, r in rules.items() if r["ScenarioLabel"] == label), "E100")


# --------------------------------------------------------------------------
# BLOCO FU2 -- propriedades
#   Mistura (M4 P14, P15): MJ/u ponderado pelo volume; g/MJ ponderado pela energia.
#   Anidro (Control Panel P100): fator do E100 x F100R.
# --------------------------------------------------------------------------
@dataclass(frozen=True)
class FuelProps:
    idvf: str
    unit: str
    mj_per_unit: float
    g_per_mj: float
    share: float | None = None          # teor do componente renovável (misturas)
    family: str | None = None           # família do motor nos cenários de uso (GE, Diesel)

    @property
    def g_per_unit(self) -> float:
        return self.mj_per_unit * self.g_per_mj


def properties(rules: dict[str, dict], p) -> dict[str, FuelProps]:
    """`p` é um core.sizing.Params (valores efetivos de P30)."""
    out: dict[str, FuelProps] = {}

    def get(k: str) -> FuelProps:
        if k in out:
            return out[k]
        r = rules[k]
        if r["Role"] == "Blend":
            fos, bio = get(r["FossilIDVF"]), get(r["BioIDVF"])
            t = p(r["ShareIDCP"])
            mj = t * bio.mj_per_unit + (1 - t) * fos.mj_per_unit
            g = (t * bio.mj_per_unit * bio.g_per_mj
                 + (1 - t) * fos.mj_per_unit * fos.g_per_mj) / mj
            out[k] = FuelProps(k, r["UnitVF"], mj, g, t, r["EngineFamily"])
        else:
            if r["GHGIDCP"]:
                g = p(r["GHGIDCP"])
            else:
                g = get(r["GHGBaseIDVF"]).g_per_mj * p(r["GHGRatioIDCP"])
            out[k] = FuelProps(k, r["UnitVF"], p(r["MJIDCP"]), g, None, r["EngineFamily"])
        return out[k]

    for k in rules:
        get(k)
    return out
