"""Cruza o rastro de SQL (trace/sitecustomize.py) com o intervalo de cada tela (tour.py)."""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import TRACE, WORK  # noqa: E402

marks = json.load(open(os.path.join(WORK, "marks.json")))["marks"]
rows = []
for line in open(TRACE, encoding="utf-8"):
    if "\t" in line:
        t, s = line.rstrip("\n").split("\t", 1)
        rows.append((float(t), s))
TB = re.compile(r"\b([PDCRM]\d\d[b]?_[A-Za-z]+|R46_RunComparison|EF_Effective)\b")
out = {}
for k, (a, b) in marks.items():
    rd, wr = set(), set()
    for t, s in rows:
        if a <= t <= b:
            alvo = wr if re.match(r"\s*(INSERT|UPDATE|DELETE|REPLACE|CREATE|DROP|ALTER)", s.upper()) else rd
            alvo.update(TB.findall(s))
    out[k] = dict(read=sorted(rd), write=sorted(wr))
json.dump(out, open(os.path.join(WORK, "reads.json"), "w"), indent=1)
print(len(out), "telas")
