"""Percorre as 26 telas do aplicativo (conta Master, cópia editável do projeto de exemplo),
captura cada uma e marca o intervalo de tempo de cada tela para cruzar com o rastro de SQL."""
import json
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import WORK  # noqa: E402
import time

from playwright.sync_api import sync_playwright

ORDER = [("Home", ["T01", "T02", "T03"]),
         ("Analysis Parameters Setup", ["T04", "T10", "T11", "T16", "T17", "T38", "T41"]),
         ("Results", ["T05", "T06", "T18"]),
         ("Auxiliary Data", ["T09", "T12", "T13", "T14", "T15", "T46", "T48", "T39", "T40", "T42"]),
         ("Help and export", ["T07", "T08", "T47"])]
TITLES = json.load(open(os.path.join(WORK, "pages.json")))
OUT = os.path.join(WORK, "cap")
APP = os.environ.get("I3ET_APP_URL", "http://localhost:8502/")
MASTER_PWD = os.environ.get("I3ET_MASTER_PASSWORD", "catalogo123")
os.makedirs(OUT, exist_ok=True)
marks = {}
log = []


def snap(pg, name):
    pg.screenshot(path=f"{OUT}/{name}.png")


with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1440, "height": 1700}, device_scale_factor=1)
    pg.goto(APP, wait_until="networkidle")
    pg.wait_for_timeout(6000)
    snap(pg, "T01_sem_projeto")
    # conta Master
    try:
        pg.get_by_text("Sign in · master access").first.click()
        pg.wait_for_timeout(1500)
        pg.get_by_role("tab", name="First master").click()
        pg.wait_for_timeout(800)
        pg.get_by_label("E-mail").last.fill("master@nipe.example")
        pg.get_by_label("New password").fill("catalogo-master-1")
        pg.get_by_label("Installation master password").fill(MASTER_PWD)
        pg.get_by_role("button", name="Create master account").click()
        pg.wait_for_timeout(5000)
        log.append("master ok")
    except Exception as e:
        log.append(f"master fail {e}")
    # projeto de exemplo e cópia editável
    try:
        btn = pg.get_by_role("button", name="(read-only)")
        btn.first.scroll_into_view_if_needed()
        btn.first.click()
        pg.wait_for_timeout(6000)
        pg.get_by_label("Name for the copy").fill("Catalogo de telas")
        pg.get_by_role("button", name="Save a copy").click()
        pg.wait_for_timeout(6000)
        sel = pg.locator("[data-testid='stSelectbox']").filter(has_text="Open a saved project")
        sel.locator("div[data-baseweb='select']").click()
        pg.wait_for_timeout(1000)
        pg.get_by_role("option", name="Catalogo de telas").first.click()
        pg.wait_for_timeout(1500)
        pg.get_by_role("button", name="Open saved project").click()
        pg.wait_for_timeout(6000)
        log.append("copy ok")
    except Exception as e:
        log.append(f"copy fail {e}")
    pg.evaluate("window.scrollTo(0,0)")
    for menu, keys in ORDER:
        for k in keys:
            name = f"{k} · {TITLES[k]['title']}"
            t0 = time.time()
            try:
                more = pg.get_by_text("View ", exact=False).filter(has_text="more")
                if more.count():
                    more.first.click(); pg.wait_for_timeout(800)
                pg.get_by_role("link", name=name).first.click(timeout=10000)
                pg.wait_for_timeout(9000)
                snap(pg, k)
                txt = pg.locator("section.main, [data-testid='stMain']").first.inner_text(timeout=5000)
                open(f"{OUT}/{k}.txt", "w").write(txt)
                log.append(f"ok {k}")
            except Exception as e:
                log.append(f"fail {k} {e}")
            marks[k] = [t0, time.time()]
    b.close()
json.dump(dict(marks=marks, log=log), open(os.path.join(WORK, "marks.json"), "w"), indent=1)
print("\n".join(log))
