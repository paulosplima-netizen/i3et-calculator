"""Recalcula uma cópia da planilha no LibreOffice com células do Control Panel alteradas.

Serve ao gabarito do B5 (tools/extract_b5_reference.py): a planilha gravada tem a redução
desligada, e os valores com ela ligada só existem recalculando. Abre o arquivo pelo UNO, liga
o cálculo iterativo (a equalização da planilha é circular), escreve Control Panel Z9 e
recalcula N vezes (20 bastam para o ponto fixo; 2 não bastam: as baterias ficam atrasadas).
A planilha original não é alterada: o resultado vai para outro arquivo.

B6: serve também aos gabaritos do custo por combustível (tools/extract_b6_reference.py), com
o combustível da análise (Control Panel Z19) trocado. O terceiro argumento é o valor de Z9
(forma do B5) ou uma lista de atribuições "CÉLULA=valor" separadas por "|"; números são
gravados como número.

Uso (Python do sistema, com o módulo uno do LibreOffice):
    python3 tools/recalc_workbook.py ORIGEM.xlsx DESTINO.xlsx Yes 20
    python3 tools/recalc_workbook.py ORIGEM.xlsx DESTINO.xlsx "Z19=Gasoline E30" 20
"""
import subprocess
import sys
import time

import uno  # noqa: I001  (módulo do LibreOffice)
from com.sun.star.beans import PropertyValue

URL = "uno:socket,host=localhost,port=2002;urp;StarOffice.ComponentContext"


def prop(nome, valor):
    p = PropertyValue()
    p.Name, p.Value = nome, valor
    return p


def main(argv: list[str]) -> int:
    src, dst, z9 = argv[1], argv[2], argv[3]
    atribuicoes = ([a.split("=", 1) for a in z9.split("|")] if "=" in z9 else [("Z9", z9)])
    vezes = int(argv[4]) if len(argv) > 4 else 20
    proc = subprocess.Popen(["soffice", "--headless", "--invisible", "--norestore",
                             "--accept=socket,host=localhost,port=2002;urp;"])
    local = uno.getComponentContext()
    res = local.ServiceManager.createInstanceWithContext(
        "com.sun.star.bridge.UnoUrlResolver", local)
    ctx = None
    for _ in range(60):
        try:
            ctx = res.resolve(URL)
            break
        except Exception:
            time.sleep(1)
    desk = ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
    doc = desk.loadComponentFromURL(uno.systemPathToFileUrl(src), "_blank", 0,
                                    (prop("Hidden", True),))
    doc.IsIterationEnabled = True
    doc.IterationCount = 1000
    doc.IterationEpsilon = 1e-9
    painel = doc.Sheets.getByName("i3ET Control Panel")
    for celula, valor in atribuicoes:
        try:
            painel.getCellRangeByName(celula).setValue(float(valor))
        except ValueError:
            painel.getCellRangeByName(celula).setString(valor)
    t = time.time()
    for _ in range(vezes):
        doc.calculateAll()
    print("recalculado em", round(time.time() - t, 1), "s")
    doc.storeToURL(uno.systemPathToFileUrl(dst), (prop("FilterName", "Calc MS Excel 2007 XML"),))
    doc.close(True)
    try:
        desk.terminate()
    except Exception:
        pass
    proc.wait(timeout=60)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
