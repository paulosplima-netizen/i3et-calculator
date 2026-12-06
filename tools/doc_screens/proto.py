"""Captura os protótipos HTML (Interfaces Revisadas) e extrai títulos e botões.
Uso: python tools/doc_screens/proto.py "<pasta Interfaces Revisadas para o i3ET_T01-T46_20261116>" """
import glob
import json
import os
import sys

from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import WORK  # noqa: E402

D = sys.argv[1]
os.makedirs(os.path.join(WORK, "cap_proto"), exist_ok=True)
out = {}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.environ.get("I3ET_CHROME") or None)
    pg = b.new_page(viewport={"width": 1440, "height": 1700})
    for f in sorted(glob.glob(os.path.join(D, "T*_*.html"))):
        k = os.path.basename(f)[:3]
        pg.goto("file:///" + os.path.abspath(f).replace("\\", "/"))
        pg.wait_for_timeout(1500)
        pg.screenshot(path=os.path.join(WORK, "cap_proto", f"{k}.png"))
        out[k] = pg.evaluate("""()=>{const q=s=>[...document.querySelectorAll(s)].map(e=>e.innerText.trim()
            .replace(/\\s+/g,' ')).filter(t=>t&&t.length<140);
            return {title:document.title,h:q('h1,h2,h3,h4,legend,summary'),btn:q('button')}}""")
    b.close()
json.dump(out, open(os.path.join(WORK, "proto.json"), "w"), ensure_ascii=False, indent=1)
print(len(out), "protótipos")
