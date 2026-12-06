"""Projeto, analise, rodada e regras I16 a I23 (Fase A, passo 4)."""

from __future__ import annotations

import os
import shutil
import sqlite3

import pytest

from core import analysis, project, run, validate

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(REPO, "data", "base_referencia.sqlite")
CFG = dict(fuel="BR23", norm="NBR", curve="Default", idefv="BR23", idmpv=1, idapv="A-EF")


@pytest.fixture
def proj(tmp_path):
    path = str(tmp_path / "p.sqlite")
    shutil.copy(DB, path)
    conn = sqlite3.connect(path)
    project.create(conn, "Teste")
    yield conn, path
    conn.close()


def _cfg(conn):
    row = conn.execute("SELECT IDEFV FROM P10_EFVersion ORDER BY IDEFV LIMIT 1").fetchone()
    apv = conn.execute("SELECT IDAPV FROM P23_AssemblyParamVersion LIMIT 1").fetchone()[0]
    cfg = dict(CFG, idefv=row[0], idapv=apv)
    cfg["fuel"], cfg["norm"], cfg["curve"] = _defaults(conn)
    return cfg


def _defaults(conn):
    cols = {r[1]: r for r in conn.execute("PRAGMA table_info(D06_Analysis)")}
    return ("E27", "NBR", "Default") if cols else (None, None, None)


def test_identity_and_modes(proj):
    conn, path = proj
    assert project.mode(conn) == project.EDIT
    assert project.mode(conn, selected_count=2) == project.READ
    conn.execute("UPDATE M03_Project SET IsExample = 1")
    assert project.mode(conn) == project.READ
    assert project.read_only_reason(conn)


def test_save_as_makes_new_identity(proj, tmp_path):
    conn, _ = proj
    old = project.identity(conn)["ProjectID"]
    conn.commit()
    new = project.save_as(conn, str(tmp_path / "c.sqlite"), "Copia")
    c2 = sqlite3.connect(str(tmp_path / "c.sqlite"))
    ident = project.identity(c2)
    assert ident["ProjectID"] == new != old
    assert ident["CopiedFromProjectID"] == old and not ident["IsExample"]


def test_recipes_follow_powertrain(proj):
    conn, _ = proj
    hev = analysis.recipes_for(conn, "HEV")
    assert hev and analysis.recipes_for(conn, "SHEV") == hev


def test_ec_has_six_cases_and_passes_rules(proj):
    conn, _ = proj
    ida = analysis.create_ec(conn, "EC", "A0", _cfg(conn))
    assert validate.check_analysis(conn, ida) == []
    rows = conn.execute("SELECT CaseRole, SizingOrigin FROM D07_AnalysisVehicle "
                        "WHERE IDA = ? ORDER BY IDCase", (ida,)).fetchall()
    assert [r[0] for r in rows] == ["REF"] + ["EQ"] * 5
    # 0.13 (B3, decisao 2): o padrao e o dimensionamento calculado pelo M3
    assert [r[1] for r in rows] == ["ExcelReference"] + ["Calculated"] * 5
    ida2 = analysis.create_ec(conn, "EC-x", "A0", dict(_cfg(conn), sizing="ExcelReference"))
    assert {r[0] for r in conn.execute("SELECT SizingOrigin FROM D07_AnalysisVehicle "
                                       "WHERE IDA = ?", (ida2,))} == {"ExcelReference"}


def test_ec_with_other_reference_leaves_pending(proj):
    conn, _ = proj
    sel = conn.execute("SELECT IDMVSelecao FROM P29_VehicleCategory WHERE IDVC='A0'").fetchone()[0]
    other = conn.execute("SELECT IDMV FROM P26_MarketVehicle WHERE IDVPT='ICEV' AND IDMV<>? "
                         "AND MarketGroup = (SELECT MarketGroup FROM P29_VehicleCategory "
                         "WHERE IDVC='A0') LIMIT 1", (sel,)).fetchone()[0]
    ida = analysis.create_ec(conn, "EC2", "A0", dict(_cfg(conn), sizing="ExcelReference"),
                             idmv_ref=other)
    origins = [r[0] for r in conn.execute("SELECT SizingOrigin FROM D07_AnalysisVehicle "
                                          "WHERE IDA = ? ORDER BY IDCase", (ida,))]
    assert origins[0] == "Manufacturer" and set(origins[1:]) == {"Pending"}
    assert validate.check_analysis(conn, ida) == []


def test_ec_com_outro_icev_e_calculada_pelo_m3(proj):
    """B3: com qualquer ICEV de referencia, as cinco motorizacoes sao calculadas."""
    conn, path = proj
    sel = conn.execute("SELECT IDMVSelecao FROM P29_VehicleCategory WHERE IDVC='A0'").fetchone()[0]
    other = conn.execute("SELECT IDMV FROM P26_MarketVehicle WHERE IDVPT='ICEV' AND IDMV<>? "
                         "AND MarketGroup = (SELECT MarketGroup FROM P29_VehicleCategory "
                         "WHERE IDVC='A0') LIMIT 1", (sel,)).fetchone()[0]
    ida = analysis.create_ec(conn, "EC3", "A0", _cfg(conn), idmv_ref=other)
    origins = [r[0] for r in conn.execute("SELECT SizingOrigin FROM D07_AnalysisVehicle "
                                          "WHERE IDA = ? ORDER BY IDCase", (ida,))]
    assert origins == ["Manufacturer"] + ["Calculated"] * 5
    assert validate.check_analysis(conn, ida) == []
    rid = run.freeze(conn, ida, calculator_version="t", reference_workbook="x")
    res = run.execute(conn, path, rid)
    assert len(res) == 6
    assert conn.execute("SELECT COUNT(DISTINCT IDCase) FROM C22_EqualizationLog WHERE RunID = ? "
                        "AND Status = 'Converged'", (rid,)).fetchone()[0] == 6
    k = {r[0] for r in conn.execute("SELECT ReferenceMarginFactor FROM C20_PowerSizing "
                                    "WHERE RunID = ? AND ReferenceMarginFactor IS NOT NULL",
                                    (rid,))}
    assert len(k) == 1          # uma folga so, a do ICEV de referencia (I66)


def test_fc_limits(proj):
    conn, _ = proj
    mv = conn.execute("SELECT IDMV FROM P26_MarketVehicle WHERE IDVPT='ICEV' LIMIT 1").fetchone()[0]
    with pytest.raises(ValueError):
        analysis.create_fc(conn, "FC", _cfg(conn), [], max_cases=3)
    with pytest.raises(ValueError):
        analysis.create_fc(conn, "FC", _cfg(conn), [{"idmv": mv}] * 4, max_cases=3)
    ida = analysis.create_fc(conn, "FC", _cfg(conn), [{"idmv": mv}], max_cases=3)
    assert validate.check_analysis(conn, ida) == []


def test_rules_catch_violations(proj):
    conn, _ = proj
    ida = analysis.create_ec(conn, "EC", "A0", _cfg(conn))
    conn.execute("UPDATE D02_EvaluationAlternative SET Boundary = 'MAT' WHERE IDV = "
                 "(SELECT IDV FROM D07_AnalysisVehicle WHERE IDA = ? AND IDCase = 2)", (ida,))
    conn.execute("INSERT INTO D12_CombinedPowerOverride (IDA, IDCase, FactorICE, FactorEE) "
                 "VALUES (?, 1, 1, 1)", (ida,))
    msgs = " ".join(validate.check_analysis(conn, ida))
    assert "I19" in msgs and "I22" in msgs


def test_freeze_execute_is_reproducible(proj):
    conn, path = proj
    ida = analysis.create_ec(conn, "EC", "A0", _cfg(conn))
    ids = []
    for _ in range(2):
        rid = run.freeze(conn, ida, calculator_version="test", reference_workbook="x")
        run.execute(conn, path, rid)
        ids.append(rid)
    a, b = ids
    h = [conn.execute("SELECT InputHash FROM D09_Run WHERE RunID=?", (r,)).fetchone()[0]
         for r in ids]
    assert h[0] == h[1]
    q = "SELECT CaseKey, IDInd, Value, ValueText, ValueOrigin FROM R45_PowertrainSummary " \
        "WHERE RunID = ? ORDER BY CaseKey, IDInd"
    ra, rb = conn.execute(q, (a,)).fetchall(), conn.execute(q, (b,)).fetchall()
    assert ra and ra == rb
    assert validate.check_run_origin(conn, a) == []
    assert {r[4] for r in ra} <= {"Calculated", "ExcelReference", "Preview"}


def test_rename_e_summary(proj):
    conn, _ = proj
    ident = project.identity(conn)
    assert project.summary(conn)["Mode"] is None
    project.rename(conn, "  Novo nome  ")
    after = project.identity(conn)
    assert after["ProjectName"] == "Novo nome" and after["ProjectID"] == ident["ProjectID"]
    with pytest.raises(ValueError):
        project.rename(conn, "   ")
    analysis.create_ec(conn, "EC", "A0", _cfg(conn))
    assert project.summary(conn)["Mode"] == "EC"


def test_i53_fator_alterado_depois_de_congelar_recusa_a_execucao(proj):
    from core import ef_edit
    conn, path = proj
    cfg = _cfg(conn)
    ida = analysis.create_ec(conn, "EC", "A0", cfg)
    # lista da base intacta: o instantaneo nao ganha chave nova (hash igual ao de antes)
    rid0 = run.freeze(conn, ida, calculator_version="test", reference_workbook="x")
    assert "emission_factors" not in conn.execute(
        "SELECT InputSnapshot FROM D09_Run WHERE RunID = ?", (rid0,)).fetchone()[0]
    ef_edit.set_factor(conn, cfg["idefv"], "1", 9.0, reason="correcao de digitacao")
    conn.commit()
    rid1 = run.freeze(conn, ida, calculator_version="test", reference_workbook="x")
    assert "emission_factors" in conn.execute(
        "SELECT InputSnapshot FROM D09_Run WHERE RunID = ?", (rid1,)).fetchone()[0]
    run.execute(conn, path, rid1)                                  # fatores iguais: executa
    ef_edit.set_factor(conn, cfg["idefv"], "1", 10.0, reason="outra correcao")
    conn.commit()
    with pytest.raises(ValueError, match="I53"):
        run.execute(conn, path, rid1)
    ef_edit.restore_factor(conn, cfg["idefv"], "1", reason="volta")
    conn.commit()
    rid2 = run.freeze(conn, ida, calculator_version="test", reference_workbook="x")
    run.execute(conn, path, rid2)                                  # congelar de novo resolve


def test_versoes_do_usuario_de_massa_e_montagem_entram_na_analise(proj):
    from core import user_assets, user_mass_params
    conn, path = proj
    cfg = _cfg(conn)
    # D02 e D06 nao tem mais chave para P05 e P23
    for tabela in ("D02_EvaluationAlternative", "D06_Analysis"):
        alvos = {r[2] for r in conn.execute(f"PRAGMA foreign_key_list({tabela})")}
        assert "P05_MassParamVersion" not in alvos and "P23_AssemblyParamVersion" not in alvos
    base_mpv = conn.execute("SELECT IDMPV FROM P05_MassParamVersion LIMIT 1").fetchone()[0]
    user_mass_params.copy_version(conn, "UM-1", base_mpv, "copia")
    user_assets.copy_assembly(conn, "UA-1", cfg["idapv"], "copia")
    conn.commit()
    ida = analysis.create_ec(conn, "EC", "A0", dict(cfg, idmpv="UM-1", idapv="UA-1"))
    assert validate.check_analysis(conn, ida) == []
    rid = run.freeze(conn, ida, calculator_version="test", reference_workbook="x")
    assert "user_versions" in conn.execute(
        "SELECT InputSnapshot FROM D09_Run WHERE RunID = ?", (rid,)).fetchone()[0]
    run.execute(conn, path, rid)                        # copias iguais as da base: executa
    # I53: alterar a copia depois de congelar recusa a execucao
    sg = conn.execute("SELECT IDSG, Beta, GCR, MR, fLM FROM D21_UserMassParam "
                      "WHERE IDMPVU = 'UM-1' AND MR > 0 LIMIT 1").fetchone()
    user_mass_params.set_param(conn, "UM-1", sg[0], beta=sg[1], gcr=sg[2], mr=sg[3] + 1,
                               flm=sg[4])
    conn.commit()
    with pytest.raises(ValueError, match="I53.*UM-1"):
        run.execute(conn, path, rid)
    # I60: versao que nao existe em lugar nenhum
    conn.execute("UPDATE D06_Analysis SET IDAPV = 'UA-99' WHERE IDA = ?", (ida,))
    assert any(p.startswith("I60") for p in validate.check_analysis(conn, ida))
