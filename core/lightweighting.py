"""Redução de massa por substituição de materiais (M5, B5). Sem Streamlit, sem estado.

Reproduz a aba 'M5 Lightweighting' da planilha: parte do aço comum (material 1) de
carroceria e chassi (grupos A e B, sem bateria) é trocada por materiais mais leves. Cada
substituto i recebe a fração s_i do aço (teores X132 a X137) e entra com a massa
aço × s_i × MSR_i (razões X139 a X144); o aço que fica é aço × (1 − Σ s_i) (M5 X18, X20 a
X32, regras I79 a I81). O fator de emissão é o da lista da análise; o do HSLA, que não está
na lista, é o do aço × LW_HSLA_EFR (M5 D32).

A troca é feita no veículo (C02 e C03) antes dos totais: a massa e o GEE de fabricação do
veículo mais leve são os que a rodada usa, e a equalização (B3) refaz motor, gerador e
bateria com essa massa, como a equalização circular da planilha (I82).

Blocos:
    LW1  regras (P76 + P44) e configuração da análise (P30)
    LW2  troca de materiais em C02 e C03
    LW3  efeito por material (C28) e custo de matéria-prima (I83)
"""

from __future__ import annotations

from dataclasses import dataclass, field

import pandas as pd

GROUPS = ("A", "B")
STEEL = "1"


# --------------------------------------------------------------------------
# BLOCO LW1 -- regras e configuração
# --------------------------------------------------------------------------
@dataclass(frozen=True)
class Settings:
    """Configuração da redução de massa de uma análise (valores efetivos de P30)."""
    shares: dict[str, float]                       # IDM do substituto -> teor do aço
    msr: dict[str, float]                          # IDM do substituto -> kg por kg de aço
    costs: dict[str, float]                        # IDM -> US$/kg (todos os do mapa)
    ef_ratio: dict[str, tuple[str, float]]         # IDM -> (IDM base, razão) (HSLA)
    names: dict[str, str] = field(default_factory=dict)
    order: tuple[str, ...] = ()

    @property
    def replaced_share(self) -> float:
        return sum(self.shares.values())


def is_on(p) -> bool:
    """X130 ('Is Lightweighting on?'), espelho de D06.LightweightingOn."""
    v = p.text("X130", "No") if hasattr(p, "text") else p.get("X130", "No")
    return str(v).strip().lower() in ("yes", "1", "true", "on")


def load_rules(base) -> pd.DataFrame:
    """P76 com o nome e o custo de P44. `base` é o dicionário de core.loader ou uma conexão."""
    if hasattr(base, "execute"):
        return pd.read_sql_query(
            "SELECT m.*, l.DsLM, l.CostUSDkg AS LibraryCost FROM P76_LightweightMaterialMap m "
            "JOIN P44_LightweightMaterial l USING (IDLM) ORDER BY m.SeqLMM", base)
    m, lib = base.get("P76"), base.get("P44")
    if m is None or lib is None or not len(m):
        return pd.DataFrame()
    return (m.merge(lib[["IDLM", "DsLM", "CostUSDkg"]].rename(
        columns={"CostUSDkg": "LibraryCost"}), on="IDLM", how="left")
        .sort_values("SeqLMM").reset_index(drop=True))


def settings(rules: pd.DataFrame, p, *, force: bool = False,
             shares: dict[str, float] | None = None) -> Settings | None:
    """Configuração com os valores `p` (core.sizing.Params ou dict). None com a redução
    desligada (a não ser com `force`, usado pelas prévias). `shares` substitui os teores
    (varredura da T32)."""
    if rules is None or not len(rules) or (not force and not is_on(p)):
        return None

    def val(idcp, default=0.0):
        if not idcp or (isinstance(idcp, float) and pd.isna(idcp)):
            return default
        v = p(idcp, default) if callable(p) else p.get(idcp, default)
        return float(v if v is not None else default)

    teor, msr, custo, razao, nomes = {}, {}, {}, {}, {}
    for r in rules.itertuples():
        nomes[r.IDM] = r.DsLM
        c = val(r.CostIDCP, None) if isinstance(r.CostIDCP, str) else None
        custo[r.IDM] = c if c is not None else (float(r.LibraryCost)
                                                if pd.notna(r.LibraryCost) else None)
        if r.Role == "Substitute":
            teor[r.IDM] = val(r.ShareIDCP)
            msr[r.IDM] = val(r.MSRIDCP)
        if isinstance(r.EFBaseIDM, str) and r.EFBaseIDM:
            razao[r.IDM] = (r.EFBaseIDM, val(r.EFRatioIDCP, 1.0))
    if shares is not None:
        teor = {k: float(shares.get(k, 0.0)) for k in teor}
    if sum(teor.values()) > 1 + 1e-12:
        raise ValueError(f"I79: the steel shares replaced add up to "
                         f"{sum(teor.values()):.0%}, above 100%")
    if any(v < 0 for v in teor.values()) or any(v < 0 for v in msr.values()):
        raise ValueError("I79: shares and substitution ratios cannot be negative")
    return Settings(teor, msr, custo, razao, nomes, tuple(rules["IDM"]))


def scale_shares(s: Settings, total: float) -> dict[str, float]:
    """Teores com a mesma proporção entre substitutos e soma `total` (varredura da T32).
    Sem substituto escolhido, tudo vai para o alumínio em chapa (4a), como no R11."""
    soma = s.replaced_share
    if soma <= 0:
        return {k: (total if k == "4a" else 0.0) for k in s.shares}
    return {k: v / soma * total for k, v in s.shares.items()}


# --------------------------------------------------------------------------
# BLOCO LW2 -- troca de materiais em C02 e C03
# --------------------------------------------------------------------------
def _ef(ef_lookup: dict[str, float], idm: str, s: Settings) -> float | None:
    if idm in s.ef_ratio:
        base_idm, k = s.ef_ratio[idm]
        b = ef_lookup.get(base_idm)
        return None if b is None else float(b) * k
    v = ef_lookup.get(idm)
    return None if v is None or pd.isna(v) else float(v)


def apply(c02: pd.DataFrame, c03: pd.DataFrame, s: Settings,
          ef_lookup: dict[str, float]) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """(C02, C03, efeito) do veículo mais leve. `ef_lookup` = {IDM: fator} da lista da
    análise. O efeito (LW3) tem uma linha por material do mapa (P76)."""
    c02 = c02.copy()
    c03 = c03.copy()
    antes = _ab_by_material(c03)
    total = s.replaced_share
    novas = []
    for g in GROUPS:
        aco = (c03["IDGG"] == g) & (c03["IDM"].astype(str) == STEEL) & (c03["CountsAsMass"] == 1)
        m_aco = float(c03.loc[aco, "MassIDMpGG"].sum())
        if m_aco <= 0 or total <= 0:
            continue
        ef_aco = _ef(ef_lookup, STEEL, s)
        for col in ("MassIDMpGG", "Quantity"):
            c03.loc[aco, col] = c03.loc[aco, col].astype(float) * (1 - total)
        if ef_aco is not None:
            c03.loc[aco, "GHGIDMpGG"] = c03.loc[aco, "MassIDMpGG"] * ef_aco
        delta = -m_aco * total
        for idm, teor in s.shares.items():
            if teor <= 0:
                continue
            m = m_aco * teor * s.msr[idm]
            delta += m
            ef = _ef(ef_lookup, idm, s)
            linha = (c03["IDGG"] == g) & (c03["IDM"].astype(str) == idm) & \
                (c03["CountsAsMass"] == 1)
            if linha.any():
                i = c03.index[linha][0]
                c03.loc[i, "MassIDMpGG"] = float(c03.loc[i, "MassIDMpGG"]) + m
                c03.loc[i, "Quantity"] = float(c03.loc[i, "Quantity"]) + m
                if ef is not None:
                    c03.loc[i, "GHGIDMpGG"] = float(c03.loc[i, "MassIDMpGG"]) * ef
            else:
                novas.append({"IDGG": g, "IDM": idm, "DsM": s.names.get(idm, idm),
                              "ShareRole": "material", "MshareGG": 0.0,
                              "MassIDMpGG": m, "Quantity": m, "EF": ef,
                              "GHGIDMpGG": m * (ef or 0.0), "HasFactor": int(ef is not None),
                              "CountsAsMass": 1})
        c02.loc[c02["IDGG"] == g, "MassIDGG"] = \
            c02.loc[c02["IDGG"] == g, "MassIDGG"].astype(float) + delta
    if novas:
        c03 = pd.concat([c03, pd.DataFrame(novas)], ignore_index=True)
    depois = _ab_by_material(c03)
    return c02, c03, effect(antes, depois, s, ef_lookup)


def _ab_by_material(c03: pd.DataFrame) -> dict[str, tuple[float, float]]:
    """{IDM: (massa, GEE)} de carroceria e chassi (M2 linhas 284 a 314)."""
    ab = c03[c03["IDGG"].isin(GROUPS) & (c03["CountsAsMass"] == 1)].copy()
    ab["IDM"] = ab["IDM"].astype(str)
    g = ab.groupby("IDM")[["MassIDMpGG", "GHGIDMpGG"]].sum()
    return {k: (float(r.MassIDMpGG), float(r.GHGIDMpGG)) for k, r in g.iterrows()}


# --------------------------------------------------------------------------
# BLOCO LW3 -- efeito por material e custo
# --------------------------------------------------------------------------
def effect(antes: dict, depois: dict, s: Settings, ef_lookup: dict[str, float]) -> pd.DataFrame:
    """Uma linha por material do mapa: massa, GEE e custo antes e depois (M5 P:AD)."""
    linhas = []
    for idm in s.order:
        m0, g0 = antes.get(idm, (0.0, 0.0))
        m1, g1 = depois.get(idm, (0.0, 0.0))
        c = s.costs.get(idm)
        ef = _ef(ef_lookup, idm, s)
        linhas.append(dict(IDM=idm, DsLM=s.names.get(idm), OriginalKg=m0, ReducedKg=m1, EF=ef,
                           OriginalGHGKg=g0, ReducedGHGKg=g1, CostUSDkg=c,
                           OriginalCostUSD=None if c is None else m0 * c,
                           ReducedCostUSD=None if c is None else m1 * c))
    return pd.DataFrame(linhas)


def summary(eff: pd.DataFrame) -> dict:
    """Totais de carroceria e chassi (M5 linhas 5, 7, 11, 15 e 16)."""
    if eff is None or not len(eff):
        return dict(OriginalKg=0.0, ReducedKg=0.0, DeltaKg=0.0, DeltaGHGKg=0.0,
                    OriginalCostUSD=0.0, ReducedCostUSD=0.0, DeltaCostUSD=0.0)
    o, r = float(eff["OriginalKg"].sum()), float(eff["ReducedKg"].sum())
    go, gr = float(eff["OriginalGHGKg"].sum()), float(eff["ReducedGHGKg"].sum())
    co, cr = float(eff["OriginalCostUSD"].fillna(0).sum()), \
        float(eff["ReducedCostUSD"].fillna(0).sum())
    return dict(OriginalKg=o, ReducedKg=r, DeltaKg=r - o, OriginalGHGKg=go, ReducedGHGKg=gr,
                DeltaGHGKg=gr - go, OriginalCostUSD=co, ReducedCostUSD=cr,
                DeltaCostUSD=cr - co)
