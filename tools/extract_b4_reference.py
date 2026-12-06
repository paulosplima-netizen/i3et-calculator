"""Valores de referência do bloco B4 (M4, fase de uso e ciclo de vida), lidos da planilha sem
alterar nada.

Fase B, B4. A planilha é a fonte de verdade: os testes de paridade comparam o núcleo com estes
valores. Grava tests/fixtures/b4_reference.json, autossuficiente.

Conteúdo:
    m4        'M4 GHG CTG Module', colunas P (valores gerais) e U a Z (ICEV a BEV),
              linhas 3 a 144: energéticos (6 a 37), distância e UF (38 a 49), uso (83 a 144)
    upp       '14 UPP_Daily Driving Profile' D10:F23 (resumo do perfil escolhido) e as colunas
              U a AF das linhas 6 a 705 (distribuição normalizada)
    cp        Control Panel P18:P34 (autonomia, dias, distâncias, UF, vida) e BP29:BU43
              (berço ao túmulo por motorização e combustível)
    m2_total  'M2 GHG Mfg Module' ET695:EY696 (vida do veículo e berço ao portão gravados)

Uso:
    python tools/extract_b4_reference.py [caminho/para/LCA_LV_i3ET_20261119.xlsx]
"""

from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from extract_b3_reference import block, col2n, n2col  # noqa: E402
from fase_a_common import REPO, open_workbook  # noqa: E402

OUT = os.path.join(REPO, "tests", "fixtures", "b4_reference.json")


def main(argv: list[str]) -> int:
    wb = open_workbook(argv)
    ref: dict = {"source": os.path.basename(wb.path)}
    m4 = wb.grid("M4 GHG CTG Module")
    ref["m4"] = block(m4, range(3, 145), ["H", "P", "U", "V", "W", "X", "Y", "Z"])
    upp = wb.grid("14 UPP_Daily Driving Profile")
    ref["upp"] = block(upp, range(10, 24), ["D", "E", "F"])
    cols = [n2col(n) for n in range(col2n("U"), col2n("AF") + 1)]
    ref["upp_dist"] = block(upp, range(6, 706), cols)
    ref["upp_top"] = block(upp, range(1, 4), ["M", "N"] + cols)
    cp = wb.grid("i3ET Control Panel")
    ref["cp"] = block(cp, range(18, 35), ["P", "Z"])
    ref["cp_lc"] = block(cp, range(29, 44), ["BP", "BQ", "BR", "BS", "BT", "BU"])
    m2 = wb.grid("M2 GHG Mfg Module")
    ref["m2_total"] = block(m2, [695, 696], ["ET", "EU", "EV", "EW", "EX", "EY"])
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(ref, fh, ensure_ascii=False, indent=1, sort_keys=True)
    print("gravado:", OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
