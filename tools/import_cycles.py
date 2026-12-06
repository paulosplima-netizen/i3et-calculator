"""Fixtures do B3 (M3, energia e dimensionamento): ciclos, normas, motorizações e parâmetros.

Fase B, bloco B3 (docs/15-dicionario-de-dados-b3.md). A planilha não é alterada.

Fontes:
    ciclos      guias 'EID-ICEV_<ciclo>' (colunas C, D e E a partir da linha 52): é a série
                que o M3 usa no cálculo segundo a segundo. A velocidade vem das guias de
                ciclo ('NBR 6601 Urban' etc.); a aceleração é a coluna E, gravada como está,
                para a paridade ser exata (docs/15, §3).
    normas      composição e pesos das guias '<motorização>_Test Cycles' (E2:H2, que leem
                'M3 Energy Module'!E47 e E48).
    sistemas    regras por motorização tiradas do 'M4 GHG CTG Module' (linhas 50 a 90 e 159
                a 161) e do 'M3 Energy Module' (linhas 5 a 14), escritas à mão aqui a partir
                da leitura das fórmulas (EspecificacaoB3, §2.4).
    parâmetros  valores digitados no M3, no M4 e no Control Panel que não estavam em P30
                (decisão do autor de 06/12/2026: todo fator do M3 é parâmetro escolhido).

Blocos:
    IC1  ciclos -> P37_TestCycle, P38_TestCyclePoint
    IC2  normas -> P39_TestNorm
    IC3  motorizações -> P40_PowertrainSystem
    IC4  parâmetros novos -> data/csv/fase_a/P30_ControlParam.energia.csv
    IC5  gravação dos CSV (data/csv/fase_b)

Uso:
    python tools/import_cycles.py [caminho/para/LCA_LV_i3ET_20261119.xlsx]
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
# BLOCO IC1 -- ciclos
#   (IDTC, nome, tipo, guia de cálculo da planilha, guia de origem da velocidade, referência)
# --------------------------------------------------------------------------
CYCLES = [
    ("NBR6601", "NBR 6601 (urban)", "Urban", "EID-ICEV_NBR 6601", "NBR 6601 Urban",
     "ABNT NBR 6601:2001; FTP-75 speed trace"),
    ("NBR7024", "NBR 7024 (road)", "Road", "EID-ICEV_NBR 7024", "NBR 7024 Road",
     "ABNT NBR 7024; HWFET speed trace"),
    ("FTP75", "FTP-75 (EPA urban)", "Urban", "EID-ICEV_FTP-75", "FTP-75",
     "US EPA, 40 CFR Part 86"),
    ("HWFET", "HWFET (EPA highway)", "Road", "EID-ICEV_HWFET", "HWFET",
     "US EPA, 40 CFR Part 600"),
    ("NEDC", "NEDC (ECE 15 x 4 + EUDC)", "Combined", "EID-ICEV_NEDC", "NEDC",
     "UNECE R83 / R101"),
    ("WLTC3B", "WLTC Class 3b", "Combined", "EID-ICEV_WLTC Class 3b", "WLTC Class 3b",
     "UNECE GTR No. 15"),
]


def read_cycle(wb, sheet: str) -> list[tuple[int, float, float]]:
    """(segundo, velocidade km/h, aceleração m/s²) da guia de cálculo, linha 52 em diante."""
    g = wb.grid(sheet)
    pontos, linha = [], 52
    while (linha, 3) in g and g[(linha, 3)] not in (None, ""):
        seg = int(g[(linha, 3)])
        v = g.get((linha, 4)) or 0.0
        a = g.get((linha, 5)) or 0.0
        pontos.append((seg, float(v), float(a)))
        linha += 1
    return pontos


def cycles(wb) -> tuple[list[dict], list[dict]]:
    p37, p38 = [], []
    for idtc, nome, tipo, guia, origem, ref in CYCLES:
        pts = read_cycle(wb, guia)
        dist = sum(v / 3.6 + a / 2 for _, v, a in pts) / 1000
        g = wb.grid(guia)
        p37.append(dict(IDTC=idtc, DsTC=nome, Kind=tipo, DurationS=len(pts), DistanceKm=dist,
                        SourceSheet=guia, SourceRange=f"C52:E{51 + len(pts)}",
                        SpeedSource=origem, Reference=ref,
                        NotesTC=f"Distancia na planilha (C13): {g.get((13, 3))} km"))
        p38 += [dict(IDTC=idtc, Second=s, SpeedKmh=v, AccelMs2=a) for s, v, a in pts]
    return p37, p38


# --------------------------------------------------------------------------
# BLOCO IC2 -- normas (guias '* Test Cycles', E2:H2; M3 E47/E48)
# --------------------------------------------------------------------------
def norms(wb) -> list[dict]:
    g = wb.grid("EID-ICEV_Test Cycles")
    w_nbr, w_epa = float(g[(2, 5)]), float(g[(2, 7)])
    return [
        dict(IDTN="NBR", IDTC="NBR6601", Weight=w_nbr, WeightIDCP="M3E47", SeqTN=1,
             DsTN="NBR (urban + road)"),
        dict(IDTN="NBR", IDTC="NBR7024", Weight=1 - w_nbr, WeightIDCP="M3E47", SeqTN=2,
             DsTN="NBR (urban + road)"),
        dict(IDTN="EPA", IDTC="FTP75", Weight=w_epa, WeightIDCP="M3E48", SeqTN=1,
             DsTN="EPA (FTP-75 + HWFET)"),
        dict(IDTN="EPA", IDTC="HWFET", Weight=1 - w_epa, WeightIDCP="M3E48", SeqTN=2,
             DsTN="EPA (FTP-75 + HWFET)"),
        dict(IDTN="NEDC", IDTC="NEDC", Weight=1.0, WeightIDCP=None, SeqTN=1, DsTN="NEDC"),
        dict(IDTN="WLTC", IDTC="WLTC3B", Weight=1.0, WeightIDCP=None, SeqTN=1,
             DsTN="WLTC Class 3b"),
    ]


# --------------------------------------------------------------------------
# BLOCO IC3 -- motorizações (estrutura; os valores ficam em P30)
#   Lidas das fórmulas do M4 (colunas U a Z) e do M3 (linhas 5 a 14). Os códigos são os
#   de P30 (bloco X:Z do Control Panel, que o bloco F:P repete; e os novos de IC4).
# --------------------------------------------------------------------------
P40_COLS = ["IDVPT", "SeqPS", "PathKind", "EngineEffRule", "TransmissionIDCP", "MotorEffIDCP",
            "RangeExtenderIDCP", "PlugIDCP", "RTEIDCP", "PowerElecIDCP", "GeneratorIDCP",
            "RBUsageIDCP", "UFIDCP", "IdleSavingIDCP", "AuxIDCP", "RBInEID", "RBInPD",
            "ICEPowerRule", "EEPowerRule", "GenPowerRule", "EEShareIDCP", "BatteryRule",
            "BatteryRangeIDCP", "BatteryUsableIDCP", "BatteryKWhIDCP", "TankVolumeIDCP",
            "SourceCells", "NotesPS"]

P40 = [
    dict(IDVPT="ICEV", TankVolumeIDCP="M4U75",
         SeqPS=1, PathKind="Combustion", EngineEffRule="ICEV",
         TransmissionIDCP="X50", IdleSavingIDCP="F84", AuxIDCP="X64", RBInEID=0, RBInPD=0,
         ICEPowerRule="Reference", EEPowerRule="None", GenPowerRule="None", BatteryRule="None",
         SourceCells="M4 U52:U87; M3 F5:F14, AD5:AD14",
         NotesPS="eta = eta_ICE (M4 U60); energia = EI/eta + marcha lenta + auxiliares (U83)"),
    dict(IDVPT="HEV", TankVolumeIDCP="M4V75",
         SeqPS=2, PathKind="Combustion", EngineEffRule="HEV",
         TransmissionIDCP="X50", RBUsageIDCP="X63", MotorEffIDCP="X61", RTEIDCP="X59",
         PowerElecIDCP="X60", GeneratorIDCP="X52", IdleSavingIDCP="F85", AuxIDCP="X64",
         RBInEID=1, RBInPD=1, ICEPowerRule="Scaled", EEPowerRule="ShareOfICE",
         GenPowerRule="EqualsEE", EEShareIDCP="M4P42", BatteryRule="Parameter",
         BatteryKWhIDCP="M4W73", SourceCells="M4 V52:V87, V71:V74; M3 J5:J14, AH5:AH14",
         NotesPS="eta = eta_ICE_HEV (V60); EE = ICE x M4P42 (V72); gerador = EE (V74)"),
    dict(IDVPT="SHEV", TankVolumeIDCP="M4W75",
         SeqPS=3, PathKind="Series", EngineEffRule=None,
         TransmissionIDCP="X62", MotorEffIDCP="X61", RangeExtenderIDCP="X51", RTEIDCP="X59",
         PowerElecIDCP="X60", GeneratorIDCP="X52", RBUsageIDCP="X63", IdleSavingIDCP="F86",
         AuxIDCP="X64", RBInEID=1, RBInPD=1, ICEPowerRule="FromTraction",
         EEPowerRule="Scaled", GenPowerRule="EqualsICE", BatteryRule="Parameter",
         BatteryKWhIDCP="M4W73", SourceCells="M4 W52:W87, W71:W74; M3 N5:N14, AL5:AL14",
         NotesPS="eta = motor x range extender x RTE x eletronica x gerador (W60); "
                 "ICE = EE/(motor x RTE x eletronica x gerador) (W71); gerador = ICE (W74)"),
    dict(IDVPT="PHEV", TankVolumeIDCP="M4X75",
         SeqPS=4, PathKind="PlugInParallel", EngineEffRule="PHEV",
         TransmissionIDCP="X50", MotorEffIDCP="X61", PlugIDCP="X58", RTEIDCP="X59",
         PowerElecIDCP="X60", GeneratorIDCP="X52", RBUsageIDCP="X63", UFIDCP="X30",
         IdleSavingIDCP="F86", AuxIDCP="X65", RBInEID=1, RBInPD=1, ICEPowerRule="Scaled",
         EEPowerRule="Scaled", GenPowerRule="None", BatteryRule="Range",
         BatteryRangeIDCP="X24", BatteryUsableIDCP="X54",
         SourceCells="M4 X52:X90, X159:X161; M3 R5:R14, AP5:AP14",
         NotesPS="eta = UF x (plug x motor x RTE x eletronica) + (1-UF) x eta_ICE (X60); "
                 "ICE = EE = P x folga (X71, X72)"),
    dict(IDVPT="SPHEV", TankVolumeIDCP="M4Y75",
         SeqPS=5, PathKind="PlugInSeries", EngineEffRule=None,
         TransmissionIDCP="X62", MotorEffIDCP="X61", RangeExtenderIDCP="X51", PlugIDCP="X58",
         RTEIDCP="X59", PowerElecIDCP="X60", GeneratorIDCP="X52", RBUsageIDCP="X63",
         UFIDCP="X30", IdleSavingIDCP="F86", AuxIDCP="X65", RBInEID=1, RBInPD=1,
         ICEPowerRule="FromTraction", EEPowerRule="Scaled", GenPowerRule="EqualsICE",
         BatteryRule="Range", BatteryRangeIDCP="X24", BatteryUsableIDCP="X54",
         SourceCells="M4 Y52:Y90, Y159:Y161; M3 V5:V14, AT5:AT14",
         NotesPS="eta = UF x caminho eletrico + (1-UF) x caminho serie (Y60); modo 'eco' "
                 "da planilha (N2, Y71) nao reproduzido (B3-DIV-05)"),
    dict(IDVPT="BEV", SeqPS=6, PathKind="Electric", EngineEffRule=None,
         TransmissionIDCP="X62", MotorEffIDCP="X61", PlugIDCP="X58", RTEIDCP="X59",
         PowerElecIDCP="X60", GeneratorIDCP="X52", RBUsageIDCP="X63", AuxIDCP="X65",
         RBInEID=1, RBInPD=1, ICEPowerRule="None", EEPowerRule="Scaled", GenPowerRule="None",
         BatteryRule="Range", BatteryRangeIDCP="X23", BatteryUsableIDCP="X53",
         SourceCells="M4 Z50:Z90, Z159:Z161; M3 Z5:Z14, AX5:AX14",
         NotesPS="eta = plug x motor x RTE x eletronica (Z60)"),
]

# --------------------------------------------------------------------------
# BLOCO IC4 -- parâmetros digitados fora do bloco X:Z do Control Panel
#   (IDCP, célula, seção, nível, nome, unidade, valor, mín, moda, máx, módulo)
# --------------------------------------------------------------------------
P30_COLS = ["IDCP", "Cell", "Section", "Level", "DsCP", "utCP", "IsCalculated",
            "DefaultValue", "DefaultText", "BasicValue", "BasicCell", "MinValue",
            "MostFrequent", "MaxValue", "Distribution", "StdDev", "Reference", "UsedByModule"]
NEW_PARAMS = [
    ("M4W73", "M4!W73", "PET", "E", "HEV and SHEV Energy Battery (not sized by range)", "kWh",
     "M4 W73 (digitado; V73 = W73). Decisao do autor de 06/12/2026: parametro escolhido"),
    ("M4P42", "M4!P42", "PET", "E", "HEV electric motor power / ICE power", "-",
     "M4 P42 (digitado; V72 = V71 x P42)"),
    ("M4P67", "M4!P67", "PET", "X", "Idle fuel energy per engine displacement", "MJ/(h.liter)",
     "M4 P67 (digitado; linha 67, energia em marcha lenta)"),
    ("M4P78", "M4!P78", "PET", "E",
     "Test load added to vehicle mass (NBR 6601 / FTP-75: 300 lb), same for all powertrains",
     "kg", "M4 P78 (digitado; nota R78: a NBR 6601 (FTP-75) soma 300 lb (136 kg) a todas as "
     "motorizacoes; forma Standard da massa adicional)"),
    ("M4P160", "M4!P160", "PET", "X",
     "Series hybrid (SHEV) auxiliary systems as a share of the conventional vehicle's", "-",
     "M4 P160 (digitado; W160 = P160 x V160)"),
    ("M4U75", "M4!U75", "PET", "E", "Fuel tank volume: ICEV", "liters",
     "M4 U75 (digitado: capacidade media brasileira do tanque; forma Separate)"),
    ("M4V75", "M4!V75", "PET", "E", "Fuel tank volume: HEV", "liters", "M4 V75 (= U75)"),
    ("M4W75", "M4!W75", "PET", "E", "Fuel tank volume: SHEV", "liters", "M4 W75 (= U75)"),
    ("M4X75", "M4!X75", "PET", "E", "Fuel tank volume: PHEV", "liters", "M4 X75 (= U75)"),
    ("M4Y75", "M4!Y75", "PET", "E", "Fuel tank volume: SPHEV", "liters", "M4 Y75 (= U75)"),
    ("M3E47", "M3!E47", "UPP", "E", "NBR combined cycle: urban share (NBR 6601)", "%",
     "M3 E47 (digitado; NBR 7024 = 1 - E47)"),
    ("M3E48", "M3!E48", "UPP", "E", "EPA combined cycle: urban share (FTP-75)", "%",
     "M3 E48 (digitado; HWFET = 1 - E48)"),
    ("CPV35", "Control Panel!V35", "PET", "X",
     "Engine displacement threshold: compact (GE Compact) below, regular (GE) at or above",
     "liters", "Control Panel V35 (lido por Monte Carlo Model AS1 e AS8:AS10)"),
]


#: Parametros do aplicativo sem celula na planilha (forma Separate da massa adicional;
#: decisao do autor de 06/12/2026). (IDCP, nivel, nome, unidade, valor, texto, referencia)
APP_PARAMS = [
    ("AM_METHOD", "E", "Additional operating mass method: Standard (test load M4P78, same for "
     "all powertrains) or Separate (driver + fuel of each powertrain)", "Standard Separate",
     None, "Standard", "Decisao do autor de 06/12/2026: padrao Standard (paridade com a "
     "planilha e com o ensaio da NBR 6601)"),
    ("AM_DRIVER", "E", "Driver mass (Separate method)", "kg", 75.0, None,
     "Regulamento (UE) 2017/1151, massa em ordem de marcha: condutor de 75 kg; decisao do "
     "autor de 06/12/2026 (valor unico para todas as motorizacoes)"),
    ("AM_FUELFILL", "E", "Fuel tank fill fraction (Separate method)", "%", 0.9, None,
     "Regulamento (UE) 2017/1151: tanque com pelo menos 90% da capacidade. Provisorio, a "
     "confirmar pelo autor"),
    ("AM_DENS_E100", "X", "Fuel density: Ethanol E100 (hydrated)", "kg/liter", 0.809, None,
     "ANP, Resolucao 907/2022 (etanol hidratado, 805,2 a 811,2 kg/m3 a 20 C). Provisorio, a "
     "confirmar pelo autor"),
    ("AM_DENS_E30", "X", "Fuel density: Gasoline E30", "kg/liter", 0.754, None,
     "Valor tipico da gasolina C brasileira. Provisorio, a confirmar pelo autor"),
    ("AM_DENS_B15", "X", "Fuel density: Diesel B15", "kg/liter", 0.84, None,
     "ANP, Resolucao 968/2024 (diesel S10, 815 a 850 kg/m3). Provisorio, a confirmar pelo autor"),
    ("AM_DENS_GAS", "X", "Fuel density: Gas VMB B0 (per tank unit)", "kg/Nm3", 0.74, None,
     "Gas natural veicular, valor tipico. O tanque de gas e em Nm3, nao em litros. Provisorio, "
     "a confirmar pelo autor"),
]


def new_params(wb) -> list[dict]:
    m4, m3, cp = wb.grid("M4 GHG CTG Module"), wb.grid("M3 Energy Module"), \
        wb.grid("i3ET Control Panel")
    valor = {"M4W73": m4[(73, 23)], "M4P42": m4[(42, 16)], "M4P67": m4[(67, 16)],
             "M4P78": m4[(78, 16)], "M3E47": m3[(47, 5)], "M3E48": m3[(48, 5)],
             "CPV35": cp[(35, 22)], "M4P160": m4[(160, 16)]}
    for col, n in (("U", 21), ("V", 22), ("W", 23), ("X", 24), ("Y", 25)):
        valor[f"M4{col}75"] = m4[(75, n)]
    modulo = {"M3E47": "M3", "M3E48": "M3"}
    linhas = []
    for idcp, cell, sec, lev, ds, un, ref in NEW_PARAMS:
        linhas.append(dict(IDCP=idcp, Cell=cell, Section=sec, Level=lev, DsCP=ds, utCP=un,
                           IsCalculated=0, DefaultValue=float(valor[idcp]),
                           Reference=f"i3ET {SRC}, {ref}",
                           UsedByModule=modulo.get(idcp, "M3")))
    for idcp, lev, ds, un, val, txt, ref in APP_PARAMS:
        linhas.append(dict(IDCP=idcp, Cell="Aplicativo (B3)", Section="PET", Level=lev,
                           DsCP=ds, utCP=un, IsCalculated=0, DefaultValue=val,
                           DefaultText=txt, Reference=ref, UsedByModule="M3"))
    return linhas


# --------------------------------------------------------------------------
# BLOCO IC5 -- gravação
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
    p37, p38 = cycles(wb)
    write(OUT_B, "P37_TestCycle", ["IDTC", "DsTC", "Kind", "DurationS", "DistanceKm",
                                   "SourceSheet", "SourceRange", "SpeedSource", "Reference",
                                   "NotesTC"], p37)
    write(OUT_B, "P38_TestCyclePoint", ["IDTC", "Second", "SpeedKmh", "AccelMs2"], p38)
    write(OUT_B, "P39_TestNorm", ["IDTN", "IDTC", "SeqTN", "Weight", "WeightIDCP", "DsTN"],
          norms(wb))
    write(OUT_B, "P40_PowertrainSystem", P40_COLS, P40)
    write(OUT_A, "P30_ControlParam.energia", P30_COLS, new_params(wb))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
