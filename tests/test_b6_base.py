"""B6 (M6, custo de ciclo de vida), passo 2: esquema 0.16, parametros e gabarito."""

from __future__ import annotations

import json
import os
import sqlite3

import pytest

from core import schema

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join(ROOT, "data", "base_referencia.sqlite")
REF = os.path.join(ROOT, "tests", "fixtures", "b6_reference.json")


@pytest.fixture(scope="module")
def conn():
    c = sqlite3.connect(BASE)
    yield c
    c.close()


def test_tabelas_do_b6_existem(conn):
    assert set(schema.TABLES_016) <= schema.table_names(conn)
    assert schema.SCHEMA_VERSION >= "0.16"


def test_grupos_de_custo(conn):
    g = dict(conn.execute("SELECT IDCG, COALESCE(MassGroups, '') FROM P45_CostGroup"))
    assert g == {"BODY_CHASSIS": "A,B", "POWERTRAIN": "D,E", "ELECTRIC": "C,F,G", "BATTERY": ""}


def test_regras_por_motorizacao_seguem_a_planilha(conn):
    r = {row[0]: row[1:] for row in conn.execute(
        "SELECT IDVPT, DepRateIDCP, MaintRatioIDCP, BatteryPriceIDCP, ElecHomeIDCP, "
        "ReplaceBattery FROM P46_CostRule")}
    assert r["ICEV"] == ("F194", None, None, None, 0)
    assert r["SHEV"] == ("F198", "F203", "X110", None, 0)     # PHEV + bateria do HEV
    assert r["SPHEV"] == ("F198", "F203", "X108", "LCC_PHEV_HOME", 1)
    assert r["BEV"] == ("F200", "F204", "X106", "F185", 1)


def test_parametros_novos_e_carbono_editavel(conn):
    n = conn.execute("SELECT COUNT(*) FROM P30_ControlParam WHERE IDCP LIKE 'LCC_%' "
                     "OR IDCP LIKE 'CM_%'").fetchone()[0]
    assert n == 17
    assert conn.execute("SELECT IsCalculated, DefaultValue FROM P30_ControlParam "
                        "WHERE IDCP = 'X121'").fetchone() == (0, 100.0)
    assert conn.execute("SELECT DefaultText FROM P30_ControlParam WHERE IDCP = "
                        "'LCC_CARBON_TIMING'").fetchone() == ("ByEvent",)


def test_gabarito_da_planilha_corrigida():
    ref = json.load(open(REF, encoding="utf-8"))["m6"]
    assert ref["G"]["204"] == pytest.approx(0.3362336, abs=1e-7)     # ICEV US$/km
    assert ref["L"]["204"] == pytest.approx(0.4309425, abs=1e-7)     # BEV US$/km
    assert ref["J"]["12"] == pytest.approx(4083.34, abs=0.01)         # Tabela Price
    assert ref["R"]["11"] == pytest.approx(519.008, abs=0.001)        # carbono da fabricacao


def test_horizonte_fica_entre_5_e_25_anos():
    from core import control_params
    with pytest.raises(ValueError, match="I85"):
        control_params.check_horizon("F91", 30)
    with pytest.raises(ValueError, match="I85"):
        control_params.check_horizon("F91", 4)
    control_params.check_horizon("F91", 20)
    control_params.check_horizon("X74", 400)       # outro parametro: nao se aplica
