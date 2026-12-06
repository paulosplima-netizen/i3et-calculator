"""Fixtures do B4 (M4, fase de uso e ciclo de vida): energéticos, curvas de distância diária,
valores de comparação dos fatores e parâmetros novos.

Fase B, bloco B4 (docs/17-dicionario-de-dados-b4.md). A planilha não é alterada.

Fontes:
    energéticos  'M4 GHG CTG Module' linhas 6 a 37 e Control Panel F97:F115, X19:X22,
                 X79:X81: cada energético aponta para os parâmetros de P30 que dão o
                 conteúdo energético e o fator do poço à roda; as misturas apontam para os
                 componentes e para o teor (escritos à mão a partir da leitura das fórmulas).
    curvas       '14 UPP_Daily Driving Profile' AH6:AS23 (linhas 'CDF': coeficientes a, b, c e
                 k de cada trecho; limites dos trechos em C6 e C7).
    comparação   guia 'FE Fuels' (D7:D20): outra série de fatores, que não alimenta fórmula.
    parâmetros   o que a planilha tem fixo em fórmula e o aplicativo trata como parâmetro.

Blocos:
    IU1  energéticos -> P41_VehicleFuel
    IU2  curvas -> P42_DailyDistanceCurve
    IU3  comparação -> P75_FuelFactorReference
    IU4  parâmetros novos -> data/csv/fase_a/P30_ControlParam.uso.csv
    IU5  gravação dos CSV (data/csv/fase_b)

Uso:
    python tools/import_use_phase.py [caminho/para/LCA_LV_i3ET_20261119.xlsx]
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import fase_a_common as fa  # noqa: E402

OUT_B = os.path.join(fa.REPO, "data", "csv", "fase_b")
OUT_A = fa.CSV_DIR
SRC = "LCA_LV_i3ET_20261119.xlsx"

# --------------------------------------------------------------------------
# BLOCO IU1 -- energéticos do veículo
#   (IDVF, nome, ordem, tipo, papel, unidade, MJ, GEE, razão GEE, base da razão,
#    fóssil, bio, teor, família do motor, rótulo do cenário, células)
#   O anidro tem o fator do hidratado × 0,985 (Control Panel P100 = P98 × 0,985): a razão
#   vira o parâmetro F100R. As misturas não têm parâmetro próprio de MJ nem de GEE: saem
#   dos componentes (M4 linhas 14, 15, 23, 24, 32, 33).
# --------------------------------------------------------------------------
P41_COLS = ["IDVF", "DsVF", "SeqVF", "Kind", "Role", "UnitVF", "MJIDCP", "GHGIDCP",
            "GHGRatioIDCP", "GHGBaseIDVF", "FossilIDVF", "BioIDVF", "ShareIDCP", "EngineFamily",
            "ScenarioLabel", "SourceCells", "NotesVF"]
FUELS = [
    ("ELEC", "Grid electricity", 1, "Electricity", "Single", "kWh", "F97", "X79", None, None,
     None, None, None, None, None, "M4 P4, P6, P7; Control Panel P96, P97, Z79", ""),
    ("E100", "Hydrated ethanol E100", 2, "Liquid", "Single", "L", "F99", "X80", None, None,
     None, None, None, "GE", "Ethanol E100", "M4 P8:P10; Control Panel P98, P99, Z80", ""),
    ("ETHA", "Anhydrous ethanol", 3, "Liquid", "Component", "L", "F101", None, "F100R", "E100",
     None, None, None, None, None, "M4 P11:P13; Control Panel P100, P101",
     "Fator = fator do E100 x F100R (Control Panel P100 = P98 x 0,985)"),
    ("GASA", "Gasoline A", 5, "Liquid", "Single", "L", "F110", "F109", None, None,
     None, None, None, "GE", "Gasoline A", "M4 P17:P19; Control Panel P109, P110",
     "Cenario da planilha (M4 linhas 115 a 124); nao e opcao de X19"),
    ("GASC", "Gasoline C (anhydrous ethanol blend)", 4, "Liquid", "Blend", "L", None, None,
     None, None, "GASA", "ETHA", "X20", "GE", "Gasoline E30", "M4 P14:P16, H14",
     "Teor de anidro em volume (X20)"),
    ("B100", "Biodiesel B100", 6, "Liquid", "Component", "L", "F115", "F114", None, None,
     None, None, None, None, None, "M4 P20:P22; Control Panel P114, P115", ""),
    ("DSLA", "Diesel A", 7, "Liquid", "Component", "L", "F113", "F112", None, None,
     None, None, None, None, None, "M4 P26:P28; Control Panel P112, P113", ""),
    ("DSLB", "Diesel B (biodiesel blend)", 8, "Liquid", "Blend", "L", None, None, None, None,
     "DSLA", "B100", "X21", "Diesel", "Diesel B15", "M4 P23:P25, H23",
     "Teor de biodiesel em volume (X21)"),
    ("CBM", "Compressed biomethane (CBM)", 9, "Gas", "Component", "Nm3", "F105", "X81", None,
     None, None, None, None, None, None, "M4 P29:P31; Control Panel P104, P105, Z81", ""),
    ("CNG", "Compressed natural gas (CNG)", 10, "Gas", "Component", "Nm3", "F103", "F102", None,
     None, None, None, None, None, None, "M4 P35:P37; Control Panel P102, P103", ""),
    ("VMB", "Vehicular methane blend (VMB)", 11, "Gas", "Blend", "Nm3", None, None, None, None,
     "CNG", "CBM", "X22", "GE", "Gas VMB B0", "M4 P32:P34, H32",
     "Teor de biometano em volume (X22)"),
]


def p41() -> list[dict]:
    return [dict(zip(P41_COLS, f)) for f in FUELS]


# --------------------------------------------------------------------------
# BLOCO IU2 -- curvas de distância diária (linhas 'CDF' de AH6:AT23)
# --------------------------------------------------------------------------
P42_COLS = ["IDProfile", "Segment", "UpperKm", "CoefA", "CoefB", "CoefC", "CoefK", "DsProfile",
            "Reference"]
PROFILES = {"SAE_J2841_EPA_USA": ("SAE J2841 (USA)", "SAE J2841; US EPA"),
            "NBR_16567": ("NBR 16567 (Brazil)", "ABNT NBR 16567"),
            "WLTC_EU": ("WLTC (EU)", "WLTP; EU")}


def p42(wb) -> list[dict]:
    g = wb.grid("14 UPP_Daily Driving Profile")
    limites = [g[(6, 3)], g[(7, 3)], None]          # C6 = 85, C7 = 200
    linhas = []
    for r in range(6, 27):
        chave = g.get((r, 34)) or ""                 # AH
        if not chave or chave.startswith("_") or g.get((r, 37)) != "CDF":
            continue
        perfil, _, seg = chave.rpartition("_")
        if perfil not in PROFILES:
            continue
        n = {"I": 1, "II": 2, "III": 3}[seg]
        ds, ref = PROFILES[perfil]
        linhas.append(dict(IDProfile=perfil, Segment=n, UpperKm=limites[n - 1],
                           CoefA=float(g[(r, 38)]), CoefB=float(g[(r, 39)]),
                           CoefC=float(g[(r, 40)]), CoefK=float(g[(r, 41)]), DsProfile=ds,
                           Reference=f"i3ET {SRC}, '14 UPP_Daily Driving Profile' AL{r}:AO{r}; "
                                     f"{ref}"))
    return linhas


# --------------------------------------------------------------------------
# BLOCO IU3 -- série de comparação 'FE Fuels' (não alimenta fórmula na planilha)
# --------------------------------------------------------------------------
P75_COLS = ["IDVF", "RefSet", "MJPerUnit", "GHGPerMJ", "SourceRef"]


def p75(wb) -> list[dict]:
    g = wb.grid("FE Fuels")
    pares = [("ELEC", g[(5, 4)], g[(7, 4)], "D5, D7"), ("E100", g[(9, 4)], g[(10, 4)], "D9, D10"),
             ("ETHA", g[(12, 4)], g[(13, 4)], "D12, D13"),
             ("GASC", g[(15, 4)], g[(16, 4)], "D15, D16"),
             ("GASA", g[(18, 4)], g[(19, 4)], "D18, D19")]
    return [dict(IDVF=i, RefSet="FE_FUELS", MJPerUnit=float(mj), GHGPerMJ=float(gm),
                 SourceRef=f"i3ET {SRC}, 'FE Fuels' {c}") for i, mj, gm, c in pares]


# --------------------------------------------------------------------------
# BLOCO IU4 -- parâmetros novos (P30)
# --------------------------------------------------------------------------
P30_COLS = ["IDCP", "Cell", "Section", "Level", "DsCP", "utCP", "IsCalculated", "DefaultValue",
            "DefaultText", "BasicValue", "BasicCell", "MinValue", "MostFrequent", "MaxValue",
            "Distribution", "StdDev", "Reference", "UsedByModule"]
NEW_PARAMS = [
    # IDCP, seção, célula, nível, nome, unidade, valor, texto, referência
    ("F100R", "FEF", "Control Panel P100", "E", "Anhydrous / hydrated ethanol WTW intensity ratio", "-",
     0.985, None, "Control Panel P100 = P98 x 0,985 (constante na formula)"),
    ("UF_METHOD", "UPP", "Aplicativo (B4)", "E",
     "Utility factor method (Calculated from the daily distance profile, or Entered = UF_ENTERED)",
     "Calculated, Entered", None, "Calculated",
     "Decisao do autor de 06/12/2026 (B4, D3): calculado pela curva, com opcao de informar"),
    ("UF_ENTERED", "UPP", "Aplicativo (B4)", "E",
     "Utility factor entered by the user (used with UF_METHOD = Entered)", "%",
     0.7418159050858829, None,
     "Control Panel Z30 (valor calculado gravado); X30 e calculado e nao aceita valor do "
     "usuario, por isso o UF informado tem parametro proprio"),
    ("LPS_METHOD", "PET", "Aplicativo (B4)", "E",
     "HEV and PHEV engine efficiency (FromLPS = ICEV x LPS factors, or Separate values)",
     "FromLPS, Separate", None, "FromLPS",
     "Control Panel Z37 = Z35 x Z36 e Z39 = Z37 x Z38 (idem Z42, Z44, Z47, Z49); decisao "
     "do autor de 06/12/2026 (B4, D7)"),
    ("DDP_MAXKM", "UPP", "14 UPP I6:I705", "E", "Daily distance profile: largest daily trip (km)",
     "km", 700.0, None, "14 UPP_Daily Driving Profile, I6:I705 (1 a 700 km)"),
]


def new_params() -> list[dict]:
    return [dict(IDCP=i, Cell=c, Section=sec, Level=lv, DsCP=ds, utCP=un, IsCalculated=0,
                 DefaultValue=val, DefaultText=txt, Reference=f"i3ET {SRC}, {ref}",
                 UsedByModule="M4")
            for i, sec, c, lv, ds, un, val, txt, ref in NEW_PARAMS]


# --------------------------------------------------------------------------
# BLOCO IU5 -- gravação
# --------------------------------------------------------------------------
def write(pasta: str, tabela: str, cols: list[str], linhas: list[dict]) -> None:
    antes = fa.CSV_DIR
    fa.CSV_DIR = pasta
    try:
        fa.write_csv(tabela, cols, linhas)
    finally:
        fa.CSV_DIR = antes


def main(argv: list[str]) -> int:
    wb = fa.open_workbook(argv)
    write(OUT_B, "P41_VehicleFuel", P41_COLS, p41())
    write(OUT_B, "P42_DailyDistanceCurve", P42_COLS, p42(wb))
    write(OUT_B, "P75_FuelFactorReference", P75_COLS, p75(wb))
    write(OUT_A, "P30_ControlParam.uso", P30_COLS, new_params())
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
