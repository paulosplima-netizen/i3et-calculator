"""B2 -- associacao veiculo de mercado x registro do PBEV (P73) e edicoes novas do PBEV.

Decisao de 03/12/2026: o PBEV nao entra na Lista de Veiculos de Mercado; cada veiculo fica
associado a um registro de cada edicao. A importacao sugere, so entre registros de propulsao
compativel, e o master confirma ou troca. Todos os registros da edicao sao gravados.
"""

from __future__ import annotations

import os
import shutil
import sqlite3

import pytest

from core import market_data as md
from core import schema

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(REPO, "data", "base_referencia.sqlite")


@pytest.fixture()
def copia(tmp_path):
    caminho = str(tmp_path / "base.sqlite")
    shutil.copy(DB, caminho)
    c = sqlite3.connect(caminho)
    c.execute("PRAGMA foreign_keys = ON")
    yield c
    c.close()


@pytest.fixture(scope="module")
def conn():
    c = sqlite3.connect(DB)
    yield c
    c.close()


def test_propulsao_compativel_com_a_motorizacao():
    assert md.propulsion_compatible("Combustão", "ICEV")
    assert md.propulsion_compatible("Híbrido", "HEV")
    assert md.propulsion_compatible("Hibrido", "SHEV")
    assert md.propulsion_compatible("Plug-in", "PHEV")
    assert md.propulsion_compatible("Plug-In", "SPHEV")
    assert md.propulsion_compatible("Elétrico", "BEV")
    assert not md.propulsion_compatible("Elétrico", "ICEV")
    assert not md.propulsion_compatible("Combustão", "BEV")
    assert not md.propulsion_compatible(None, "ICEV")


def test_semelhanca_de_nomes():
    assert md.similarity("FIAT", "ARGO", "FIAT", "ARGO") == 1.0
    assert md.similarity("CHEVROLET", "ONIX", "GM", "ONIX") == 1.0          # apelido de marca
    assert md.similarity("HONDA", "HR-V HEV", "HONDA", "HR-V") == 1.0       # sufixo sai
    assert md.similarity("BYD", "SONG PRO GL", "BYD", "SONG PRO GL") == 1.0  # GL fica
    assert md.similarity("HYUNDAI", "IONIQ", "HYUNDAI", "IONIQ 5") == 0.9
    assert md.similarity("GWM", "HAVAL H6", "GWM", "HAVAL H9") <= 0.5       # numeros diferentes
    assert md.similarity("FIAT", "ARGO", "VW", "ARGO") == 0.0               # outra marca


def test_p73_e_editorial_e_tabelas_do_pbev_fora_do_hash():
    for t in ("P73_PBEVAssociation", "P36_PBEVEdition", "P28_PBEVRecord",
              "P55_PBEVRecordValue", "P50_MarketVehiclePBEV"):
        assert t in schema.EDITORIAL_TABLES


def test_associacao_da_planilha_na_base(conn):
    """As 92 associacoes da planilha (o primeiro registro que a busca devolve) viram 'Workbook'."""
    p73 = conn.execute("SELECT COUNT(*) FROM P73_PBEVAssociation WHERE IDPBE = 'PBEV2026' "
                       "AND LinkOrigin = 'Workbook'").fetchone()[0]
    p50 = conn.execute("SELECT COUNT(*) FROM P50_MarketVehiclePBEV WHERE IDPBE = 'PBEV2026' "
                       "AND IsFirstMatch = 1").fetchone()[0]
    assert p73 == p50 == 92
    assert conn.execute(
        "SELECT COUNT(*) FROM P73_PBEVAssociation a JOIN P50_MarketVehiclePBEV b ON "
        "a.IDMV = b.IDMV AND a.IDPBR = b.IDPBR AND b.IsFirstMatch = 1").fetchone()[0] == 92


def test_sugestao_reproduz_a_planilha_onde_a_propulsao_confere(conn):
    """Das 92 associacoes da planilha, a sugestao acerta o mesmo registro em 87. As outras 5:
    3 em que a planilha liga o veiculo a um registro de outra propulsao (City HEV, Haval H6 e
    RAV4 PHEV) e 2 versoes diferentes do mesmo modelo (Haval H6 HEV e PHEV)."""
    sug = {s["IDMV"]: s["IDPBR"] for s in md.suggest_associations(conn, "PBEV2026")}
    wb = dict(conn.execute("SELECT IDMV, IDPBR FROM P73_PBEVAssociation WHERE "
                           "LinkOrigin = 'Workbook'"))
    assert sum(1 for m, r in wb.items() if sug.get(m) == r) >= 87


def test_sugestao_nunca_cruza_propulsao(conn):
    regs = {r["IDPBR"]: r for r in md.pbev_records(conn, "PBEV2026")}
    mvs = {m["IDMV"]: m for m in md.market_vehicles_for_link(conn)}
    sug = md.suggest_associations(conn, "PBEV2026")
    assert sug
    for s in sug:
        assert md.propulsion_compatible(regs[s["IDPBR"]].get("TipoPropulsao"),
                                        mvs[s["IDMV"]]["IDVPT"])
        assert s["Similarity"] >= md.SUGGEST_MIN


def test_sugerir_so_preenche_quem_nao_tem_associacao(copia):
    antes = dict(copia.execute("SELECT IDMV, IDPBR FROM P73_PBEVAssociation"))
    n = md.write_suggestions(copia, "PBEV2026")
    assert n > 0
    depois = dict(copia.execute("SELECT IDMV, IDPBR FROM P73_PBEVAssociation"))
    assert all(depois[m] == r for m, r in antes.items())                  # nada trocado
    assert len(depois) == len(antes) + n
    assert md.write_suggestions(copia, "PBEV2026") == 0                    # repetir nao muda


def test_master_troca_ou_deixa_sem_registro(copia):
    idmv, idpbr = copia.execute("SELECT IDMV, IDPBR FROM P73_PBEVAssociation LIMIT 1").fetchone()
    outro = copia.execute("SELECT IDPBR FROM P28_PBEVRecord WHERE IDPBE = 'PBEV2026' AND "
                          "IDPBR <> ? LIMIT 1", (idpbr,)).fetchone()[0]
    md.save_association(copia, idmv, "PBEV2026", outro, "Master", nota="versao certa")
    assert copia.execute("SELECT IDPBR, LinkOrigin, NotesLink FROM P73_PBEVAssociation WHERE "
                         "IDMV = ? AND IDPBE = 'PBEV2026'", (idmv,)).fetchone() == \
        (outro, "Master", "versao certa")
    md.save_association(copia, idmv, "PBEV2026", None, "Master")
    assert copia.execute("SELECT IDPBR FROM P73_PBEVAssociation WHERE IDMV = ?",
                         (idmv,)).fetchone()[0] is None
    with pytest.raises(ValueError):
        md.save_association(copia, idmv, "PBEV2026", 999999, "Master")    # registro inexistente


def _como_lidos(conn) -> list[md.PBEVRecord]:
    """Os registros da PBEV2026 no formato lido do PDF (para simular uma edicao nova)."""
    saida = []
    for r in md.pbev_records(conn, "PBEV2026"):
        campos = {k: v for k, v in r.items() if k in md.PBEV_FIELD_NAMES and v is not None}
        saida.append(md.PBEVRecord(r.get("Categoria") or "", r["Brand"], r["Model"],
                                   r["Version"] or "", campos))
    return saida


def test_gravar_edicao_nova_com_todos_os_registros_e_sugestoes(copia):
    lidos = _como_lidos(copia)
    hash_antes = schema.param_base_hash(copia)
    res = md.save_pbev_edition(copia, "PBEV2027", 2027, lidos, "v1")
    assert res["records"] == len(lidos) == 843
    assert copia.execute("SELECT RecordCount FROM P36_PBEVEdition WHERE IDPBE = 'PBEV2027'"
                         ).fetchone()[0] == 843
    novos = md.pbev_records(copia, "PBEV2027")
    assert len(novos) == 843 and novos[0]["Categoria"] == lidos[0].category
    assert res["suggested"] == copia.execute(
        "SELECT COUNT(*) FROM P73_PBEVAssociation WHERE IDPBE = 'PBEV2027' AND "
        "LinkOrigin = 'Suggested'").fetchone()[0] > 90
    # a edicao anterior e suas associacoes nao mudam; a identidade da base tambem nao
    assert copia.execute("SELECT COUNT(*) FROM P73_PBEVAssociation WHERE IDPBE = 'PBEV2026'"
                         ).fetchone()[0] == 92
    assert schema.param_base_hash(copia) == hash_antes
    assert not copia.execute("PRAGMA foreign_key_check").fetchall()
    with pytest.raises(ValueError, match="ja existe"):
        md.save_pbev_edition(copia, "PBEV2027", 2027, lidos)


def test_rotulo_e_chave_do_registro(conn):
    r = md.pbev_records(conn, "PBEV2026")[0]
    assert r["Brand"] in md.record_label(r) and f"#{r['IDPBR']}" in md.record_label(r)
    assert md.record_key(r)[0] == md.norm(r["Brand"])
