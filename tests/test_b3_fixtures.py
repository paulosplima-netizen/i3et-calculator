"""B3 (M3), passo 3: fixtures de ciclos, normas, motorizações e parâmetros novos.

Confere a base de referência contra a planilha (tests/fixtures/b3_reference.json, gerado
por tools/extract_b3_reference.py) e as regras I63 e I64 (docs/15).
"""

from __future__ import annotations

import json
import math
import os
import sqlite3

import pytest

from core import schema

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join(REPO, "data", "base_referencia.sqlite")
REF = os.path.join(REPO, "tests", "fixtures", "b3_reference.json")


@pytest.fixture(scope="module")
def conn():
    c = sqlite3.connect(BASE)
    yield c
    c.close()


@pytest.fixture(scope="module")
def ref():
    with open(REF, encoding="utf-8") as fh:
        return json.load(fh)


def test_tabelas_do_b3_existem_e_entram_no_hash(conn):
    nomes = schema.table_names(conn)
    assert set(schema.TABLES_013) <= nomes
    assert not set(schema.PARAM_TABLES_013) & set(schema.EDITORIAL_TABLES)


def test_seis_ciclos_e_quatro_normas(conn):
    assert [r[0] for r in conn.execute("SELECT IDTC FROM P37_TestCycle ORDER BY IDTC")] == \
        ["FTP75", "HWFET", "NBR6601", "NBR7024", "NEDC", "WLTC3B"]
    assert {r[0] for r in conn.execute("SELECT IDTN FROM P39_TestNorm")} == \
        {"NBR", "EPA", "NEDC", "WLTC"}


def test_i63_segundos_sem_lacuna_e_distancia(conn):
    for idtc, dur, dist in conn.execute("SELECT IDTC, DurationS, DistanceKm FROM P37_TestCycle"):
        pts = conn.execute("SELECT Second, SpeedKmh, AccelMs2 FROM P38_TestCyclePoint "
                           "WHERE IDTC = ? ORDER BY Second", (idtc,)).fetchall()
        assert [p[0] for p in pts] == list(range(1, dur + 1)), idtc
        assert min(p[1] for p in pts) >= 0
        km = sum(v / 3.6 + a / 2 for _, v, a in pts) / 1000
        assert km == pytest.approx(dist, rel=1e-9), idtc


def test_ciclos_iguais_a_planilha(conn, ref):
    """Distância (C13) e duração (C14) de cada guia EID-ICEV_<ciclo>."""
    for idtc, dur, dist in conn.execute("SELECT IDTC, DurationS, DistanceKm FROM P37_TestCycle"):
        planilha = ref["cycles"][idtc]
        assert dist == pytest.approx(planilha["13"], rel=1e-9), idtc
        assert dur == planilha["14"], idtc


def test_i64_pesos_somam_um(conn):
    for idtn, soma in conn.execute("SELECT IDTN, SUM(Weight) FROM P39_TestNorm GROUP BY IDTN"):
        assert soma == pytest.approx(1.0, abs=1e-12), idtn


def test_pesos_iguais_aos_da_planilha(conn, ref):
    w = dict(conn.execute("SELECT IDTC, Weight FROM P39_TestNorm"))
    assert w["NBR6601"] == ref["m3_weights"]["E47"]
    assert w["FTP75"] == ref["m3_weights"]["E48"]


def test_parametros_novos_em_p30_com_o_valor_da_planilha(conn, ref):
    p = dict(conn.execute("SELECT IDCP, DefaultValue FROM P30_ControlParam "
                          "WHERE IDCP IN ('M4W73','M4P42','M4P67','M4P78','M3E47','M3E48',"
                          "'CPV35')"))
    assert len(p) == 7
    m4 = ref["m4"]
    assert p["M4W73"] == m4["W"]["73"] == 2.3        # bateria de HEV e SHEV: parametro
    assert p["M4P42"] == m4["P"]["42"]
    assert p["M4P67"] == m4["P"]["67"]
    assert p["M4P78"] == m4["P"]["78"]
    assert p["M3E47"] == ref["m3_weights"]["E47"]


def test_p40_aponta_so_para_parametros_existentes(conn):
    cols = [r[1] for r in conn.execute("PRAGMA table_info(P40_PowertrainSystem)")
            if r[1].endswith("IDCP")]
    ids = {r[0] for r in conn.execute("SELECT IDCP FROM P30_ControlParam")}
    for row in conn.execute(f"SELECT IDVPT, {', '.join(cols)} FROM P40_PowertrainSystem"):
        for c, v in zip(cols, row[1:]):
            assert v is None or v in ids, (row[0], c, v)


def test_p40_regras_de_bateria(conn):
    regra = dict(conn.execute("SELECT IDVPT, BatteryRule FROM P40_PowertrainSystem"))
    assert regra == {"ICEV": "None", "HEV": "Parameter", "SHEV": "Parameter",
                     "PHEV": "Range", "SPHEV": "Range", "BEV": "Range"}


def test_parametros_de_p40_reproduzem_o_m4(conn, ref):
    """Os parâmetros apontados por P40 têm os valores que o M4 usa (linhas 50 a 58)."""
    val = dict(conn.execute("SELECT IDCP, DefaultValue FROM P30_ControlParam"))
    m4 = ref["m4"]
    col = {"HEV": "V", "SHEV": "W", "PHEV": "X", "SPHEV": "Y", "BEV": "Z"}
    linha = {"PlugIDCP": "50", "MotorEffIDCP": "51", "RangeExtenderIDCP": "53",
             "TransmissionIDCP": "54", "RBUsageIDCP": "55", "RTEIDCP": "56",
             "PowerElecIDCP": "57", "GeneratorIDCP": "58"}
    for pt, c in col.items():
        row = dict(zip(["IDVPT"] + list(linha), conn.execute(
            f"SELECT IDVPT, {', '.join(linha)} FROM P40_PowertrainSystem WHERE IDVPT = ?",
            (pt,)).fetchone()))
        for campo, r in linha.items():
            if row[campo] and r in m4[c]:
                assert val[row[campo]] == pytest.approx(m4[c][r], rel=1e-12), (pt, campo)


def test_gabarito_tem_as_48_colunas_do_m3(ref):
    assert len(ref["m3"]) == 48
    assert ref["m3"]["F"]["1"] == "EID_NBR_ICEV" and ref["m3"]["BA"]["1"] == "PD_WLTC_BEV"
    assert "iterateCount=\"50\"" in ref["excel_calc"]
    assert not math.isnan(ref["m4"]["U"]["69"])


def test_massa_adicional_padrao_e_a_carga_da_norma(conn, ref):
    """I70: a forma padrao e Standard (136 kg da NBR 6601 para todas as motorizacoes)."""
    p = {r[0]: r[1:] for r in conn.execute(
        "SELECT IDCP, DefaultValue, DefaultText FROM P30_ControlParam WHERE IDCP LIKE 'AM_%' "
        "OR IDCP LIKE 'M4_75'")}
    assert p["AM_METHOD"] == (None, "Standard")
    assert p["AM_DRIVER"][0] == 75
    for col in "UVWXY":
        assert p[f"M4{col}75"][0] == ref["m4"][col]["75"] == 50
    for pt in ("U", "V", "W", "X", "Y", "Z"):
        assert ref["m4"][pt]["78"] == 136


def test_tanque_por_motorizacao_e_bev_sem_tanque(conn):
    tanque = dict(conn.execute("SELECT IDVPT, TankVolumeIDCP FROM P40_PowertrainSystem"))
    assert tanque == {"ICEV": "M4U75", "HEV": "M4V75", "SHEV": "M4W75", "PHEV": "M4X75",
                      "SPHEV": "M4Y75", "BEV": None}
