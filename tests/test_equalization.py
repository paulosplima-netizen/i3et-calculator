"""B3, passo 4: equalização (core.sizing.equalize, core.equalization) contra a planilha.

Comparação EC da categoria A0 com a regra de potência combinada de paridade com o Excel:
partindo de massas 15% abaixo, o laço converge para o mesmo ponto fixo que a planilha
gravou (M4 linhas 71 a 79), com a tolerância da decisão 3 (1e-6 relativa).
"""

from __future__ import annotations

import json
import os
import shutil
import sqlite3

import pytest

from core import analysis, equalization, project, run
from core import sizing as sz

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(REPO, "data", "base_referencia.sqlite")
REF = json.load(open(os.path.join(REPO, "tests", "fixtures", "b3_reference.json"),
                     encoding="utf-8"))
M4 = REF["m4"]
COL = dict(zip(sz.ORDER, "UVWXYZ"))
CFG = dict(fuel="E27", norm="NBR", curve="Default", idefv="BR23", idmpv=1, idapv="A-EF",
           power_rule="ExcelParity")


@pytest.fixture(scope="module")
def resultado(tmp_path_factory):
    path = str(tmp_path_factory.mktemp("eq") / "p.sqlite")
    shutil.copy(DB, path)
    conn = sqlite3.connect(path)
    project.create(conn, "Equalizacao")
    ida = analysis.create_ec(conn, "EC", "A0", CFG)
    rid = run.freeze(conn, ida, calculator_version="test", reference_workbook="x")
    snap = json.loads(conn.execute("SELECT InputSnapshot FROM D09_Run WHERE RunID = ?",
                                   (rid,)).fetchone()[0])
    base, ef, cpv, res = run._compute_cases(path, snap)
    casos = {c["vehicle"]["IDVPT"]: c for c, _ in res.values()}
    p = sz.params_from_base(conn)
    veh = sz.Vehicle(reference_power_kw=M4["U"]["70"], displacement_l=M4["U"]["64"],
                     road={pt: sz.Road(*(M4[COL[pt]][r] for r in ("147", "148", "149", "150")))
                           for pt in sz.ORDER})
    inicio = {pt: M4[COL[pt]]["79"] * 0.85 for pt in sz.ORDER}
    out = equalization.run(conn, base, ef, cpv, casos, p, veh, inicio)
    conn.close()
    return out


def test_converge(resultado):
    assert resultado["status"] == "Converged"
    assert 2 <= resultado["iterations"] <= 30
    ultimo = [r for r in resultado["log"] if r["Iteration"] == resultado["iterations"]]
    assert len(ultimo) == 6 and all(r["Status"] == "Converged" for r in ultimo)


@pytest.mark.parametrize("pt", sz.ORDER)
def test_ponto_fixo_igual_ao_da_planilha(resultado, pt):
    d, r = M4[COL[pt]], resultado["step"].results[pt]
    assert resultado["masses"][pt] == pytest.approx(d["79"], rel=1e-6)
    for row, k in (("71", "ICEPowerKW"), ("72", "EEPowerKW"), ("73", "Bat_BatteryKWh"),
                   ("74", "GeneratorKW")):
        if isinstance(d.get(row), (int, float)):
            assert (r[k] or 0.0) == pytest.approx(d[row], rel=1e-6, abs=1e-9), row


def test_massa_adicional_separada():
    p = sz.Params({"AM_METHOD": "Separate", "AM_DRIVER": 75.0, "AM_FUELFILL": 0.9,
                   "AM_DENS_E100": 0.809, "M4U75": 50.0, "X19": "Ethanol E100", "M4P78": 136.0})
    assert sz.additional_mass("ICEV", {"TankVolumeIDCP": "M4U75"}, p) == \
        pytest.approx(75 + 50 * 0.9 * 0.809)
    assert sz.additional_mass("BEV", {"TankVolumeIDCP": None}, p) == 75
    p.values["AM_METHOD"] = "Standard"
    assert sz.additional_mass("BEV", {"TankVolumeIDCP": None}, p) == 136
