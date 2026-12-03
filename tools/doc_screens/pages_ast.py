"""Extract, from each Streamlit page, its docstring and the ordered list of visible elements."""
import ast
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROOT, WORK  # noqa: E402
import json
import re
import sys

sys.path.insert(0, ROOT)
REPO = ROOT + "/"

KIND = {
    "title": "Título", "header": "Seção", "subheader": "Seção", "markdown": "Texto",
    "tabs": "Abas", "expander": "Painel recolhível", "button": "Botão", "form_submit_button": "Botão",
    "download_button": "Download", "file_uploader": "Importação de arquivo", "selectbox": "Lista",
    "multiselect": "Lista múltipla", "radio": "Opção", "checkbox": "Caixa", "toggle": "Chave",
    "number_input": "Número", "text_input": "Texto (campo)", "text_area": "Texto (área)",
    "data_editor": "Tabela editável", "dataframe": "Tabela", "table": "Tabela", "metric": "Indicador",
    "altair_chart": "Gráfico", "plotly_chart": "Gráfico", "bar_chart": "Gráfico", "line_chart": "Gráfico",
    "slider": "Controle deslizante", "date_input": "Data", "dialog": "Janela", "form": "Formulário",
    "page_link": "Atalho", "caption": "Legenda", "info": "Aviso", "warning": "Aviso",
}
KEEP_TEXT = {"markdown"}


def text_of(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    if isinstance(node, ast.JoinedStr):
        parts = []
        for v in node.values:
            if isinstance(v, ast.Constant):
                parts.append(str(v.value))
            else:
                parts.append("{…}")
        return "".join(parts)
    if isinstance(node, (ast.List, ast.Tuple)):
        return [text_of(e) for e in node.elts]
    return None


def extract(path):
    src = open(REPO + path).read()
    tree = ast.parse(src)
    doc = ast.get_docstring(tree) or ""
    items = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            a = node.func.attr
            if a in KIND:
                lab = text_of(node.args[0]) if node.args else None
                if lab is None:
                    for kw in node.keywords:
                        if kw.arg in ("label", "body"):
                            lab = text_of(kw.value)
                items.append((node.lineno, a, lab))
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "link":
            if node.args and isinstance(node.args[0], ast.Constant):
                items.append((node.lineno, "page_link", node.args[0].value))
    items.sort()
    # tables referenced directly in the page SQL
    tabs = sorted(set(re.findall(r"\b([PDCRM]\d\d[b]?_[A-Za-z]+)\b", src)))
    imports = sorted({n.module for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) and n.module}
                     | {f"{n.module}.{a.name}" for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)
                        and n.module in ("core", "ui") for a in n.names})
    return dict(doc=doc, items=items, tables=tabs, imports=imports, lines=len(src.splitlines()))


from ui.navigation import SCREENS  # noqa: E402

ALIAS = {"T09": "pages/2_Vehicles.py", "T10": "pages/3_Vehicle_parameters.py"}
out = {k: dict(file=v[0], title=v[1], **extract(ALIAS.get(k, v[0]))) for k, v in SCREENS.items()}
json.dump(out, open(os.path.join(WORK, "pages.json"), "w"), ensure_ascii=False, indent=1)
for k, v in out.items():
    print(k, v["title"], v["lines"], len(v["items"]), v["tables"][:8], [i for i in v["imports"] if "." in i])
