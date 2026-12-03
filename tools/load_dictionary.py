"""Regrava P01_DataDictionary, o dicionário de dados dentro da base, para todas as tabelas.

Até a 0.11 a P01 descrevia só as tabelas da 0.9 e da Fase A (54 de 104). A partir da
0.12 ela é gerada da mesma fonte que o inventário de tabelas (docs/13,
tools/doc_inventory.py): o esquema que o programa cria e as descrições dos
dicionários por fase. Assim o dicionário que viaja dentro da base e na exportação
(R44) e o documento nunca divergem.

A P01 é tabela editorial (core/schema.py, EDITORIAL_TABLES): fica fora do
ParamBaseHash. Regravá-la não muda a identidade da base nem invalida rodadas.

Uso:
    python tools/load_dictionary.py [caminho/para/base.sqlite]

Blocos: DD1 linhas do dicionário · DD2 gravação e impressão digital.
"""

from __future__ import annotations

import os
import re
import sqlite3
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import doc_inventory as inv  # noqa: E402
from core import schema  # noqa: E402

DB = os.path.join(ROOT, "data", "base_referencia.sqlite")

#: Tabelas que não ficam na base de referência (Account mora em local_accounts.sqlite).
FORA = {"Account"}


def id_table(tabela: str, todas: list[str]) -> str:
    """O código curto (P06, D10, C34); o nome inteiro quando o código se repete
    (D10_Item, ao lado de D10_MaintenanceScenario, que fica com D10)."""
    curto = tabela.split("_")[0]
    irmas = sorted(t for t in todas if t.split("_")[0] == curto)
    return curto if len(irmas) == 1 or tabela == irmas[-1] else tabela


def nome_legivel(tabela: str) -> str:
    """MaintenanceItem -> Maintenance Item (para tabelas sem nome no dicionário antigo)."""
    sufixo = tabela.split("_", 1)[1] if "_" in tabela else tabela
    return re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", sufixo)


def classe(tabela: str, col: dict, fk: bool) -> str:
    if col["pk"] or fk:
        return "Idx"
    if tabela[0] in "CR":
        return "Res"
    return "Exo" if col["type"] in ("REAL", "INTEGER") else "Dsc"


# --------------------------------------------------------------------------
# BLOCO DD1 -- linhas do dicionário
#   Le      : o esquema (doc_inventory.build_schema), as descrições
#             (doc_inventory.descriptions) e a P01 atual, cujas colunas curadas
#             (ParamClass, Unit, Domain, fórmula, nome da tabela) são preservadas.
#   Devolve : lista de tuplas na ordem das colunas de P01.
# --------------------------------------------------------------------------
def linhas(conn: sqlite3.Connection) -> list[tuple]:
    info, _views, _colver = inv.build_schema()
    desc = inv.descriptions(info)
    antigas = {(r[0], r[1]): r for r in conn.execute(
        "SELECT IDTable, ColumnName, Unit, ParamClass, Domain, ColumnCalculationFormula, "
        "TableName FROM P01_DataDictionary")}
    nomes_antigos = {r[0]: r[6] for r in antigas.values()}
    todas = [t for t in info if t not in FORA]
    out = []
    for tabela in sorted(todas, key=inv.sortkey):
        idt = id_table(tabela, todas)
        nome_tab = nomes_antigos.get(idt) or nome_legivel(tabela)
        fks = info[tabela]["fks"]
        alvos = {r[3]: f"{r[2].split('_')[0]}.{r[4] or r[3]}"
                 for r in conn.execute(f"PRAGMA foreign_key_list({tabela})")}
        for ordem, col in enumerate(info[tabela]["cols"], start=1):
            nome = col["name"]
            velho = antigas.get((idt, nome))
            d = desc.get((tabela, nome), {})
            tipo = col["type"] if col["type"] in ("INTEGER", "REAL", "TEXT", "DATE") else "TEXT"
            fk = nome in fks
            out.append((
                idt, nome, ordem, tipo,
                "PK" if col["pk"] else ("FK" if fk else "-"),
                alvos.get(nome),
                (velho[2] if velho and velho[2] else (d.get("unit") or None)),
                (velho[3] if velho else classe(tabela, col, fk)),
                int(bool(col["notnull"] or col["pk"])),
                (velho[4] if velho and velho[4] else inv.domain(info[tabela]["sql"], nome) or None),
                d.get("desc"),
                velho[5] if velho else None,
                nome_tab,
            ))
    return out


# --------------------------------------------------------------------------
# BLOCO DD2 -- gravação e impressão digital
# --------------------------------------------------------------------------
def rebuild(conn: sqlite3.Connection) -> int:
    novas = linhas(conn)
    conn.execute("DELETE FROM P01_DataDictionary")
    conn.executemany(
        "INSERT INTO P01_DataDictionary (IDTable, ColumnName, ColumnOrder, SQLType, KeyRole, "
        "FKTarget, Unit, ParamClass, Required, Domain, DsColumnName, ColumnCalculationFormula, "
        "TableName) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)", novas)
    return len(novas)


def main(argv) -> int:
    caminho = argv[1] if len(argv) > 1 else DB
    conn = sqlite3.connect(caminho)
    antes = conn.execute("SELECT Value FROM M00_BaseInfo WHERE Key = 'ParamBaseHash'"
                         ).fetchone()[0]
    conn.execute("BEGIN")
    n = rebuild(conn)
    depois = schema.param_base_hash(conn)
    conn.execute("INSERT OR REPLACE INTO M00_BaseInfo VALUES ('ParamBaseHash', ?)", (depois,))
    conn.commit()
    tabelas = conn.execute("SELECT COUNT(DISTINCT IDTable) FROM P01_DataDictionary").fetchone()[0]
    sem = conn.execute("SELECT COUNT(*) FROM P01_DataDictionary WHERE DsColumnName IS NULL"
                       ).fetchone()[0]
    conn.close()
    print(f"P01: {n} colunas de {tabelas} tabelas ({sem} sem descrição)")
    print(f"ParamBaseHash: {antes[:16]} -> {depois[:16]}"
          + ("" if antes != depois else " (inalterado)"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
