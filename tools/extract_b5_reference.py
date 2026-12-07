"""Valores de referência do bloco B5 (M5, redução de massa).

Fase B, B5. A planilha gravada tem a redução desligada (Control Panel Z9 = No), e com ela
desligada o M5 só repete o veículo original. Os valores com a redução ligada vêm de uma cópia
recalculada no LibreOffice (tools/recalc_workbook.py, Z9 = Yes, 20 recálculos do ponto fixo
circular). A planilha original não é alterada. Grava tests/fixtures/b5_reference.json.

Conteúdo (da cópia recalculada):
    m5      'M5 Lightweighting' B:AD, linhas 2 a 32 (antes: P a V; depois: X a AD)
    m4      'M4 GHG CTG Module' U:Z, linhas 62 a 104, 145 e 146
    cp      Control Panel Z9 e Z130:Z144

Uso:
    python3 tools/recalc_workbook.py LCA_LV_i3ET_20261119.xlsx /tmp/lw_on.xlsx Yes 20
    python tools/extract_b5_reference.py /tmp/lw_on.xlsx
"""

from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from extract_b3_reference import block, col2n, n2col  # noqa: E402
from fase_a_common import REPO, open_workbook  # noqa: E402

OUT = os.path.join(REPO, "tests", "fixtures", "b5_reference.json")


def main(argv: list[str]) -> int:
    wb = open_workbook(argv)
    ref: dict = {"source": "LCA_LV_i3ET_20261119.xlsx recalculado no LibreOffice com Z9 = Yes "
                           "(tools/recalc_workbook.py, 20 recalculos)"}
    m5 = wb.grid("M5 Lightweighting")
    cols = [n2col(n) for n in range(col2n("B"), col2n("AD") + 1)]
    ref["m5"] = block(m5, range(2, 33), cols)
    m4 = wb.grid("M4 GHG CTG Module")
    ref["m4"] = block(m4, list(range(62, 105)) + [145, 146], ["U", "V", "W", "X", "Y", "Z"])
    cp = wb.grid("i3ET Control Panel")
    ref["cp"] = block(cp, [9] + list(range(130, 145)), ["Z"])
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(ref, fh, ensure_ascii=False, indent=1, sort_keys=True)
    print("gravado:", OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
