"""Tabelas que cada tela grava: SQL de escrita na própria página e nas funções de core/ e ui/ que ela chama
(até dois níveis dentro do mesmo módulo). Também acrescenta as tabelas citadas como base["P02"]."""
import ast
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROOT, WORK  # noqa: E402
import json
import re

REPO = ROOT + "/"
P = json.load(open(os.path.join(WORK, "pages.json")))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from doc_inventory import build_schema  # noqa: E402
S = build_schema()[0]
FULL = {t.split("_")[0]: t for t in S}
FULL.update({"M00": "M00_BaseInfo"})
WR = re.compile(r"(?:INSERT\s+(?:OR\s+\w+\s+)?INTO|UPDATE|DELETE\s+FROM|REPLACE\s+INTO)\s+([PDCRM]\d\d[b]?_[A-Za-z]+)", re.I)
TOSQL = re.compile(r"to_sql\(\s*[\"']([PDCRM]\d\d[b]?_[A-Za-z]+)")
SHORT = re.compile(r"\[\s*[\"']([PDCRM]\d\d[b]?)[\"']\s*\]")
ALIAS = {"T09": "pages/2_Vehicles.py", "T10": "pages/3_Vehicle_parameters.py"}

mods = {}


def module(name):
    if name not in mods:
        path = REPO + name.replace(".", "/") + ".py"
        try:
            src = open(path).read()
        except FileNotFoundError:
            mods[name] = None
            return None
        tree = ast.parse(src)
        funcs = {n.name: ast.get_source_segment(src, n) for n in ast.walk(tree)
                 if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
        mods[name] = (src, funcs)
    return mods[name]


def calls_in(code):
    out = set()
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return out
    for n in ast.walk(tree):
        if isinstance(n, ast.Call):
            f = n.func
            if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name):
                out.add((f.value.id, f.attr))
            elif isinstance(f, ast.Name):
                out.add((None, f.id))
    return out


res = {}
for k, v in P.items():
    path = ALIAS.get(k, v["file"])
    src = open(REPO + path).read()
    tree = ast.parse(src)
    imported = {}
    for n in ast.walk(tree):
        if isinstance(n, ast.ImportFrom) and n.module in ("core", "ui"):
            for a in n.names:
                imported[a.asname or a.name] = f"{n.module}.{a.name}"
    writes = set(WR.findall(src)) | set(TOSQL.findall(src))
    short = {FULL[s] for s in SHORT.findall(src) if s in FULL}
    seen = set()
    frontier = [(imported[m], f) for m, f in calls_in(src) if m in imported]
    for depth in range(3):
        nxt = []
        for modname, fn in frontier:
            if (modname, fn) in seen:
                continue
            seen.add((modname, fn))
            m = module(modname)
            if not m or fn not in m[1]:
                continue
            code = m[1][fn]
            writes |= set(WR.findall(code)) | set(TOSQL.findall(code))
            for mm, ff in calls_in(code):
                if mm is None:
                    nxt.append((modname, ff))
        frontier = nxt
    writes = {w for w in writes if w in S or w == "M00_BaseInfo"}
    res[k] = dict(write=sorted(writes), short=sorted(short), called=sorted(f"{a}.{b}" for a, b in seen))
    print(k, sorted(writes), sorted(short))
json.dump(res, open(os.path.join(WORK, "writes.json"), "w"), indent=1)
