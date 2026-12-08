"""Catalogo de parametros do painel de controle: valor efetivo (Fase A, passo 4).

P30 e o catalogo (205 parametros, imutavel); D08 guarda so o que o usuario
alterou, por analise. Os tres perfis (Basic, Expert, Expanded) sao interligados
(decisao de 21/11/2026): alterar um parametro grava o mesmo valor nos tres, e
restaurar apaga nos tres. O valor efetivo e:

    1. o valor de D08 para o perfil ativo, se existir;
    2. senao, P30.DefaultValue (ou DefaultText), igual nos tres perfis.
       P30.BasicValue fica gravado como na planilha e nao e usado
       (decisao de 17/11/2026).

Valor fora da faixa gera aviso e nunca bloqueia. Parametro calculado nao
aceita valor do usuario (regra I20).

Blocos:
    CT1  valor efetivo
    CT2  faixa
    CT3  alterar e restaurar

Este modulo nao importa streamlit.
"""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from datetime import datetime, timezone

PROFILES = ("Basic", "Expert", "Expanded")

#: Parametros que a T03 define (combustivel, norma, curva, lista de fatores). Desde a
#: 0.14.0 tambem se editam na T04, pela funcao set_config, que grava no mesmo lugar que a
#: T03 (decisao do autor de 07/12/2026). Na T48 continuam fora da revisao de faixas.
CONFIG_LINKED = {"Fuel considered in Graphs", "Test Cycle", "Daily Distance CDF",
                 "Emission Factors List"}

#: IDCP -> coluna de D06. X19 e X27 sao valores de parametro (D08), com a coluna de D06 como
#: espelho para o titulo da analise; X31 e X90 vivem em D06 (e X90 tambem em D02, por caso).
CONFIG_PARAMS = {"X19": "FuelScenario", "X27": "DistanceCurve", "X31": "TestNorm",
                 "X90": "IDEFV", "X130": "LightweightingOn"}
TEST_NORMS = ["NBR", "EPA", "NEDC", "WLTC"]


#: Eficiências do motor do HEV e do PHEV (I77): produto da eficiência anterior pelo fator
#: LPS da família, como no Control Panel (Z37 = Z35 x Z36, Z39 = Z37 x Z38). Calculadas,
#: na ordem desta lista, a partir dos valores efetivos.
LPS_DERIVED = (("X37", "X35", "X36"), ("X39", "X37", "X38"),
               ("X42", "X40", "X41"), ("X44", "X42", "X43"),
               ("X47", "X45", "X46"), ("X49", "X47", "X48"))

#: Parâmetros que saíram do catálogo e são ignorados se ainda estiverem num projeto antigo.
RETIRED = {"LPS_METHOD"}


@dataclass(frozen=True)
class Effective:
    idcp: str
    value: float | None
    text: str | None
    source: str            # 'Default' ou 'User'
    out_of_range: bool


def _check_profile(profile: str) -> None:
    if profile not in PROFILES:
        raise ValueError(f"unknown profile: {profile!r}")


# --------------------------------------------------------------------------
# BLOCO CT2 -- faixa
#   Devolve : True quando o valor esta fora de [Min, Max]. Faixa invertida ou
#             ausente (ha tres no catalogo) nunca acusa: o valor e gravado
#             como esta e o relatorio de divergencias lista a faixa.
# --------------------------------------------------------------------------
def is_out_of_range(value: float | None, lo: float | None, hi: float | None) -> bool:
    if value is None or lo is None or hi is None or lo > hi:
        return False
    return value < lo or value > hi


# --------------------------------------------------------------------------
# BLOCO CT1 -- valor efetivo
#   Le      : P30 e D08 (analise e perfil).
#   Devolve : {IDCP: Effective} para os 205 parametros.
# --------------------------------------------------------------------------
def effective_values(conn: sqlite3.Connection, ida: int, profile: str) -> dict[str, Effective]:
    _check_profile(profile)
    user = {idcp: (v, t) for idcp, v, t in conn.execute(
        "SELECT IDCP, Value, ValueText FROM D08_ControlParamValue "
        "WHERE IDA = ? AND Profile = ?", (ida, profile))}
    out: dict[str, Effective] = {}
    for idcp, dv, dt, lo, hi in conn.execute(
            "SELECT IDCP, DefaultValue, DefaultText, MinValue, MaxValue FROM P30_ControlParam"):
        if idcp in user:
            v, t = user[idcp]
            out[idcp] = Effective(idcp, v, t, "User", is_out_of_range(v, lo, hi))
        else:
            out[idcp] = Effective(idcp, dv, dt, "Default", is_out_of_range(dv, lo, hi))
    d06 = conn.execute("SELECT TestNorm, IDEFV, LightweightingOn FROM D06_Analysis "
                       "WHERE IDA = ?", (ida,)).fetchone()
    if d06:
        # norma, lista de fatores e reducao de massa vivem na definicao da analise (T03/T04)
        for idcp, txt in (("X31", d06[0]), ("X90", d06[1]),
                          ("X130", "Yes" if d06[2] else "No")):
            if idcp in out and txt:
                out[idcp] = Effective(idcp, None, txt, "Analysis", False)
    return derive(out)


def config_options(conn: sqlite3.Connection, idcp: str) -> list[str]:
    """Opcoes validas de um parametro da configuracao da analise (CONFIG_PARAMS)."""
    if idcp == "X31":
        return list(TEST_NORMS)
    if idcp == "X90":
        return [r[0] for r in conn.execute(
            "SELECT IDEFV FROM P10_EFVersion UNION SELECT IDEFV FROM D04_UserEFVersion "
            "ORDER BY IDEFV")]
    if idcp == "X27":
        return [r[0] for r in conn.execute(
            "SELECT DISTINCT IDProfile FROM P42_DailyDistanceCurve ORDER BY IDProfile")]
    if idcp == "X130":
        return ["No", "Yes"]
    if idcp == "X19":
        ut = conn.execute("SELECT utCP FROM P30_ControlParam WHERE IDCP = 'X19'").fetchone()
        return [o.strip() for o in (ut[0] if ut else "").split(",") if o.strip()]
    raise KeyError(f"{idcp} is not an analysis configuration parameter")


def set_config(conn: sqlite3.Connection, ida: int, idcp: str, text: str, *,
               source: str = "User, T04") -> None:
    """Muda um parametro da configuracao da analise (T03 ou T04). A rodada ja congelada nao
    muda; a proxima congela o novo valor."""
    if text not in config_options(conn, idcp):
        raise ValueError(f"{text!r} is not an option of {idcp}")
    col = CONFIG_PARAMS[idcp]
    if idcp in ("X19", "X27"):
        padrao = conn.execute("SELECT DefaultText FROM P30_ControlParam WHERE IDCP = ?",
                              (idcp,)).fetchone()[0]
        if text == padrao:
            conn.execute("DELETE FROM D08_ControlParamValue WHERE IDA = ? AND IDCP = ?",
                         (ida, idcp))
        else:
            agora = datetime.now(timezone.utc).isoformat(timespec="seconds")
            for perfil in PROFILES:
                conn.execute(
                    "INSERT OR REPLACE INTO D08_ControlParamValue (IDA, IDCP, Profile, Value, "
                    "ValueText, ValueSource, UpdatedAt) VALUES (?, ?, ?, NULL, ?, ?, ?)",
                    (ida, idcp, perfil, text, source, agora))
    conn.execute(f"UPDATE D06_Analysis SET {col} = ? WHERE IDA = ?",
                 (int(text == "Yes") if idcp == "X130" else text, ida))
    if idcp == "X90":
        conn.execute("UPDATE D02_EvaluationAlternative SET IDEFV = ? WHERE (IDV, IDEA) IN "
                     "(SELECT IDV, IDEA FROM D07_AnalysisVehicle WHERE IDA = ?)", (text, ida))
    conn.commit()


def derive(out: dict[str, Effective]) -> dict[str, Effective]:
    """Recalcula as eficiências do HEV e do PHEV a partir do ICEV e dos fatores LPS e tira
    os parâmetros aposentados."""
    for alvo, a, b in LPS_DERIVED:
        if alvo in out and a in out and b in out and None not in (out[a].value, out[b].value):
            out[alvo] = Effective(alvo, out[a].value * out[b].value, None, "Default", False)
    # B5: soma dos teores de aco substituido (Control Panel Z131 = SUM(Z132:Z137))
    teores = [out[f"X{n}"].value for n in range(132, 138) if f"X{n}" in out]
    if "X131" in out and teores and None not in teores:
        out["X131"] = Effective("X131", float(sum(teores)), None, "Default", False)
    for idcp in RETIRED:
        out.pop(idcp, None)
    return out


# --------------------------------------------------------------------------
# BLOCO CT3 -- alterar e restaurar
#   set_value grava ou substitui a linha de D08; restore a apaga.
#   Parametro calculado e recusado (I20); a origem do valor e obrigatoria (I27).
# --------------------------------------------------------------------------
#: Teores do aço comum substituído na redução de massa (B5): a soma não passa de 1 (I79).
STEEL_SHARES = ("X132", "X133", "X134", "X135", "X136", "X137")


def check_steel_shares(conn: sqlite3.Connection, ida: int, idcp: str,
                       value: float | None) -> None:
    """I79 na gravação: recusa o teor que levaria a soma dos teores de aço substituído acima
    de 100%. `value` None = voltar ao padrão (Restore)."""
    if idcp not in STEEL_SHARES:
        return
    ef = effective_values(conn, ida, "Expert")
    if value is None:
        value = conn.execute("SELECT DefaultValue FROM P30_ControlParam WHERE IDCP = ?",
                             (idcp,)).fetchone()[0]
    soma = sum(float(value or 0.0) if k == idcp else float(ef[k].value or 0.0)
               for k in STEEL_SHARES if k in ef)
    if soma > 1 + 1e-12:
        raise ValueError(f"The steel shares replaced would add up to {soma:.1%} (above 100%, "
                         "rule I79): reduce another share first.")


#: Vida do veículo em anos = horizonte do custo de ciclo de vida (B6): de 5 a 25 anos (I85).
HORIZON = ("F91", 5.0, 25.0)


def check_horizon(idcp: str, value: float | None) -> None:
    """I85 na gravação: recusa vida em anos fora de 5 a 25 (horizonte do M6)."""
    if idcp != HORIZON[0] or value is None:
        return
    if not HORIZON[1] <= float(value) <= HORIZON[2]:
        raise ValueError(f"The vehicle lifespan in years is the horizon of the life-cycle "
                         f"cost: it must be between {HORIZON[1]:g} and {HORIZON[2]:g} years "
                         "(rule I85).")


def check_battery(idcp: str, value: float | None, text: str | None) -> None:
    """Bateria de tração pela vida da bateria (08/12/2026): método válido e fração de segunda
    vida entre 0 e 1."""
    if idcp == "BATT_METHOD" and text is not None and text not in ("Workbook", "BatteryLife"):
        raise ValueError("BATT_METHOD must be Workbook or BatteryLife.")
    if idcp == "BATT_SECOND_LIFE" and value is not None and not 0.0 <= float(value) <= 1.0:
        raise ValueError("The second-life share must be between 0 and 1.")
    if idcp == "X75" and value is not None and float(value) <= 0:
        raise ValueError("The battery lifespan must be greater than zero.")


def set_value(conn: sqlite3.Connection, ida: int, idcp: str, profile: str, *,
              value: float | None = None, text: str | None = None, source: str) -> bool:
    """Grava a alteracao nos tres perfis (interligados). Devolve True quando o valor
    ficou fora da faixa (aviso). `profile` e o perfil de onde veio a edicao."""
    _check_profile(profile)
    if not source or not source.strip():
        raise ValueError("ValueSource must not be empty")
    if (value is None) == (text is None):
        raise ValueError("exactly one of value and text must be given")
    row = conn.execute("SELECT IsCalculated, MinValue, MaxValue FROM P30_ControlParam "
                       "WHERE IDCP = ?", (idcp,)).fetchone()
    if row is None:
        raise KeyError(f"unknown parameter: {idcp}")
    if row[0]:
        raise ValueError(f"{idcp} is calculated and takes no user value")
    check_steel_shares(conn, ida, idcp, value)
    check_horizon(idcp, value)
    check_battery(idcp, value, text)
    agora = datetime.now(timezone.utc).isoformat(timespec="seconds")
    for perfil in PROFILES:
        conn.execute(
            "INSERT OR REPLACE INTO D08_ControlParamValue "
            "(IDA, IDCP, Profile, Value, ValueText, ValueSource, UpdatedAt) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (ida, idcp, perfil, value, text, source.strip(), agora))
    return is_out_of_range(value, row[1], row[2])


def restore(conn: sqlite3.Connection, ida: int, idcp: str, profile: str) -> bool:
    """Apaga a alteracao (Restore default) nos tres perfis. Devolve True se havia linha."""
    _check_profile(profile)
    check_steel_shares(conn, ida, idcp, None)
    cur = conn.execute("DELETE FROM D08_ControlParamValue WHERE IDA = ? AND IDCP = ?",
                       (ida, idcp))
    return cur.rowcount > 0


@dataclass(frozen=True)
class EditPreview:
    """O que uma alteracao faria, para mostrar antes de confirmar."""
    idcp: str
    name: str
    unit: str | None
    ida: int
    profile: str
    current_value: float | None
    current_text: str | None
    current_source: str            # 'Default' ou 'User'
    catalog_value: float | None
    catalog_text: str | None
    new_value: float | None
    new_text: str | None
    lo: float | None
    hi: float | None
    out_of_range: bool
    changed: bool
    profiles: tuple[str, ...]


def edit_preview(conn: sqlite3.Connection, ida: int, idcp: str, profile: str, *,
                 value: float | None = None, text: str | None = None) -> EditPreview:
    """Compara o valor efetivo da analise com o novo valor, sem gravar."""
    _check_profile(profile)
    row = conn.execute("SELECT DsCP, utCP, DefaultValue, DefaultText, MinValue, MaxValue "
                       "FROM P30_ControlParam WHERE IDCP = ?", (idcp,)).fetchone()
    if row is None:
        raise KeyError(f"unknown parameter: {idcp}")
    cur = effective_values(conn, ida, profile)[idcp]
    changed = (value is not None and (cur.value is None or abs(value - cur.value) > 1e-12)) \
        or (text is not None and text != cur.text)
    return EditPreview(idcp, row[0], row[1], ida, profile, cur.value, cur.text, cur.source,
                       row[2], row[3], value, text, row[4], row[5],
                       is_out_of_range(value, row[4], row[5]), bool(changed), PROFILES)


def restore_all(conn: sqlite3.Connection, ida: int) -> int:
    """Apaga todas as alteracoes da analise (os tres perfis). Devolve quantos parametros
    voltaram ao valor da planilha."""
    cur = conn.execute("SELECT COUNT(DISTINCT IDCP) FROM D08_ControlParamValue WHERE IDA = ?",
                       (ida,))
    n = cur.fetchone()[0]
    conn.execute("DELETE FROM D08_ControlParamValue WHERE IDA = ?", (ida,))
    return n


def restore_profile(conn: sqlite3.Connection, ida: int, profile: str) -> int:
    """Compatibilidade: com os perfis interligados, equivale a `restore_all`."""
    _check_profile(profile)
    return restore_all(conn, ida)
