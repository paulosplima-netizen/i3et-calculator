"""Fixtures do B5 (M5, redução de massa): biblioteca de materiais leves, mapa dos materiais
de carroceria e chassi e parâmetros novos.

Fase B, bloco B5 (docs/19-dicionario-de-dados-b5.md). A planilha não é alterada.

Fontes:
    biblioteca  '3-LWP Lightweighting' D3:AX47 (45 materiais: propriedades, MSR, CO₂e,
                custo, fontes e revisão).
    mapa        'M5 Lightweighting' linhas 18 a 32: cada material da lista de fatores que
                aparece em carroceria e chassi (A+B), o material da biblioteca a que a
                planilha o associa (coluna F) e os parâmetros do Control Panel que dão o
                teor substituído (M), a razão de substituição (L) e o custo (K).
    parâmetros  o que a planilha tem fixo em fórmula e o aplicativo trata como parâmetro
                (o 1,2 do fator do HSLA, M5 D32 = D18 × 1,2).

Blocos:
    IL1  biblioteca -> P44_LightweightMaterial
    IL2  mapa -> P76_LightweightMaterialMap
    IL3  parâmetros novos -> data/csv/fase_a/P30_ControlParam.leveza.csv
    IL4  gravação dos CSV

Uso:
    python tools/import_lightweighting.py [caminho/para/LCA_LV_i3ET_20261119.xlsx]
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import fase_a_common as fa  # noqa: E402
from import_use_phase import P30_COLS, write  # noqa: E402
from xlsx_cells import col2n  # noqa: E402

OUT_B = os.path.join(fa.REPO, "data", "csv", "fase_b")
OUT_A = fa.CSV_DIR
SRC = "LCA_LV_i3ET_20261119.xlsx"

# --------------------------------------------------------------------------
# BLOCO IL1 -- biblioteca de materiais leves (3-LWP)
# --------------------------------------------------------------------------
P44_COLS = ["IDLM", "SeqLM", "MaterialType", "DsLM", "MaterialClass", "Applications",
            "YoungModulusGPa", "YieldStrengthMPa", "UTSMPa", "DensityGcm3", "MSRDesign",
            "ReplacementPotential", "AreaRatio", "WeightRatio", "MSRStrength", "MSRChosen",
            "RecycledContent", "CO2ePrimary", "CO2eRecycled", "EnergyPrimaryMJkg",
            "EnergyRecycledMJkg", "CostUSDkg", "PriceRange", "Composition", "RefIDs",
            "Authors", "Title", "Source", "SourceYear", "DOI", "ReviewStatus",
            "ValidationNotes", "RecommendedUse", "SourceCells"]
#: coluna da planilha -> coluna de P44 (as numéricas)
NUMS = {"H": "YoungModulusGPa", "I": "YieldStrengthMPa", "J": "UTSMPa", "K": "DensityGcm3",
        "L": "MSRDesign", "M": "ReplacementPotential", "N": "AreaRatio", "O": "WeightRatio",
        "P": "MSRStrength", "Q": "MSRChosen", "S": "CO2ePrimary", "T": "CO2eRecycled",
        "U": "EnergyPrimaryMJkg", "V": "EnergyRecycledMJkg", "W": "CostUSDkg"}
TEXTS = {"D": "MaterialType", "E": "DsLM", "F": "MaterialClass", "G": "Applications",
         "R": "RecycledContent", "X": "PriceRange", "AO": "RefIDs", "AP": "Authors",
         "AQ": "Title", "AR": "Source", "AS": "SourceYear", "AT": "DOI",
         "AV": "ReviewStatus", "AW": "ValidationNotes", "AX": "RecommendedUse"}
#: composição (Fe a Cu, outros) e, nas baterias, as colunas próprias
COMPOSITION = ["Y", "Z", "AA", "AB", "AC", "AD", "AE", "AF", "AG", "AH", "AI", "AJ", "AK",
               "AL", "AM", "AN"]


def _texto(v):
    t = fa.text(v)
    return None if t in (None, "–", "—") else t


def p44(wb) -> list[dict]:
    g = wb.grid("3-LWP Lightweighting")
    cab = {c: _texto(g.get((2, col2n(c)))) for c in COMPOSITION}
    out = []
    for seq, r in enumerate(range(3, 48), 1):
        linha = {"IDLM": f"LM{seq:02d}", "SeqLM": seq, "SourceCells": f"3-LWP D{r}:AX{r}"}
        for c, k in NUMS.items():
            linha[k] = fa.num(g.get((r, col2n(c))))
        for c, k in TEXTS.items():
            linha[k] = _texto(g.get((r, col2n(c))))
        comp = [f"{cab[c]}: {v}" for c in COMPOSITION
                if (v := _texto(g.get((r, col2n(c))))) and cab[c]]
        linha["Composition"] = "; ".join(comp) or None
        out.append(linha)
    if len({x["DsLM"] for x in out}) != len(out):
        raise SystemExit("nomes repetidos na biblioteca 3-LWP")
    return out


# --------------------------------------------------------------------------
# BLOCO IL2 -- mapa de carroceria e chassi (M5 linhas 18 a 32)
#   (IDM, material da biblioteca, papel, teor, MSR, custo, base e razão do fator)
#   Escrito à mão a partir das fórmulas: M5 K18 = Control Panel P146 (X122), K20 = P148
#   (X124), L20 = P215 (X140), M20 = P208 (X133) e assim por diante. Os materiais que não
#   são substituídos (N = 0) usam o custo da biblioteca (VLOOKUP na 3-LWP).
# --------------------------------------------------------------------------
P76_COLS = ["IDM", "SeqLMM", "IDLM", "Role", "ShareIDCP", "MSRIDCP", "CostIDCP", "EFBaseIDM",
            "EFRatioIDCP", "SourceCells", "NotesLMM"]
MAP = [
    ("1", "Mild Steel (AISI 1018)", "Replaced", None, None, "X122", None, None, 18,
     "Aco comum: a parte substituida e a soma dos teores (M5 M18)"),
    ("3", "Mild Steel (AISI 1018)", "Unchanged", None, None, None, None, None, 19,
     "Custo do aco comum (associacao da planilha)"),
    ("4a", "Aluminium 6061-T6", "Substitute", "X133", "X140", "X124", None, None, 20, ""),
    ("4b", "Aluminium 7075-T6", "Substitute", "X134", "X141", "X125", None, None, 21, ""),
    ("5", "Aluminium A356-T6 (Sand/Die Cast)", "Unchanged", None, None, None, None, None, 22,
     ""),
    ("6", "Copper (ETP, 99.9% Cu)", "Unchanged", None, None, None, None, None, 23, ""),
    ("7", "Zinc (SHG, 99.995% Zn)", "Unchanged", None, None, None, None, None, 24, ""),
    ("8", "Magnesium AZ31B (Wrought)", "Substitute", "X137", "X144", "X128", None, None, 25,
     ""),
    ("9", "Glass (Float / Laminated)", "Unchanged", None, None, None, None, None, 26, ""),
    ("10", "Polypropylene (PP – Homo/Copolymer)", "Unchanged", None, None, None, None, None,
     27, ""),
    ("11", "Rubber (SBR)", "Unchanged", None, None, None, None, None, 28, ""),
    ("12", "CFRP – Unidirectional Prepreg (UD, PAN-based)", "Substitute", "X135", "X142",
     "X126", None, None, 29, ""),
    ("14", "CFRP – Chopped / Sheet Moulding Compound (SMC)", "Substitute", "X136", "X143",
     "X127", None, None, 30,
     "A planilha associa o GFRP da lista de fatores ao CFRP SMC da biblioteca (M5 F30)"),
    ("40", "Mild Steel (AISI 1018)", "Unchanged", None, None, None, None, None, 31,
     "Outros: custo do aco comum (associacao da planilha)"),
    ("HSLA", "HSLA Steel (ASTM A572 Gr.50)", "Substitute", "X132", "X139", "X123", "1",
     "LW_HSLA_EFR", 32, "Fora da lista de fatores: fator = aco comum x LW_HSLA_EFR (M5 D32)"),
]


def p76(lib: list[dict]) -> list[dict]:
    ids = {x["DsLM"]: x["IDLM"] for x in lib}
    out = []
    for seq, (idm, ds, papel, teor, msr, custo, base, razao, r, nota) in enumerate(MAP, 1):
        if ds not in ids:
            raise SystemExit(f"material {ds!r} fora da biblioteca 3-LWP")
        out.append(dict(IDM=idm, SeqLMM=seq, IDLM=ids[ds], Role=papel, ShareIDCP=teor,
                        MSRIDCP=msr, CostIDCP=custo, EFBaseIDM=base, EFRatioIDCP=razao,
                        SourceCells=f"M5 Lightweighting B{r}:O{r}", NotesLMM=nota or None))
    return out


# --------------------------------------------------------------------------
# BLOCO IL3 -- parâmetros novos (P30)
# --------------------------------------------------------------------------
NEW_PARAMS = [
    ("LW_HSLA_EFR", "LWP", "M5 D32", "E",
     "HSLA steel emission factor relative to mild steel", "-", 1.2, None,
     "M5 Lightweighting D32 = D18 x 1,2 (constante na formula)"),
]


def new_params() -> list[dict]:
    return [dict(IDCP=i, Cell=c, Section=sec, Level=lv, DsCP=ds, utCP=un, IsCalculated=0,
                 DefaultValue=val, DefaultText=txt, Reference=f"i3ET {SRC}, {ref}",
                 UsedByModule="M5")
            for i, sec, c, lv, ds, un, val, txt, ref in NEW_PARAMS]


# --------------------------------------------------------------------------
# BLOCO IL4 -- gravação
# --------------------------------------------------------------------------
def main(argv: list[str]) -> int:
    wb = fa.open_workbook(argv)
    lib = p44(wb)
    write(OUT_B, "P44_LightweightMaterial", P44_COLS, lib)
    write(OUT_B, "P76_LightweightMaterialMap", P76_COLS, p76(lib))
    write(OUT_A, "P30_ControlParam.leveza", P30_COLS, new_params())
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
