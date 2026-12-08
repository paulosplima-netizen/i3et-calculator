"""Nome da rodada (D09.RunName, 08/12/2026): rótulo livre, único na análise, fora do hash."""

from __future__ import annotations

import shutil
import sqlite3

import pytest

from core import analysis, project, run

DB = "data/base_referencia.sqlite"
CFG = dict(fuel="Ethanol E100", norm="NBR", curve="SAE_J2841_EPA_USA", idefv="BR23",
           idmpv=1, idapv="A-EF", power_rule="ExcelParity", lightweighting=0)


@pytest.fixture()
def duas(tmp_path):
    p = str(tmp_path / "p.sqlite")
    shutil.copy(DB, p)
    c = sqlite3.connect(p)
    project.create(c, "Nomes")
    ida = analysis.create_ec(c, "EC", "A0", CFG)
    r1 = run.freeze(c, ida, calculator_version="t", reference_workbook="x")
    r2 = run.freeze(c, ida, calculator_version="t", reference_workbook="x")
    yield c, ida, r1, r2
    c.close()


def test_nome_rotulo_e_hash(duas):
    c, ida, r1, r2 = duas
    h = c.execute("SELECT InputHash FROM D09_Run WHERE RunID = ?", (r1,)).fetchone()[0]
    run.set_name(c, r1, "  Caso base  ")
    assert run.labels(c, ida) == {r1: "S1 · Caso base", r2: f"S2 · {r2}"}
    assert c.execute("SELECT InputHash FROM D09_Run WHERE RunID = ?", (r1,)).fetchone()[0] == h
    run.set_name(c, r1, "")
    assert run.labels(c, ida)[r1] == f"S1 · {r1}"


def test_nome_unico_na_analise_e_tamanho(duas):
    c, _ida, r1, r2 = duas
    run.set_name(c, r1, "Rede 2030")
    with pytest.raises(ValueError):
        run.set_name(c, r2, "rede 2030")
    run.set_name(c, r1, "Rede 2030")              # o mesmo nome na mesma rodada
    with pytest.raises(ValueError):
        run.set_name(c, r2, "x" * (run.RUN_NAME_MAX + 1))
    with pytest.raises(KeyError):
        run.set_name(c, "RUN-nao-existe", "a")


def test_flow_runs_traz_o_nome(duas):
    pytest.importorskip("streamlit")
    from ui import flow
    c, ida, r1, _r2 = duas
    run.set_name(c, r1, "Bateria 300k")
    assert flow.runs(c, ida)[0]["RunName"] == "Bateria 300k"
    assert flow.run_format(c, ida)(r1) == "S1 · Bateria 300k"
