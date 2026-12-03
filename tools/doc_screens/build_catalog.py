"""Monta docs/14-catalogo-de-telas.md e as capturas em docs/interface/catalogo/.
Ordem: pages_ast.py → writes.py → (app rodando com o rastro) tour.py → reads.py → proto.py → este."""
import json
import os
import shutil
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROOT, WORK  # noqa: E402
from fichas import F, PENDENTES

OUT = os.path.join(ROOT, "docs", "interface", "catalogo")
MD = os.path.join(ROOT, "docs", "14-catalogo-de-telas.md")
REL = "interface/catalogo"
P = json.load(open(os.path.join(WORK, "pages.json")))
R = json.load(open(os.path.join(WORK, "reads.json")))
W = json.load(open(os.path.join(WORK, "writes.json")))
PR = json.load(open(os.path.join(WORK, "proto.json")))
MENUS = {"Home": ["T01", "T02", "T03"],
         "Analysis Parameters Setup": ["T04", "T10", "T11", "T16", "T17", "T38", "T41"],
         "Results": ["T05", "T06", "T18"],
         "Auxiliary Data": ["T09", "T12", "T13", "T14", "T15", "T46", "T48", "T39", "T40", "T42"],
         "Help and export": ["T07", "T08", "T47"]}
MENU_PT = {"Home": "Home", "Analysis Parameters Setup": "Analysis Parameters Setup", "Results": "Results",
           "Auxiliary Data": "Auxiliary Data", "Help and export": "Help and export"}
ALIAS = {"T09": "pages/2_Vehicles.py", "T10": "pages/3_Vehicle_parameters.py"}
EXTRA_W = {"T09": ["D01_Vehicle", "D02_EvaluationAlternative", "D03_VehicleParamValue"],
           "T10": ["D03_VehicleParamValue"],
           "T41": ["C15_Replacement", "C16_EndOfLife", "C34_MassValidation", "C35_VehicleLifeStage"]}
COMMON = {"M03_Project", "D22_FormatSetting"}
MASTER = {"T39", "T40", "T42"}

if os.path.exists(OUT):
    shutil.rmtree(OUT)
os.makedirs(f"{OUT}/aplicativo")
os.makedirs(f"{OUT}/prototipo")


def save(src, dst, w=1000):
    im = Image.open(src).convert("RGB")
    im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
    im.save(dst, quality=75, optimize=True)


menu_of = {k: m for m, ks in MENUS.items() for k in ks}
order = [k for ks in MENUS.values() for k in ks]
for k in order:
    save(os.path.join(WORK, "cap", f"{k}.png"), f"{OUT}/aplicativo/{k}.jpg")
    if k in PR:
        save(os.path.join(WORK, "cap_proto", f"{k}.png"), f"{OUT}/prototipo/{k}.jpg")
save(os.path.join(WORK, "cap", "T01_sem_projeto.png"), f"{OUT}/aplicativo/T01_sem_projeto.jpg")

KIND = {"title": None, "header": "sec", "subheader": "sec", "tabs": "tabs", "expander": "exp",
        "button": "Botão", "form_submit_button": "Botão", "download_button": "Download",
        "file_uploader": "Importação de arquivo", "selectbox": "Lista", "multiselect": "Lista",
        "radio": "Opção", "checkbox": "Caixa", "toggle": "Chave", "number_input": "Número",
        "text_input": "Campo", "text_area": "Campo", "data_editor": "Tabela editável",
        "metric": "Indicador", "slider": "Controle", "page_link": "Atalho"}


def blocks(k):
    out, seen = [], set()
    for _, a, lab in P[k]["items"]:
        kind = KIND.get(a)
        if not kind or lab in (None, ""):
            continue
        if isinstance(lab, list):
            lab = " · ".join(str(x) for x in lab)
        lab = str(lab).replace("|", "/").replace("{…}", "…")
        key = (kind, lab)
        if key in seen:
            continue
        seen.add(key)
        if kind == "sec":
            out.append(f"- **{lab}**")
        elif kind == "tabs":
            out.append(f"- Abas: *{lab}*")
        elif kind == "exp":
            out.append(f"- Painel recolhível: *{lab}*")
        elif kind == "Atalho":
            t = P.get(lab, {}).get("title", "")
            out.append(f"  - Atalho → {lab} · {t}")
        else:
            out.append(f"  - {kind}: “{lab}”")
    return out


def tables(k):
    rd = set(R[k]["read"]) - COMMON
    note = ""
    if len(R[k]["read"]) > 30:
        rd = (set(P[k]["tables"]) | set(W[k]["short"])) - COMMON
        note = " (a tela carrega a base inteira pelo `core.loader`; listadas as tabelas que ela usa)"
    elif not rd:
        rd = (set(P[k]["tables"]) | set(W[k]["short"])) - COMMON
    wr = sorted(set(W[k]["write"]) | set(EXTRA_W.get(k, [])))
    return sorted(rd), wr, note


A = []
a = A.append
a("# Catálogo de telas do aplicativo i3ET Calculator")
a("")
import datetime as _dt
import subprocess as _sp
_commit = _sp.run(["git", "-C", ROOT, "log", "-1", "--format=%h %cs"], capture_output=True, text=True).stdout.strip()
a(f"**Gerado por** `tools/doc_screens/` · **código** {_commit} · **data** {_dt.date.today().isoformat()} · "
  f"**telas em uso:** {len(order)} · **referência de interface:** Interfaces Revisadas para o i3ET_T01-T46_20261116")
a("")
a("Este catálogo documenta as telas **como estão no aplicativo**, uma ficha por tela, e compara cada uma com a tela revisada "
  "que é a especificação-alvo desde 16/11/2026. Ele substitui, para as telas em uso, a descrição das sete telas da 0.9.0 no "
  "§4 de `docs/04` e completa as descrições por fase (`docs/06` §8 e as especificações do B1 e do B2), que registram como "
  "cada tela foi especificada, e não como ficou.")
a("")
a("## Como foi feito e como manter")
a("")
a("- **Capturas do aplicativo:** o código do repositório rodou com a base de referência mais as tabelas do B2 (`tools/load_b2.py`), "
  "uma conta Master e o projeto de exemplo “Excel Model LCA_LV_i3ET_20261119”, que é somente leitura; por isso os controles de "
  "edição aparecem desabilitados e as telas mostram o aviso de cópia editável. Largura 1440 px.")
a("- **Capturas dos protótipos:** os arquivos HTML do pacote Interfaces Revisadas, abertos no navegador na mesma largura.")
a("- **Blocos e controles:** lidos do código de cada tela (seções, abas, campos, botões e atalhos, na ordem do arquivo). "
  "Os rótulos ficam em inglês, como na interface; o glossário (`docs/glossario.md`) traz a tradução.")
a("- **Tabelas lidas:** registradas durante a navegação, pelo rastro das consultas ao banco. **Tabelas gravadas:** lidas do "
  "código da tela e das funções de `core/` e `ui/` que ela chama. `M03_Project` e `D22_FormatSetting` são lidas por todas as "
  "telas (cabeçalho do projeto e formato dos números) e não se repetem nas fichas. A composição de cada tabela está em "
  "`docs/13-inventario-de-tabelas.md`.")
a("- **Comparação com o protótipo:** redigida a partir das duas capturas, dos títulos e botões de cada protótipo e das decisões "
  "registradas. “Ainda não no aplicativo” não quer dizer descartado: pela regra de 18/11, descartar algo do protótipo depende "
  "da aprovação do autor; adiar é decisão do Claude.")
a("- **Para atualizar:** `tools/doc_screens/README.md` explica a sequência (`pages_ast.py` e `writes.py` leem o código; "
  "`tour.py` percorre o aplicativo com o rastro de SQL ligado; `reads.py` cruza o rastro com as telas; `proto.py` captura os "
  "protótipos; `fichas.py` guarda o texto redigido de cada ficha; `build_catalog.py` monta este arquivo). A cada versão "
  "publicada (§8.1 de `docs/04`), refazer as capturas e revisar em `fichas.py` as fichas das telas alteradas.")
a("")
a("## Mapa de navegação")
a("")
a("| Menu | Tela | Arquivo | Protótipo | Situação |")
a("|---|---|---|---|---|")
for m, ks in MENUS.items():
    for k in ks:
        proto = PR[k]["title"].replace("i3ET — ", "").replace("|", "/") if k in PR else "—"
        a(f"| {m} | [{k} · {P[k]['title']}](#{k.lower()}) | `{ALIAS.get(k, P[k]['file'])}` | {proto} | {F[k]['sit']} |")
a("")
cnt = {}
for k in order:
    cnt[F[k]["sit"]] = cnt.get(F[k]["sit"], 0) + 1
PL = {"Segue o protótipo com acréscimos": "seguem o protótipo com acréscimos",
      "Simplificada em relação ao protótipo": "estão simplificadas em relação ao protótipo",
      "Tela da 0.9.0 mantida": "são telas da 0.9.0 mantidas",
      "Nova, sem protótipo": "são novas, sem protótipo"}
a("Resumo: " + "; ".join(f"{v} {PL[s]}" for s, v in cnt.items()) + ". "
  "T09 e T10 ainda executam as páginas da 0.9.0 (`pages/2_Vehicles.py` e `pages/3_Vehicle_parameters.py`). "
  "T39, T40 e T42 só mostram conteúdo para quem entrou com conta Master.")
a("")
a("## Telas do plano que ainda não existem")
a("")
a("Previstas no quadro do Monday e no pacote Interfaces Revisadas; entram com os blocos indicados.")
a("")
a("| Telas | Bloco | Conteúdo |")
a("|---|---|---|")
for t, b, c in PENDENTES:
    a(f"| {t} | {b} | {c} |")
a("")
a("## Fichas das telas")
a("")
for m, ks in MENUS.items():
    a(f"### Menu {m}")
    a("")
    for k in ks:
        f = F[k]
        rd, wr, note = tables(k)
        a(f"#### {k}")
        a("")
        a(f"**{k} · {P[k]['title']}** · menu {m} · arquivo `{ALIAS.get(k, P[k]['file'])}` ({P[k]['lines']} linhas)"
          + (" · **só Master**" if k in MASTER else ""))
        a("")
        a(f"**Finalidade.** {f['fin']}")
        a("")
        if k in PR:
            a("| Aplicativo (02/12/2026) | Protótipo revisado (16/11/2026) |")
            a("|---|---|")
            a(f"| ![{k} no aplicativo]({REL}/aplicativo/{k}.jpg) | ![{k} no protótipo]({REL}/prototipo/{k}.jpg) |")
        else:
            a(f"![{k} no aplicativo]({REL}/aplicativo/{k}.jpg)")
        a("")
        a("**Blocos e controles** (na ordem do código)")
        a("")
        bl = blocks(k)
        A.extend(bl if bl else ["- Tela de consulta, sem controles próprios além dos comuns."])
        a("")
        a(f"**Tabelas lidas:** {', '.join(rd) if rd else '—'}{note}")
        a("")
        a(f"**Tabelas gravadas:** {', '.join(wr) if wr else 'nenhuma (somente consulta)'}")
        a("")
        a(f"**Comparação com o protótipo — {f['sit'].lower()}**")
        a("")
        a("| | |")
        a("|---|---|")
        a(f"| No protótipo | {f['tem']} |")
        a(f"| Acrescentado no aplicativo | {f['acr']} |")
        a(f"| Do protótipo, ainda não no aplicativo | {f['falta']} |")
        a("")
        a(f"**Referências:** {f['docs']}")
        a("")
open(MD, "w", encoding="utf-8").write("\n".join(A))
print(MD, len(A), "linhas")
