"""Gera docs/13-inventario-de-tabelas.md: todas as tabelas do aplicativo, com as colunas,
a chave primária destacada e, entre parênteses, a tabela de origem de cada chave.

Fonte de verdade: o esquema que o próprio programa cria (`core.schema.create_schema`),
mais `M00_BaseInfo` (criada por tools/make_db.py) e `Account` (core/accounts.py).
Descrições: dicionários por fase (docs/02, 07, 09, 11, 15), a P01 da base e
tools/doc_inventory_text.py para o que nenhum deles descreve.

Uso:
    python tools/doc_inventory.py            # escreve docs/13-inventario-de-tabelas.md
    python tools/doc_inventory.py --check    # só confere se o arquivo está atualizado

Blocos: IV1 esquema por versão · IV2 descrições · IV3 origem das chaves · IV4 Markdown.
"""

from __future__ import annotations

import collections
import datetime as dt
import os
import re
import sqlite3
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core import accounts, schema  # noqa: E402
from doc_inventory_text import DESC, GENERIC, SPEC  # noqa: E402

OUT = os.path.join(ROOT, "docs", "13-inventario-de-tabelas.md")
DOCS = ["02-dicionario-de-dados.md", "07-dicionario-de-dados-fase-a.md",
        "09-dicionario-de-dados-b1.md", "11-dicionario-de-dados-b2.md",
        "15-dicionario-de-dados-b3.md", "17-dicionario-de-dados-b4.md",
        "19-dicionario-de-dados-b5.md", "21-dicionario-de-dados-b6.md", "23-especificacao-sensibilidade.md"]


# ---------------------------------------------------------------- IV1 esquema por versão
def build_schema():
    c = sqlite3.connect(":memory:")
    c.executescript("PRAGMA foreign_keys=ON;")
    for ddl in (schema.DDL_PARAMS, schema.DDL_SCENARIO, schema.DDL_CALC, schema.DDL_VIEWS,
                schema.DDL_INDEXES):
        c.executescript(ddl)

    def tabs():
        return {r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table' "
                                        "AND name NOT LIKE 'sqlite_%'")}

    def cols(t):
        return [r[1] for r in c.execute(f"PRAGMA table_info({t})")]

    ver = {t: "0.9" for t in tabs()}
    colver = {}
    snap = {t: set(cols(t)) for t in tabs()}
    for v, f in (("0.10", schema.apply_010), ("0.11", schema.apply_011), ("0.12", schema.apply_012),
                 ("0.13", schema.apply_013), ("0.14", schema.apply_014),
                 ("0.15", schema.apply_015), ("0.16", schema.apply_016), ("0.17", schema.apply_017)):
        f(c)
        for t in tabs():
            if t not in ver:
                ver[t] = v
            elif t in snap:
                for col in set(cols(t)) - snap[t]:
                    colver[(t, col)] = v
        snap = {t: set(cols(t)) for t in tabs()}
    c.executescript(accounts.DDL)
    ver["Account"] = "0.12"
    c.executescript("CREATE TABLE M00_BaseInfo (Key TEXT PRIMARY KEY, Value TEXT)")
    ver["M00_BaseInfo"] = "0.9"
    views = [r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='view' ORDER BY name")]
    info = {}
    for t in sorted(tabs()):
        info[t] = dict(
            cols=[dict(name=r[1], type=r[2] or "", notnull=r[3], pk=r[5])
                  for r in c.execute(f"PRAGMA table_info({t})")],
            fks={r[3]: r[2] for r in c.execute(f"PRAGMA foreign_key_list({t})")},
            ver=ver[t],
            sql=c.execute("SELECT sql FROM sqlite_master WHERE name=?", (t,)).fetchone()[0])
    return info, views, colver


# ---------------------------------------------------------------- IV2 descrições
def descriptions(info):
    short = {t.split("_")[0]: t for t in info}
    desc = {}

    def put(t, c, d, u, src):
        if t in info and c in {x["name"] for x in info[t]["cols"]} and d and d.strip() not in ("—", "-"):
            desc.setdefault((t, c), dict(desc=d.strip(), unit=(u or "").strip(), src=src))

    for doc in DOCS:
        path = os.path.join(ROOT, "docs", doc)
        if not os.path.exists(path):
            continue
        now, header = [], None
        for line in open(path, encoding="utf-8"):
            if line.startswith("#"):
                full = [t for t in re.findall(r"`([PDCRM]\d\d[b]?_[A-Za-z]+)`", line) if t in info]
                now = full or [short[c] for c in re.findall(r"\b([PDCRM]\d\d[b]?)\b", line) if c in short]
                header = None
                continue
            if line.startswith("|"):
                cells = [x.strip() for x in line.strip().strip("|").split("|")]
                if "Coluna" in cells[0]:
                    header = cells
                elif header and not set(line) <= set("|-: \n"):
                    row = dict(zip(header, cells))
                    d = row.get("Descrição") or row.get("Descrição / regra") or ""
                    for t in now:
                        put(t, row.get("Coluna", "").strip("`* "), d, row.get("Un.", ""), doc[:2])
            elif now and "`" in line and doc[:2] in ("09", "11"):
                for m in re.finditer(r"`([A-Za-z][A-Za-z0-9]*)`\s*\(([^()]{3,160})\)", line):
                    put(now[0], m.group(1), m.group(2), "", doc[:2])
    base = os.path.join(ROOT, "data", "base_referencia.sqlite")
    if os.path.exists(base):
        con = sqlite3.connect(base)
        for idt, col, ds, unit in con.execute(
                "SELECT IDTable, ColumnName, DsColumnName, Unit FROM P01_DataDictionary"):
            if idt in short:
                put(short[idt], col, ds, unit, "P01")
    byname = {}
    for (t, col), v in sorted(desc.items(), key=lambda kv: (kv[1]["src"] == "P01", kv[0][0][0] in "CR")):
        byname.setdefault(col, (t, v))
    for t, v in info.items():
        for col in v["cols"]:
            n = col["name"]
            if (t, n) not in desc and n in byname:
                o, dv = byname[n]
                desc[(t, n)] = dict(desc=dv["desc"], unit=dv["unit"], src="=" + o.split("_")[0])
    for t, v in info.items():
        for col in v["cols"]:
            n = col["name"]
            if (t, n) in SPEC and ((t, n) not in desc or desc[(t, n)]["src"].startswith("=")):
                desc[(t, n)] = dict(desc=SPEC[(t, n)], unit="", src="código")
            elif (t, n) not in desc and n in GENERIC:
                desc[(t, n)] = dict(desc=GENERIC[n], unit="", src="código")
    return desc


def domain(sql, col):
    m = re.search(r"CHECK\s*\(\s*" + re.escape(col) + r"\s+IN\s*\(([^)]*)\)", sql)
    if m:
        return ", ".join(x.strip() for x in m.group(1).replace("\n", " ").split(","))
    m = re.search(r"CHECK\s*\(\s*" + re.escape(col) + r"\s+BETWEEN\s+(\S+)\s+AND\s+(\S+?)\)", sql)
    if m:
        return f"{m.group(1)} a {m.group(2)}"
    m = re.search(r"CHECK\s*\(\s*" + re.escape(col) + r"\s*(>=|>)\s*(\S+?)\)", sql)
    return f"{m.group(1)} {m.group(2)}" if m else ""


# ---------------------------------------------------------------- IV3 origem das chaves
GENERIC_NAMES = {"Route", "Seq", "ReviewDate", "CaseKey", "IDMS", "Key"}
TWO_ORIGINS = {"IDEFV": "P10_EFVersion ou D04_UserEFVersion",
               "IDBMd": "P19_BatteryModel ou P58_GenericBatteryModel"}


def sortkey(t):
    m = re.match(r"([A-Z])(\d+)(b?)", t)
    return (m.group(1), int(m.group(2)), m.group(3), t) if m else ("Z", 0, "", t)


def origins(info):
    pk = {t: [c["name"] for c in sorted(v["cols"], key=lambda c: c["pk"]) if c["pk"]] for t, v in info.items()}
    own = collections.defaultdict(list)
    for t, cols in pk.items():
        if t[0] in "CR":
            continue
        for col in cols:
            if col not in info[t]["fks"]:
                own[col].append((len(cols), t))

    def owner(col):
        if col in GENERIC_NAMES:
            return None
        if col in TWO_ORIGINS:
            return TWO_ORIGINS[col]
        return sorted(own[col])[0][1] if col in own else None
    return pk, owner


# ---------------------------------------------------------------- IV4 Markdown
def render(info, views, colver, desc):
    pk, owner = origins(info)
    refs = collections.defaultdict(set)
    rows = {}
    for t, v in info.items():
        lines = []
        for i, c in enumerate(v["cols"], 1):
            name, is_pk = c["name"], c["pk"] > 0
            origin, kind = None, None
            if name in v["fks"]:
                origin, kind = v["fks"][name], "FK"
            else:
                o = owner(name)
                if o and t not in o.split(" ou "):
                    origin, kind = o, "ref"
            role = (["PK"] if is_pk else []) + ([kind] if kind else [])
            if origin:
                for o in origin.split(" ou "):
                    if o != t:
                        refs[o].add(t)
            shown = (f"**{name}**" if is_pk else f"`{name}`") + (f" ({origin})" if origin else "")
            dd = desc.get((t, name), {})
            un = (dd.get("unit") or "").replace("|", "/")
            lines.append((i, shown, c["type"] or "—", " · ".join(role) or "—",
                          "S" if (c["notnull"] or is_pk) else "N",
                          (dd.get("desc") or "").replace("|", "/").replace("\n", " "),
                          "" if un in ("—", "-") else un, domain(v["sql"], name).replace("|", "/"),
                          f"+{colver[(t, name)]}" if (t, name) in colver else ""))
        rows[t] = lines
    go = "PDCRMA"
    order = sorted(info, key=lambda t: (go.index(t[0]) if t != "Account" else 9, sortkey(t)))
    try:
        commit = subprocess.run(["git", "-C", ROOT, "log", "-1", "--format=%h %cs", "--", "core/schema.py"],
                                capture_output=True, text=True).stdout.strip()
    except OSError:
        commit = ""
    total = sum(len(v["cols"]) for v in info.values())
    out = []
    a = out.append
    a("# Inventário de tabelas do aplicativo i3ET Calculator")
    a("")
    a(f"**Gerado por** `tools/doc_inventory.py` · **SCHEMA_VERSION no código** {schema.SCHEMA_VERSION} · "
      f"**código** {commit or '—'} · **data** {dt.date.today().isoformat()}")
    a("")
    a("Este documento unifica os dicionários de dados por fase (`docs/02`, `docs/07`, `docs/09`, `docs/11` e `docs/15`). "
      "Não é escrito à mão: é gerado do esquema que o próprio aplicativo cria, por isso mostra a composição atual "
      "de cada tabela, com as colunas acrescentadas nas versões 0.10, 0.11 e 0.12. As regras e equações detalhadas "
      "continuam nos dicionários por fase e na especificação funcional. Refazer a cada versão publicada (§8.1 de `docs/04`).")
    a("")
    a("## Como ler")
    a("")
    a("| Marca | Significado |")
    a("|---|---|")
    a("| **Nome em negrito** | Coluna da chave primária da tabela; em chave composta, todas as colunas da chave, na ordem |")
    a("| `Nome` (Tabela) | A coluna é a chave primária de outra tabela; entre parênteses, a tabela de origem |")
    a("| Chave `PK` | Integra a chave primária desta tabela |")
    a("| Chave `FK` | Chave estrangeira declarada no banco (o SQLite verifica) |")
    a("| Chave `ref` | Mesmo nome e mesmo significado da chave de origem, sem FK declarada (caso das tabelas C, recalculadas a cada rodada) |")
    a("| Obr. | `S` = obrigatória (NOT NULL ou parte da chave); `N` = opcional |")
    a("| Descrição, Un. | Dos dicionários por fase; quando a coluna repete a chave de outra tabela, a da origem; as demais, redigidas a partir do código |")
    a("| Domínio | Valores aceitos pelo banco (restrição CHECK), quando há |")
    a("| Desde | Versão do esquema em que a coluna entrou, quando foi depois da tabela |")
    a("")
    a("Prefixos: **P** parâmetros da base de referência (imutável) · **D** dados do usuário no arquivo de projeto · "
      "**C** cálculo, derivado · **R** resultado · **M** metadados. Versões do esquema: 0.9 (setembro), 0.10 (Fase A), "
      "0.11 (B1 e Painel de parâmetros), 0.12 (B2).")
    a("")
    a(f"## Índice — {len(info)} tabelas, {total} colunas")
    a("")
    a("| Tabela | Conteúdo | Desde | Colunas | Chave primária |")
    a("|---|---|---|---|---|")
    for t in order:
        a(f"| [{t}](#{t.lower()}) | {DESC.get(t, '')} | {info[t]['ver']} | {len(info[t]['cols'])} | "
          f"{' + '.join(pk[t]) or '—'} |")
    a("")
    a("Visões (montadas a partir das tabelas): " + ", ".join(f"`{v}`" for v in views) + ".")
    a("")
    groups = [("P", "Tabelas de parâmetros (P) — base de referência, somente leitura"),
              ("D", "Tabelas do usuário (D) — arquivo de projeto"),
              ("C", "Tabelas de cálculo (C) — derivadas, recalculáveis"),
              ("R", "Tabelas de resultado (R)"), ("M", "Tabelas de metadados (M)"),
              ("A", "Contas (arquivo separado, fora do Git)")]
    for g, title in groups:
        ts = [t for t in order if (t == "Account" if g == "A" else t[0] == g and t != "Account")]
        if not ts:
            continue
        a(f"## {title}")
        a("")
        for t in ts:
            a(f"### {t}")
            a("")
            a(f"{DESC.get(t, '')} · desde {info[t]['ver']} · chave primária: **{' + '.join(pk[t]) or '—'}**")
            used = sorted(refs.get(t, []), key=sortkey)
            if used:
                a("")
                a(f"Sua chave é usada em: {', '.join(used)}.")
            a("")
            a("| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |")
            a("|---|---|---|---|---|---|---|---|---|")
            for r in rows[t]:
                a("| " + " | ".join(str(x) for x in r) + " |")
            a("")
    a("## Observações")
    a("")
    a("- `IDEFV` vem de `P10_EFVersion` (listas da base) ou de `D04_UserEFVersion` (listas do usuário); "
      "`IDBMd`, de `P19_BatteryModel` ou de `P58_GenericBatteryModel`.")
    a("- `IDMS` tem dois sentidos sem ligação entre si: cenário de manutenção (`D10_MaintenanceScenario`) e "
      "linha de licenciamento (`P47_MarketSales`).")
    a("- `CaseKey`, `Route`, `Seq` e `ReviewDate` repetem nomes entre tabelas sem formar vínculo de chave.")
    a("- `M00_BaseInfo` é criada pelo carregador da base (`tools/make_db.py`); `Account` fica no arquivo de "
      "contas local (`local_accounts.sqlite`), fora do Git.")
    a("- `M02_ValidationLog` não tem chave primária declarada: é um registro sequencial por execução.")
    a("")
    return "\n".join(out)


def main(argv):
    info, views, colver = build_schema()
    text = render(info, views, colver, descriptions(info))
    if "--check" in argv:
        old = open(OUT, encoding="utf-8").read() if os.path.exists(OUT) else ""
        strip = lambda s: re.sub(r"\*\*data\*\* \S+", "", s)  # noqa: E731
        ok = strip(old) == strip(text)
        print("docs/13 atualizado" if ok else "docs/13 desatualizado: rode python tools/doc_inventory.py")
        return 0 if ok else 1
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(f"{OUT}: {len(info)} tabelas, {sum(len(v['cols']) for v in info.values())} colunas")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
