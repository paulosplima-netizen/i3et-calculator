"""Valores de referência do bloco B6 (M6, custo de ciclo de vida).

Fase B, B6. A referência é a planilha `LCA_LV_i3ET_20261207.xlsx`: a de 19/11/2026 com o
M6 corrigido pelo autor em 07/12/2026 (fator Brasil/EUA, abatimento, subsídio, licença,
preço da energia, Tabela Price e carbono da fabricação; docs/21, seção 3). A planilha não
é alterada. Grava tests/fixtures/b6_reference.json.

Conteúdo:
    m6   'M6 TCO and LCC Module' B:S, linhas 1 a 289 (seis blocos anuais, parâmetros,
         entradas G188:L242, preço, custo nivelado e abatimento, curvas de depreciação e de
         manutenção)
    cp   'i3ET Control Panel' P e Z, linhas 138 a 204 (parâmetros do M6)

Uso:
    python tools/extract_b6_reference.py LCA_LV_i3ET_20261207.xlsx
"""

from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from extract_b3_reference import block, col2n, n2col  # noqa: E402
from fase_a_common import REPO, open_workbook  # noqa: E402

OUT = os.path.join(REPO, "tests", "fixtures", "b6_reference.json")


def main(argv: list[str]) -> int:
    wb = open_workbook(argv)
    ref: dict = {"source": "LCA_LV_i3ET_20261207.xlsx (M6 corrigido pelo autor em 07/12/2026)"}
    m6 = wb.grid("M6 TCO and LCC Module")
    cols = [n2col(n) for n in range(col2n("B"), col2n("S") + 1)]
    ref["m6"] = block(m6, range(1, 290), cols)
    cp = wb.grid("i3ET Control Panel")
    ref["cp"] = block(cp, range(138, 205), ["O", "P", "Z"])
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(ref, fh, ensure_ascii=False, indent=1, sort_keys=True)
    print("gravado:", OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
