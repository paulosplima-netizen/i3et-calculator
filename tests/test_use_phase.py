"""Núcleo do M4 (B4): energéticos, fator de utilização, fase de uso e berço ao túmulo, contra a
planilha (tests/fixtures/b4_reference.json, tools/extract_b4_reference.py)."""

from __future__ import annotations

import json
import os
import shutil
import sqlite3

import pytest

from core import control_params as cp
from core import cycles as cy
from core import fuels, project, run
from core import sizing as sz
from core import use_phase as up
from core import utility_factor as uf

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF = json.load(open(os.path.join(REPO, "tests", "fixtures", "b4_reference.json"),
                     encoding="utf-8"))
REF3 = json.load(open(os.path.join(REPO, "tests", "fixtures", "b3_reference.json"),
                      encoding="utf-8"))["m4"]
COL = dict(zip(sz.ORDER, "UVWXYZ"))
#: cenário -> primeira linha do bloco do M4 (km/u; +7 = uso em g/km)
SCEN = {"E100": 95, "GASC": 105, "GASA": 115, "DSLB": 125, "VMB": 135}


@pytest.fixture(scope="module")
def ctx():
    c = sqlite3.connect(os.path.join(REPO, "data", "base_referencia.sqlite"))
    p = sz.params_from_base(c)
    d = dict(conn=c, p=p, rules=sz.load_rules(c), frules=fuels.load_rules(c),
             cycles=cy.load_cycles(c),
             norms=cy.load_norms(c, {k: v for k, v in p.values.items()
                                     if isinstance(v, (int, float))}))
    d["props"] = fuels.properties(d["frules"], p)
    yield d
    c.close()


def m4(col, row):
    return REF["m4"][col].get(str(row))


def test_energeticos_e_misturas_reproduzem_o_m4(ctx):
    linhas = {"ELEC": (4, 6, 7), "E100": (8, 9, 10), "ETHA": (11, 12, 13), "GASC": (14, 15, 16),
              "GASA": (17, 18, 19), "B100": (20, 21, 22), "DSLB": (23, 24, 25),
              "DSLA": (26, 27, 28), "CBM": (29, 30, None), "VMB": (32, 33, 34),
              "CNG": (35, 36, 37)}
    for k, (mj, g, gl) in linhas.items():
        f = ctx["props"][k]
        assert f.mj_per_unit == pytest.approx(m4("P", mj), rel=1e-12)
        assert f.g_per_mj == pytest.approx(m4("P", g), rel=1e-12)
        if gl and k != "ELEC":
            assert f.g_per_unit == pytest.approx(m4("P", gl), rel=1e-12)


def test_fator_de_utilizacao_reproduz_o_perfil_e_o_painel(ctx):
    p = ctx["p"]
    curvas = uf.load_curves(ctx["conn"])
    ad = uf.annual_km(p)
    s = uf.summary(curvas["SAE_J2841_EPA_USA"], p("X24"), ad, p("X29"))
    d, cp = REF["upp"]["D"], REF["cp"]["P"]
    assert s["DaysBelow"] == pytest.approx(d["17"], rel=1e-14)
    assert s["AvgBelowKm"] == pytest.approx(d["15"], rel=1e-14)
    assert s["AvgAboveKm"] == pytest.approx(d["16"], rel=1e-14)
    assert s["ElectricKmYear"] == pytest.approx(cp["29"], rel=1e-14)
    assert s["UF"] == pytest.approx(cp["31"], rel=1e-14)
    assert s["UF"] == pytest.approx(p("X30"), rel=1e-14)     # o UF gravado no painel
    dist = uf.distribution(curvas["SAE_J2841_EPA_USA"], ad)["rows"]
    for i, row in enumerate(dist[:660]):
        for col, k in (("U", "DailyKm"), ("AA", "CumDays"), ("AB", "CumKm"), ("AC", "AvgBelow")):
            ref = REF["upp_dist"][col].get(str(i + 6))
            if ref is not None:
                assert row[k] == pytest.approx(ref, rel=1e-12, abs=1e-12)


@pytest.mark.parametrize("perfil", ["NBR_16567", "WLTC_EU"])
def test_outros_perfis_dao_uf_entre_0_e_1(ctx, perfil):
    curvas = uf.load_curves(ctx["conn"])
    s = uf.summary(curvas[perfil], 100, uf.annual_km(ctx["p"]), 0.15)
    assert 0 < s["UF"] < s["UFFullCharge"] < 1


def _m3(ctx, pt):
    col = COL[pt]
    road = sz.Road(mass_factor=REF3[col]["147"], rolling=REF3[col]["148"],
                   drag=REF3[col]["149"], area_m2=REF3[col]["150"])
    return sz.energy_for_vehicle(pt, ctx["rules"][pt], ctx["p"], road, m4(col, 79), m4(col, 64),
                                 cycles=ctx["cycles"], norms=ctx["norms"])


@pytest.mark.parametrize("pt", sz.ORDER)
def test_energia_sem_dimensionar_reproduz_as_linhas_83_e_84(ctx, pt):
    m3 = _m3(ctx, pt)
    col = COL[pt]
    for row, k in ((83, "EnergyTankMJkm"), (84, "EnergyPlugMJkm")):
        if m4(col, row) is not None:
            assert m3[k] == pytest.approx(m4(col, row), rel=1e-12)


@pytest.mark.parametrize("pt", sz.ORDER)
def test_uso_por_combustivel_reproduz_o_m4(ctx, pt):
    """E100, gasolina C, gasolina A e gás: iguais à planilha. Diesel: eficiência do diesel
    (I75, B4-DIV). Autonomia dos cenários que não são o E100: a planilha usa o tanque da
    coluna P, vazio (B4-DIV)."""
    p, col = ctx["p"], COL[pt]
    m3 = _m3(ctx, pt)
    tank = p(ctx["rules"][pt]["TankVolumeIDCP"]) if ctx["rules"][pt]["TankVolumeIDCP"] else 0
    for s, r0 in SCEN.items():
        u = up.case_scenario(pt, ctx["rules"][pt], p, m3, ctx["props"][s], ctx["props"]["ELEC"],
                             uf=p("X30"), annual_km=uf.annual_km(p), tank_units=tank,
                             target_km=p("X23"))
        campos = [("KmPerUnit", 0), ("TankForTargetL", 2), ("FuelUnitsYear", 3),
                  ("FuelKgYear", 4), ("FuelGkm", 5), ("UseKgYear", 6), ("UseGkm", 7)]
        if s == "E100":
            campos.append(("FuelAutonomyKm", 1))
        for k, d in campos:
            ref = m4(col, r0 + d)
            if ref is None or isinstance(ref, str):
                continue
            if s == "DSLB" and ctx["rules"][pt]["EngineEffRule"]:
                continue
            assert u[k] == pytest.approx(ref, rel=1e-9, abs=1e-9), (s, k)


def test_berco_ao_tumulo_reproduz_a_tabela_11(ctx):
    p = ctx["p"]
    ad, anos = uf.annual_km(p), p("F91")
    for pt, col in COL.items():
        uso = m4(col, 101)
        lc = up.cradle_to_grave(m4(col, 80), 0.0, 0.0, uso, annual_km=ad, years=anos)
        assert lc["VehicleGkm"] == pytest.approx(m4(col, 82), rel=1e-12)
        assert lc["TotalGkm"] == pytest.approx(m4(col, 104), rel=1e-12)
        assert lc["TotalGkm"] == pytest.approx(REF["cp_lc"][{"ICEV": "BP", "HEV": "BQ",
                                                              "SHEV": "BR", "PHEV": "BS",
                                                              "SPHEV": "BT", "BEV": "BU"}[pt]]
                                               ["35"], rel=1e-12)


def test_lps_reproduz_as_eficiencias_gravadas(ctx):
    p = sz.Params(dict(ctx["p"].values))
    assert sz.engine_efficiency("HEV", 1.0, p) == pytest.approx(0.276, rel=1e-12)
    assert sz.engine_efficiency("PHEV", 1.0, p) == pytest.approx(0.2898, rel=1e-12)
    assert sz.engine_efficiency("PHEV", 1.0, p, "Diesel") == pytest.approx(0.33495, rel=1e-12)


def test_lps_acompanha_o_icev(ctx):
    """I77: sem LPS_METHOD (retirado em 07/12/2026), HEV e PHEV seguem o ICEV; o valor
    gravado em X37/X39 não é lido, e os valores efetivos o recalculam."""
    p = sz.Params(dict(ctx["p"].values, X35=0.25, X37=0.5, X39=0.5))
    assert sz.engine_efficiency("HEV", 1.0, p) == pytest.approx(0.2875, rel=1e-12)
    assert sz.engine_efficiency("PHEV", 1.0, p) == pytest.approx(0.301875, rel=1e-12)
    ef = {k: cp.Effective(k, v, None, "Default", False) for k, v in p.values.items()
          if isinstance(v, float)}
    ef["LPS_METHOD"] = cp.Effective("LPS_METHOD", None, "Separate", "User", False)
    d = cp.derive(ef)
    assert d["X37"].value == pytest.approx(0.2875) and d["X39"].value == pytest.approx(0.301875)
    assert "LPS_METHOD" not in d


def test_rotulo_do_cenario_acompanha_o_teor(ctx):
    regras = ctx["frules"]
    p = sz.Params(dict(ctx["p"].values, X20=0.27, X21=0.2, X22=0.4))
    rot = fuels.labels(regras, p)
    assert (rot["GASC"], rot["DSLB"], rot["VMB"], rot["E100"]) == \
        ("Gasoline E27", "Diesel B20", "Gas VMB B40", "Ethanol E100")
    assert fuels.scenario_of(regras, "Gasoline E30") == "GASC"
    assert fuels.scenario_of(regras, "Diesel B15") == "DSLB"


def test_curva_acumulada_fecha_no_total():
    lc = up.cradle_to_grave(4000.0, 300.0, 200.0, 500.0, annual_km=10000.0, years=14)
    curva = up.cumulative(4000.0, [(40000.0, 100.0), (80000.0, 100.0), (120000.0, 100.0)],
                          200.0, 500.0, annual_km=10000.0, years=14)
    assert [r["Year"] for r in curva] == list(range(15))
    assert curva[-1]["CumulativeKg"] == pytest.approx(lc["TotalKg"])
    x = up.crossings({"A": curva, "B": [dict(r, CumulativeKg=6000 + 100 * r["Year"])
                                        for r in curva]})
    assert len(x) == 1 and x[0]["LowerAfter"] == "B"


@pytest.fixture(scope="module")
def rodada(tmp_path_factory):
    from core import analysis
    path = str(tmp_path_factory.mktemp("b4") / "p.sqlite")
    shutil.copyfile(os.path.join(REPO, "data", "base_referencia.sqlite"), path)
    conn = sqlite3.connect(path)
    project.create(conn, "B4")
    apv = conn.execute("SELECT IDAPV FROM P23_AssemblyParamVersion ORDER BY IDAPV LIMIT 1"
                       ).fetchone()[0]
    cfg = dict(fuel="E27", norm="NBR", curve="Default", idefv="BR23", idmpv=1, idapv=apv)
    ida = analysis.create_ec(conn, "S1", "A0", cfg)
    rid = run.freeze(conn, ida, calculator_version="t", reference_workbook="x")
    run.execute(conn, path, rid)
    yield conn, rid
    conn.close()


def test_rodada_grava_c23_a_c27(rodada):
    conn, rid = rodada
    uf_ = conn.execute("SELECT Method, UF FROM C23_UtilityFactor WHERE RunID = ?",
                       (rid,)).fetchone()
    assert uf_[0] == "Calculated" and uf_[1] == pytest.approx(REF["cp"]["P"]["31"], rel=1e-14)
    assert conn.execute("SELECT COUNT(*) FROM C26_CradleToGrave WHERE RunID = ?",
                        (rid,)).fetchone()[0] == 30          # 6 casos x 5 cenários
    assert conn.execute("SELECT COUNT(DISTINCT IDCase) FROM C24_UsePhaseEnergy WHERE RunID = ? "
                        "AND IsAnalysisFuel = 1 AND IDVF = 'E100'", (rid,)).fetchone()[0] == 6
    # o veiculo do berço ao túmulo é a vida do veículo do B1 (I76)
    for idcase, veic in conn.execute("SELECT IDCase, VehicleKg FROM C26_CradleToGrave "
                                     "WHERE RunID = ? AND IDVF = 'E100'", (rid,)):
        c35 = conn.execute("SELECT SUM(GHGkg) FROM C35_VehicleLifeStage WHERE RunID = ? AND "
                           "IDCase = ?", (rid, idcase)).fetchone()[0]
        assert veic == pytest.approx(c35, rel=1e-12)
    ultimo = conn.execute("SELECT c.CumulativeKg, t.TotalKg FROM C27_CumulativeGHG c JOIN "
                          "C26_CradleToGrave t USING (RunID, IDCase, IDVF) WHERE c.RunID = ? "
                          "AND c.Year = 14 AND IDVF = 'E100' AND IDCase = 1", (rid,)).fetchone()
    assert ultimo[0] == pytest.approx(ultimo[1], rel=1e-12)
