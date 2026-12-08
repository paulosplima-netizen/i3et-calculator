"""E1 · sensibilidade (core/sensitivity.py, C36).

Cada ponto é uma rodada completa numa cópia do projeto. Paridade interna (docs/23, seção 7):
o ponto base reproduz a rodada base; um ponto é igual à rodada feita à mão com o mesmo
parâmetro na análise; propriedades de sinal e de quem é afetado.
"""

from __future__ import annotations

import json
import os
import shutil
import sqlite3

import pytest

from core import analysis, control_params, project, run
from core import sensitivity as se

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, "data", "base_referencia.sqlite")
PT = {1: "ICEV", 2: "HEV", 3: "SHEV", 4: "PHEV", 5: "SPHEV", 6: "BEV"}
CFG = dict(fuel="Ethanol E100", norm="NBR", curve="SAE_J2841_EPA_USA", idefv="BR23",
           idmpv=1, idapv="A-EF", power_rule="ExcelParity", lightweighting=0)


@pytest.fixture(scope="module")
def proj(tmp_path_factory):
    path = str(tmp_path_factory.mktemp("sens") / "p.sqlite")
    shutil.copy(DB, path)
    c = sqlite3.connect(path)
    project.create(c, "Sensibilidade")
    ida = analysis.create_ec(c, "EC sens", "A0", CFG)
    rid = run.freeze(c, ida, calculator_version="test", reference_workbook="x")
    c.commit()
    run.execute(c, path, rid)
    snap = json.loads(c.execute("SELECT InputSnapshot FROM D09_Run WHERE RunID = ?",
                                (rid,)).fetchone()[0])
    pts = [se.Point("Percent", "X79", "high", (("X79", se.base_value(snap, "X79") * 1.2),)),
           se.Point("Percent", "X80", "high", (("X80", se.base_value(snap, "X80") * 1.2),)),
           se.Point("Percent", "X121", "high", (("X121", 200.0),)),
           se.Point("Percent", "X120", "high", (("X120", 0.1),)),
           se.Point("Percent", "X75", "low", (("X75", 100.0),)),
           se.Point("Percent", se.MASS, "high", ((se.MASS, 1.1),)),
           se.Point("Percent", "X62", "high", (("X62", se.base_value(snap, "X62") * 1.1),))]
    out = se.compute(c, rid, pts)
    yield c, path, ida, rid, snap, out
    c.close()


def _by(out, label, idvf="E100"):
    return {x["IDCase"]: x for x in out if x["Label"] == label and x["IDVF"] == idvf}


def test_ponto_base_reproduz_a_rodada(proj):
    c, _p, _ida, rid, _s, out = proj
    base = _by(out, "Base")
    c26 = dict(c.execute("SELECT IDCase, TotalGkm FROM C26_CradleToGrave WHERE RunID = ? "
                         "AND IDVF = 'E100'", (rid,)))
    c31 = dict(c.execute("SELECT IDCase, LCCUSDkm FROM C31_LifeCycleCost WHERE RunID = ? "
                         "AND IDVF = 'E100'", (rid,)))
    assert set(base) == set(c26) == set(PT)
    for k in PT:
        assert base[k]["GHGgkm"] == c26[k]
        assert base[k]["LCCUSDkm"] == c31[k]


def test_rodadas_de_sensibilidade_nao_ficam_no_projeto(proj):
    c, _p, _ida, rid, _s, _out = proj
    assert c.execute("SELECT COUNT(*) FROM D09_Run").fetchone()[0] == 1
    assert c.execute("SELECT COUNT(DISTINCT PointHash) FROM C36_SensitivityPoint "
                     "WHERE BaseRunID = ?", (rid,)).fetchone()[0] == 8


def test_cache_nao_recalcula(proj, monkeypatch):
    c, _p, _ida, rid, snap, _out = proj
    monkeypatch.setattr(se, "run_point", lambda *a, **k: pytest.fail("recalculou"))
    out = se.compute(c, rid, [se.Point("Percent", "X121", "high", (("X121", 200.0),))])
    assert len(_by(out, "X121")) == 6


def test_fator_da_rede_so_nas_motorizacoes_com_recarga(proj):
    *_, out = proj
    b, x = _by(out, "Base"), _by(out, "X79")
    for k, pt in PT.items():
        d = x[k]["GHGgkm"] - b[k]["GHGgkm"]
        if pt in ("PHEV", "SPHEV", "BEV"):
            assert d > 0.1, pt
        else:
            assert d == pytest.approx(0.0, abs=1e-9), pt


def test_fator_do_etanol_aumenta_o_gee_dos_que_queimam(proj):
    *_, out = proj
    b, x = _by(out, "Base"), _by(out, "X80")
    for k, pt in PT.items():
        d = x[k]["GHGgkm"] - b[k]["GHGgkm"]
        assert (d > 0.1) if pt != "BEV" else d == pytest.approx(0.0, abs=1e-9), pt


@pytest.mark.parametrize("label", ["X121", "X120"])
def test_precos_nao_mudam_gee_nem_massa(proj, label):
    *_, out = proj
    b, x = _by(out, "Base"), _by(out, label)
    for k in PT:
        assert x[k]["GHGgkm"] == pytest.approx(b[k]["GHGgkm"], abs=1e-9)
        assert x[k]["MassKg"] == pytest.approx(b[k]["MassKg"], abs=1e-9)
    assert any(abs(x[k]["LCCUSDkm"] - b[k]["LCCUSDkm"]) > 1e-6 for k in PT)


def test_vida_da_bateria_so_no_custo_dos_plugins(proj):
    *_, out = proj
    b, x = _by(out, "Base"), _by(out, "X75")
    for k, pt in PT.items():
        assert x[k]["GHGgkm"] == pytest.approx(b[k]["GHGgkm"], abs=1e-9)
        d = x[k]["LCCUSDkm"] - b[k]["LCCUSDkm"]
        assert (d > 1e-6) if pt in ("PHEV", "SPHEV", "BEV") else d == pytest.approx(0, abs=1e-12)


def test_massa_mais_10_por_cento(proj):
    *_, out = proj
    b, x = _by(out, "Base"), _by(out, se.MASS)
    for k, pt in PT.items():
        assert x[k]["MassKg"] / b[k]["MassKg"] >= 1.1 - 1e-9, pt
        assert x[k]["GHGgkm"] > b[k]["GHGgkm"], pt


def test_dominio_corta_eficiencia_em_1(proj):
    c, *_ = proj
    p = se.clip_points(c, [se.Point("Percent", "X62", "high", (("X62", 1.067),))])[0]
    assert p.changes == (("X62", 1.0),)
    assert se.domain(c, "X121") == (0.0, float("inf"))
    q = se.clip_points(c, [se.Point("Percent", se.MASS, "low", ((se.MASS, -0.5),))])[0]
    assert q.changes == ((se.MASS, 0.0),)


def test_ponto_igual_a_rodada_feita_a_mao(proj, tmp_path):
    _c, path, _ida, _rid, snap, out = proj
    p2 = str(tmp_path / "m.sqlite")
    shutil.copy(DB, p2)
    c = sqlite3.connect(p2)
    project.create(c, "Mao")
    ida = analysis.create_ec(c, "EC mao", "A0", CFG)
    control_params.set_value(c, ida, "X79", "Expert", value=se.base_value(snap, "X79") * 1.2,
                             source="teste")
    rid = run.freeze(c, ida, calculator_version="test", reference_workbook="x")
    c.commit()
    run.execute(c, p2, rid)
    c26 = dict(c.execute("SELECT IDCase, TotalGkm FROM C26_CradleToGrave WHERE RunID = ? "
                         "AND IDVF = 'E100'", (rid,)))
    x = _by(out, "X79")
    for k in PT:
        assert x[k]["GHGgkm"] == pytest.approx(c26[k], abs=1e-9)
    c.close()


def test_cenarios_da_r12_carregados(proj):
    c, *_ = proj
    assert c.execute("SELECT COUNT(*) FROM P77_SensitivityScenario").fetchone()[0] == 10
    modos = dict(c.execute("SELECT Mode, COUNT(*) FROM P78_SensitivityScenarioValue "
                           "GROUP BY Mode"))
    assert modos == {"Absolute": 3, "Ratio": 28}
    nl = c.execute("SELECT MIN(Value), MAX(Value) FROM P78_SensitivityScenarioValue "
                   "WHERE IDSS = 'NL' AND Mode = 'Ratio'").fetchone()
    assert nl == (1.0, 1.0) or nl == (None, None)
    assert c.execute("SELECT COUNT(*) FROM P79_SensitivityDefault").fetchone()[0] == 12


def test_hash_do_ponto_independe_da_ordem():
    a = se.point_hash("R1", {"X79": 1.0, "X80": 2.0})
    b = se.point_hash("R1", {"X80": 2.0, "X79": 1.0})
    assert a == b != se.point_hash("R2", {"X79": 1.0, "X80": 2.0})
