"""Base do B4 (esquema 0.14): energéticos do veículo, curvas de distância diária, série de
comparação dos fatores e parâmetros novos de P30 (docs/17)."""

from __future__ import annotations

import os
import sqlite3

import pytest

from core import schema

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@pytest.fixture(scope="module")
def conn():
    c = sqlite3.connect(os.path.join(REPO, "data", "base_referencia.sqlite"))
    yield c
    c.close()


def test_tabelas_do_b4_existem_e_entram_no_hash(conn):
    nomes = schema.table_names(conn)
    assert set(schema.TABLES_014) <= nomes
    assert not set(schema.PARAM_TABLES_014) & set(schema.EDITORIAL_TABLES)


def test_energeticos_e_misturas(conn):
    linhas = {r[0]: r[1:] for r in conn.execute(
        "SELECT IDVF, Role, UnitVF, FossilIDVF, BioIDVF, ShareIDCP, EngineFamily, ScenarioLabel "
        "FROM P41_VehicleFuel")}
    assert len(linhas) == 11
    assert linhas["GASC"][:5] == ("Blend", "L", "GASA", "ETHA", "X20")
    assert linhas["DSLB"][:5] == ("Blend", "L", "DSLA", "B100", "X21")
    assert linhas["VMB"][:5] == ("Blend", "Nm3", "CNG", "CBM", "X22")
    # I72: nenhuma mistura tem parametro proprio de MJ ou de fator
    assert conn.execute("SELECT COUNT(*) FROM P41_VehicleFuel WHERE Role = 'Blend' AND "
                        "(MJIDCP IS NOT NULL OR GHGIDCP IS NOT NULL)").fetchone()[0] == 0
    # cinco cenarios de combustivel, como as linhas 95 a 144 do M4
    cen = [r[0] for r in conn.execute("SELECT IDVF FROM P41_VehicleFuel WHERE ScenarioLabel "
                                      "IS NOT NULL ORDER BY SeqVF")]
    assert cen == ["E100", "GASC", "GASA", "DSLB", "VMB"]
    # todo parametro citado existe em P30
    faltam = conn.execute(
        "SELECT x FROM (SELECT MJIDCP x FROM P41_VehicleFuel UNION SELECT GHGIDCP "
        "FROM P41_VehicleFuel UNION SELECT ShareIDCP FROM P41_VehicleFuel UNION SELECT "
        "GHGRatioIDCP FROM P41_VehicleFuel) WHERE x IS NOT NULL AND x NOT IN "
        "(SELECT IDCP FROM P30_ControlParam)").fetchall()
    assert faltam == []


def test_curvas_de_distancia_diaria(conn):
    perfis = dict(conn.execute("SELECT IDProfile, COUNT(*) FROM P42_DailyDistanceCurve "
                               "GROUP BY 1"))
    assert perfis == {"SAE_J2841_EPA_USA": 3, "NBR_16567": 3, "WLTC_EU": 3}
    assert conn.execute("SELECT DISTINCT UpperKm FROM P42_DailyDistanceCurve WHERE Segment < 3 "
                        "ORDER BY 1").fetchall() == [(85.0,), (200.0,)]
    # os perfis sao as opcoes do X27
    opcoes = conn.execute("SELECT utCP FROM P30_ControlParam WHERE IDCP = 'X27'").fetchone()[0]
    for p in perfis:
        assert p in opcoes


def test_serie_de_comparacao_e_parametros_novos(conn):
    assert conn.execute("SELECT COUNT(*) FROM P75_FuelFactorReference").fetchone()[0] == 5
    novos = dict(conn.execute(
        "SELECT IDCP, COALESCE(DefaultText, DefaultValue) FROM P30_ControlParam WHERE IDCP IN "
        "('F100R', 'UF_METHOD', 'UF_ENTERED', 'LPS_METHOD', 'DDP_MAXKM')"))
    # LPS_METHOD saiu em 07/12/2026: HEV e PHEV sempre ICEV x fatores LPS
    assert novos == {"F100R": 0.985, "UF_METHOD": "Calculated",
                     "DDP_MAXKM": 700.0, "UF_ENTERED": 0.7418159050858829}
