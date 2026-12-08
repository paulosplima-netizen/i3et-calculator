"""Carrega as tabelas da E1 (sensibilidade: P77, P78, P79) e os parâmetros da bateria ao longo
da vida (P30: BATT_METHOD, BATT_SECOND_LIFE) numa base já montada.

Mais leve que `load_fase_a.py`: não refaz as demais tabelas e não mexe no que o master
gravou (P69, P73, P74). As tabelas da E1 entram no ParamBaseHash, que é recalculado e
gravado em M00_BaseInfo.

Uso:
    python tools/load_e1.py [caminho/para/base.sqlite]

Blocos: LB1 esquema · LB2 parâmetros de P30 · LB3 P77, P78 e P79 · LB4 dicionário,
impressão digital e verificação.
"""

from __future__ import annotations

import os
import sqlite3
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core import schema  # noqa: E402
from load_fase_a import CSV_DIR, CSV_DIR_B, DB, _read  # noqa: E402

P30_FILE = "P30_ControlParam.bateria.csv"

def load(conn: sqlite3.Connection) -> dict[str, int]:
    feito = {}
    # LB1: as tabelas de parametros da E1 sao recriadas (recarregadas por inteiro abaixo),
    # para que uma mudanca de definicao ainda nao publicada chegue a base
    conn.execute("PRAGMA foreign_keys = OFF")
    for tabela in reversed(schema.PARAM_TABLES_017):
        conn.execute(f"DROP TABLE IF EXISTS {tabela}")
    conn.execute("PRAGMA foreign_keys = ON")
    for passo in schema.apply_017(conn):
        print("  ", passo)
    # LB2: linhas novas de P30 (insere ou atualiza; nenhuma outra linha muda)
    cab, linhas = _read(P30_FILE, CSV_DIR)
    conn.executemany(f"INSERT OR REPLACE INTO P30_ControlParam ({', '.join(cab)}) "
                     f"VALUES ({', '.join('?' * len(cab))})", linhas)
    feito["P30_ControlParam (bateria)"] = len(linhas)
    # LB3
    conn.execute("PRAGMA defer_foreign_keys = ON")
    for tabela in reversed(schema.PARAM_TABLES_017):
        conn.execute(f"DELETE FROM {tabela}")
    for tabela in schema.PARAM_TABLES_017:
        cab, linhas = _read(f"{tabela}.csv", CSV_DIR_B)
        conn.executemany(f"INSERT INTO {tabela} ({', '.join(cab)}) "
                         f"VALUES ({', '.join('?' * len(cab))})", linhas)
        feito[tabela] = len(linhas)
    return feito


def main(argv: list[str]) -> int:
    caminho = argv[1] if len(argv) > 1 else DB
    conn = sqlite3.connect(caminho)
    conn.execute("PRAGMA foreign_keys = ON")
    feito = load(conn)
    # LB4
    import load_dictionary as dicionario
    n_dic = dicionario.rebuild(conn)
    base_hash = schema.param_base_hash(conn)
    conn.executemany("INSERT OR REPLACE INTO M00_BaseInfo VALUES (?,?)", [
        ("ParamBaseHash", base_hash), ("SchemaVersion", schema.SCHEMA_VERSION),
        ("E1Workbook", "LCA_LV_i3ET_20261207.xlsx")])
    conn.commit()
    for t, n in feito.items():
        print(f"   {t:28s} {n:6d}")
    print(f"   P01_DataDictionary (colunas) {n_dic:6d}")
    fk = conn.execute("PRAGMA foreign_key_check").fetchall()
    print("foreign_key_check:", len(fk), "violacoes; integrity:",
          conn.execute("PRAGMA integrity_check").fetchone()[0])
    print("ParamBaseHash:", base_hash[:16])
    conn.close()
    return 1 if fk else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
