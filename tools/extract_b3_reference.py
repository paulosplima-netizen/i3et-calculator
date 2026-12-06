"""Valores de referência do bloco B3 (M3), lidos da planilha sem alterar nada.

Fase B, B3. A planilha é a fonte de verdade: os testes de paridade comparam o núcleo
com estes valores. Grava tests/fixtures/b3_reference.json, autossuficiente.

Conteúdo:
    m3          'M3 Energy Module', colunas F a BA (6 motorizações x 4 normas x EID/PD),
                linhas 1 a 45: rótulos (1, 3, 4), entradas (5 a 14) e resultados (15 a 45)
    m3_weights  E47 e E48 (urbano do NBR e do EPA)
    m4          'M4 GHG CTG Module', colunas P (valores gerais) e U a Z (ICEV, HEV, SHEV,
                PHEV, SPHEV, BEV), linhas 38 a 90 e 145 a 161; norma e categoria (O2, M2)
    m2_equalized 'M2 GHG Mfg Module', colunas ET a EY (rodada equalizada gravada),
                linhas 8 a 15, 25, 41 e 69 a 81 (potências, bateria, massa por grupo)
    cycles      por guia 'EID-ICEV_<ciclo>': C13 a C39 (resumo do ciclo)
    excel_calc  modo de cálculo e iteração da pasta (xl/workbook.xml, calcPr)

Uso:
    python tools/extract_b3_reference.py [caminho/para/LCA_LV_i3ET_20261119.xlsx]
"""

from __future__ import annotations

import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fase_a_common import REPO, open_workbook  # noqa: E402
from xlsx_cells import col2n, n2col  # noqa: E402

OUT = os.path.join(REPO, "tests", "fixtures", "b3_reference.json")
CYCLE_SHEETS = {"NBR6601": "EID-ICEV_NBR 6601", "NBR7024": "EID-ICEV_NBR 7024",
                "FTP75": "EID-ICEV_FTP-75", "HWFET": "EID-ICEV_HWFET",
                "NEDC": "EID-ICEV_NEDC", "WLTC3B": "EID-ICEV_WLTC Class 3b"}


def _v(x):
    return x if isinstance(x, (int, float, str)) or x is None else str(x)


def block(g, rows, cols) -> dict:
    """{coluna: {linha: valor}} só com células preenchidas."""
    out = {}
    for c in cols:
        col = {str(r): _v(g.get((r, col2n(c)))) for r in rows
               if g.get((r, col2n(c))) not in (None, "")}
        if col:
            out[c] = col
    return out


def main(argv: list[str]) -> int:
    wb = open_workbook(argv)
    ref: dict = {"source": os.path.basename(wb.path)}

    m3 = wb.grid("M3 Energy Module")
    cols_m3 = [n2col(n) for n in range(col2n("F"), col2n("BA") + 1)]
    ref["m3"] = block(m3, range(1, 46), cols_m3)
    ref["m3_labels"] = {str(r): m3.get((r, 4)) for r in range(5, 46) if m3.get((r, 4))}
    ref["m3_weights"] = {"E47": m3.get((47, 5)), "E48": m3.get((48, 5))}

    m4 = wb.grid("M4 GHG CTG Module")
    rows_m4 = list(range(38, 91)) + list(range(145, 162))
    ref["m4"] = block(m4, rows_m4, ["P", "U", "V", "W", "X", "Y", "Z"])
    ref["m4_labels"] = {str(r): m4.get((r, col2n("N"))) for r in rows_m4
                        if m4.get((r, col2n("N")))}
    ref["m4_context"] = {"norm": m4.get((2, col2n("O"))), "category": m4.get((2, col2n("M"))),
                         "configs": {c: m4.get((3, col2n(c))) for c in "UVWXYZ"}}

    m2 = wb.grid("M2 GHG Mfg Module")
    rows_m2 = list(range(8, 16)) + [25, 41] + list(range(69, 82))
    ref["m2_equalized"] = block(m2, rows_m2, ["ET", "EU", "EV", "EW", "EX", "EY"])

    ref["cycles"] = {}
    for idtc, guia in CYCLE_SHEETS.items():
        g = wb.grid(guia)
        ref["cycles"][idtc] = {str(r): _v(g.get((r, 3))) for r in range(13, 40)
                               if g.get((r, 3)) not in (None, "")}

    xml = wb.zip.read("xl/workbook.xml").decode("utf-8")
    m = re.search(r"<calcPr[^>]*>", xml)
    ref["excel_calc"] = m.group(0) if m else None

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(ref, fh, ensure_ascii=False, indent=1, sort_keys=True)
    print("gravado:", OUT, f"({len(ref['m3'])} colunas do M3, {len(ref['m4'])} do M4)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
