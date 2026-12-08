"""Relational schema of the i3ET Calculator.

This module is the normative definition of the database. It mirrors chapter 10
of Documento 2 (Dicionário de Dados e Modelo Relacional).

Naming: table and column names follow the i3ET and GREET conventions and are
kept in English, even though the project documentation is in Portuguese.

Layers
------
P*  parameters, read-only reference base
D*  scenario data, owned by the user's project file
C*  calculated tables, rebuilt on every run
M*  run metadata and validation log

Schema 0.10 (Fase A) is appended at the end of the module, in blocks S5 to S8.
"""

from __future__ import annotations

import sqlite3

# --------------------------------------------------------------------------
# Parameters (P) — reference base, read-only
# --------------------------------------------------------------------------
DDL_PARAMS = """
CREATE TABLE P01_DataDictionary (
  IDTable                  TEXT    NOT NULL,
  ColumnName               TEXT    NOT NULL,
  ColumnOrder              INTEGER NOT NULL,
  SQLType                  TEXT    NOT NULL CHECK (SQLType IN ('INTEGER','REAL','TEXT','DATE')),
  KeyRole                  TEXT    NOT NULL CHECK (KeyRole IN ('PK','FK','-')),
  FKTarget                 TEXT,
  Unit                     TEXT,
  ParamClass               TEXT    NOT NULL,
  Required                 INTEGER NOT NULL CHECK (Required IN (0,1)),
  Domain                   TEXT,
  DsColumnName             TEXT,
  ColumnCalculationFormula TEXT,
  TableName                TEXT    NOT NULL,
  PRIMARY KEY (IDTable, ColumnName)
);

CREATE TABLE P02_VehicleSubgroup (
  IDSG INTEGER PRIMARY KEY,
  DsSG TEXT NOT NULL
);

CREATE TABLE P03_GenericGroup (
  IDG INTEGER PRIMARY KEY,
  DsG TEXT NOT NULL
);

CREATE TABLE P04_GreetGroup (
  IDGG      TEXT PRIMARY KEY,
  DsGG      TEXT NOT NULL,
  IsBattery INTEGER NOT NULL DEFAULT 0 CHECK (IsBattery IN (0,1))
);

CREATE TABLE P05_MassParamVersion (
  IDMPV     INTEGER PRIMARY KEY,
  DsMPV     TEXT NOT NULL,
  DateIDMPV DATE NOT NULL,
  SourceMPV TEXT
);

CREATE TABLE P07_VehicleParam (
  IDVP       INTEGER PRIMARY KEY,
  DsVP       TEXT NOT NULL,
  utVP       TEXT,
  ParamClass TEXT NOT NULL CHECK (ParamClass IN ('Exo','End','Res')),
  GCEquation TEXT,
  AppliesTo  TEXT
);

CREATE TABLE P06_MassEstimationParam (
  IDMPV     INTEGER NOT NULL REFERENCES P05_MassParamVersion(IDMPV),
  IDSG      INTEGER NOT NULL REFERENCES P02_VehicleSubgroup(IDSG),
  Beta      REAL NOT NULL CHECK (Beta >= 0),
  GCR       REAL NOT NULL CHECK (GCR  >  0),
  utGCR     TEXT,
  MR        REAL NOT NULL CHECK (MR   >= 0),
  fLM       REAL NOT NULL DEFAULT 1.0 CHECK (fLM > 0),
  Reference TEXT,
  PRIMARY KEY (IDMPV, IDSG)
);

CREATE TABLE P08_SubgroupCorrelation (
  IDSG        INTEGER PRIMARY KEY REFERENCES P02_VehicleSubgroup(IDSG),
  IDVP        INTEGER NOT NULL REFERENCES P07_VehicleParam(IDVP),
  IDG         INTEGER NOT NULL REFERENCES P03_GenericGroup(IDG),
  IDGG        TEXT    NOT NULL REFERENCES P04_GreetGroup(IDGG),
  ExcludedVPT TEXT
);

CREATE TABLE P09_Material (
  IDM          TEXT PRIMARY KEY,
  DsM          TEXT NOT NULL,
  Mspec        TEXT,
  EFBasis      TEXT NOT NULL DEFAULT 'mass' CHECK (EFBasis IN ('mass','energy','vehicle')),
  EFBasisParam INTEGER REFERENCES P07_VehicleParam(IDVP),
  IsProcess    INTEGER NOT NULL DEFAULT 0 CHECK (IsProcess IN (0,1)),
  ShareRole    TEXT NOT NULL DEFAULT 'material'
               CHECK (ShareRole IN ('material','process','breakdown'))
);

CREATE TABLE P10_EFVersion (
  IDEFV      TEXT PRIMARY KEY,
  DsEFV      TEXT NOT NULL,
  DateIDEFV  DATE NOT NULL,
  GWPSet     TEXT NOT NULL DEFAULT 'AR6-100',
  SourceEFV  TEXT NOT NULL,
  LicenseEFV TEXT
);

CREATE TABLE P11_EmissionFactor (
  IDM     TEXT NOT NULL REFERENCES P09_Material(IDM),
  IDEFV   TEXT NOT NULL REFERENCES P10_EFVersion(IDEFV),
  -- EF is nullable on purpose: NULL means "no factor published for this
  -- material in this version" (the source shows 'ND'), which is NOT the same
  -- as zero emissions. The calculation contributes 0 for it but counts the
  -- mass in C14.MassNoFactor, so a result never presents missing data as if
  -- it were good news. See Documento 1, secao 16.5.
  EF      REAL CHECK (EF IS NULL OR EF >= 0),
  EFnotes TEXT NOT NULL,
  PRIMARY KEY (IDM, IDEFV)
);

CREATE TABLE P12_Powertrain (
  IDVPT TEXT PRIMARY KEY,
  DsVPT TEXT NOT NULL
);

CREATE TABLE P13_DesignType (
  IDVDT TEXT PRIMARY KEY,
  DsVDT TEXT NOT NULL
);

CREATE TABLE P14_VehicleSize (
  IDVS TEXT PRIMARY KEY,
  DsVS TEXT NOT NULL
);

CREATE TABLE P15_VehicleMaterialRecipe (
  IDVMR TEXT PRIMARY KEY,
  IDVPT TEXT NOT NULL REFERENCES P12_Powertrain(IDVPT),
  IDVDT TEXT REFERENCES P13_DesignType(IDVDT),
  IDVS  TEXT REFERENCES P14_VehicleSize(IDVS),
  DsVMR TEXT
);

CREATE TABLE P16_MaterialShare (
  IDVMR    TEXT NOT NULL REFERENCES P15_VehicleMaterialRecipe(IDVMR),
  IDGG     TEXT NOT NULL REFERENCES P04_GreetGroup(IDGG),
  IDM      TEXT NOT NULL REFERENCES P09_Material(IDM),
  -- Only rows whose material has ShareRole = 'material' are mass fractions
  -- that must add up to 1 (invariant I1, checked in validate.py). Rows for
  -- process pseudo-materials carry a conversion coefficient instead, so the
  -- column constraint here is only non-negativity.
  MshareGG REAL NOT NULL CHECK (MshareGG >= 0),
  PRIMARY KEY (IDVMR, IDGG, IDM)
);

CREATE TABLE P17_BatteryType (
  IDBTy TEXT PRIMARY KEY,
  DsBTy TEXT NOT NULL
);

CREATE TABLE P18_BatteryTechnology (
  IDBTe TEXT PRIMARY KEY,
  IDBTy TEXT NOT NULL REFERENCES P17_BatteryType(IDBTy),
  DsBTe TEXT
);

CREATE TABLE P19_BatteryModel (
  IDBMd                    TEXT PRIMARY KEY,
  IDEFV                    TEXT REFERENCES P10_EFVersion(IDEFV),
  IDVPT                    TEXT REFERENCES P12_Powertrain(IDVPT),
  IDBTe                    TEXT REFERENCES P18_BatteryTechnology(IDBTe),
  -- These are nullable because a battery model is dimensioned either by
  -- energy (BEV, PHEV: RefEnergy set, RefPower absent) or by power (HEV: the
  -- reverse). NULL means "does not apply to this chemistry", which the mass
  -- rule of Documento 1 secao 7.3 reads as the 'ND' of the source.
  RefRange                 REAL CHECK (RefRange    IS NULL OR RefRange    >= 0),
  RefEnergy                REAL CHECK (RefEnergy   IS NULL OR RefEnergy   >= 0),
  RefPower                 REAL CHECK (RefPower    IS NULL OR RefPower    >= 0),
  RefWeight                REAL CHECK (RefWeight   IS NULL OR RefWeight   >= 0),
  RefGHGIDBMd              REAL CHECK (RefGHGIDBMd IS NULL OR RefGHGIDBMd >= 0),
  EnergyDensity            REAL,
  PowerDensity             REAL,
  GravimetricEnergyDensity REAL,
  GravimetricPowerDensity  REAL,
  GravimetricGHGDensity    REAL,
  EnergyGHGDensity         REAL,
  -- How this battery's emissions are obtained. The i3ET decides by the prefix
  -- of the identifier ("PB..."); here the choice is explicit and follows what
  -- the data actually supports: 'composition' sums the materials of P20,
  -- 'gravimetric' multiplies the battery mass by GravimetricGHGDensity,
  -- 'none' is the row for vehicles without a traction battery.
  GHGMethod                TEXT NOT NULL DEFAULT 'composition'
                           CHECK (GHGMethod IN ('composition','gravimetric','none')),
  DsBMd                    TEXT,
  CHECK (GHGMethod <> 'gravimetric' OR GravimetricGHGDensity IS NOT NULL)
);

CREATE TABLE P20_BatteryMaterialShare (
  IDBMd     TEXT NOT NULL REFERENCES P19_BatteryModel(IDBMd),
  IDGG      TEXT NOT NULL REFERENCES P04_GreetGroup(IDGG),
  IDM       TEXT NOT NULL REFERENCES P09_Material(IDM),
  -- Same as P16: a mass fraction for 'material' rows, a conversion
  -- coefficient for process rows. IDM 86 (Lithium Ion Battery Assembly) uses
  -- values between 1.1 and 2.3, which are not fractions -- its factor is in
  -- kg CO2e/kWh. Invariant I2 sums only the 'material' rows.
  BMshareGG REAL NOT NULL CHECK (BMshareGG >= 0),
  PRIMARY KEY (IDBMd, IDGG, IDM)
);

CREATE TABLE P21_AssemblyProcess (
  IDAP        INTEGER PRIMARY KEY,
  DsAP        TEXT NOT NULL,
  IncludedInA INTEGER NOT NULL DEFAULT 1 CHECK (IncludedInA IN (0,1)),
  NotesAP     TEXT
);

CREATE TABLE P23_AssemblyParamVersion (
  IDAPV              TEXT PRIMARY KEY,
  DsAPV              TEXT NOT NULL,
  DateIDAPV          DATE NOT NULL,
  Method             TEXT NOT NULL DEFAULT 'from_EF'
                     CHECK (Method IN ('from_EF','process','fixed')),
  FixedGHGPerVehicle REAL CHECK (FixedGHGPerVehicle IS NULL OR FixedGHGPerVehicle >= 0),
  Status             TEXT NOT NULL DEFAULT 'recommended'
                     CHECK (Status IN ('recommended','legacy')),
  IDEFVdefault       TEXT REFERENCES P10_EFVersion(IDEFV),
  SourceAPV          TEXT NOT NULL,
  CHECK (Method <> 'fixed' OR FixedGHGPerVehicle IS NOT NULL)
);

CREATE TABLE P24_EnergyCarrier (
  IDFuel TEXT PRIMARY KEY,
  DsFuel TEXT NOT NULL
);

CREATE TABLE P22_AssemblyEnergy (
  IDAPV            TEXT    NOT NULL REFERENCES P23_AssemblyParamVersion(IDAPV),
  IDAP             INTEGER NOT NULL REFERENCES P21_AssemblyProcess(IDAP),
  IDFuel           TEXT    NOT NULL REFERENCES P24_EnergyCarrier(IDFuel),
  EnergyPerVehicle REAL    NOT NULL CHECK (EnergyPerVehicle >= 0),
  FuelShare        REAL    NOT NULL CHECK (FuelShare BETWEEN 0 AND 1),
  PRIMARY KEY (IDAPV, IDAP, IDFuel)
);

CREATE TABLE P25_FuelEmissionFactor (
  IDFuel      TEXT NOT NULL REFERENCES P24_EnergyCarrier(IDFuel),
  IDEFV       TEXT NOT NULL REFERENCES P10_EFVersion(IDEFV),
  EFfuel      REAL NOT NULL,
  EFfuelNotes TEXT,
  PRIMARY KEY (IDFuel, IDEFV)
);
"""

# --------------------------------------------------------------------------
# Scenario data (D) — the user's project file
# --------------------------------------------------------------------------
DDL_SCENARIO = """
CREATE TABLE D01_Vehicle (
  IDV           INTEGER PRIMARY KEY,
  DsV           TEXT NOT NULL,
  IDVPT         TEXT NOT NULL REFERENCES P12_Powertrain(IDVPT),
  IDVDT         TEXT NOT NULL REFERENCES P13_DesignType(IDVDT),
  IDVS          TEXT NOT NULL REFERENCES P14_VehicleSize(IDVS),
  IDLR          TEXT NOT NULL CHECK (IDLR IN ('Regular','Luxury')),
  IsUserDefined INTEGER NOT NULL DEFAULT 0 CHECK (IsUserDefined IN (0,1)),
  NotesIDV      TEXT
);

CREATE TABLE D02_EvaluationAlternative (
  IDV       INTEGER NOT NULL REFERENCES D01_Vehicle(IDV),
  IDEA      INTEGER NOT NULL,
  IDMPV     INTEGER NOT NULL,
  IDVMR     TEXT    NOT NULL REFERENCES P15_VehicleMaterialRecipe(IDVMR),
  IDEFV     TEXT    NOT NULL,
  IDAPV     TEXT    NOT NULL,
  Boundary  TEXT    NOT NULL DEFAULT 'MAT_ASM' CHECK (Boundary IN ('MAT','MAT_ASM')),
  NotesIDEA TEXT,
  PRIMARY KEY (IDV, IDEA)
);

CREATE TABLE D03_VehicleParamValue (
  IDV          INTEGER NOT NULL REFERENCES D01_Vehicle(IDV),
  IDVP         INTEGER NOT NULL REFERENCES P07_VehicleParam(IDVP),
  GC           REAL    NOT NULL DEFAULT 0,
  GCText       TEXT,
  IsCalculated INTEGER NOT NULL DEFAULT 0 CHECK (IsCalculated IN (0,1)),
  PRIMARY KEY (IDV, IDVP)
);

CREATE TABLE D04_UserEFVersion (
  IDEFV        TEXT PRIMARY KEY,
  DsEFV        TEXT NOT NULL,
  DateIDEFV    DATE NOT NULL,
  GWPSet       TEXT NOT NULL DEFAULT 'AR6-100',
  SourceEFV    TEXT NOT NULL,
  LicenseEFV   TEXT,
  BasedOnIDEFV TEXT REFERENCES P10_EFVersion(IDEFV)
);

CREATE TABLE D05_UserEmissionFactor (
  IDM     TEXT NOT NULL REFERENCES P09_Material(IDM),
  IDEFV   TEXT NOT NULL,
  EF      REAL NOT NULL CHECK (EF >= 0),
  EFnotes TEXT,
  PRIMARY KEY (IDM, IDEFV)
);
"""

# D02 and D06 have no FOREIGN KEY on IDMPV and IDAPV either (0.11): they may name a version of
# the base (P05, P23) or one of the user (D20, D17); validate.py reports the ones that
# resolve to neither (I60).
#
# D05.IDEFV has no FOREIGN KEY either (0.11, decision 11 of 19/11/2026): a row may
# override a factor of a typed version of the base (P10) or of a version of the
# user (D04). ef_edit checks the version on every write and validate.py reports
# rows that point to nowhere (I59).
#
# D02.IDEFV has no FOREIGN KEY on purpose: it may name a version of the
# reference base (P10) or one the user created (D04). Rule I14 forbids the two
# from colliding, and validate.py checks that every IDEFV used resolves to
# exactly one of them. A FK to a single table would make user versions
# impossible; a FK to both is not expressible in SQL.

# --------------------------------------------------------------------------
# Effective emission factors: base + user versions, user takes precedence
# --------------------------------------------------------------------------
DDL_VIEWS = """
CREATE VIEW EF_Effective AS
  SELECT IDM, IDEFV, EF, EFnotes, 0 AS IsUserDefined
    FROM P11_EmissionFactor p
   WHERE NOT EXISTS (SELECT 1 FROM D05_UserEmissionFactor d
                      WHERE d.IDEFV = p.IDEFV AND d.IDM = p.IDM)
  UNION ALL
  SELECT IDM, IDEFV, EF, EFnotes, 1
    FROM D05_UserEmissionFactor
  UNION ALL
  SELECT p.IDM, v.IDEFV, p.EF, p.EFnotes, 1
    FROM D04_UserEFVersion v
    JOIN P11_EmissionFactor p ON p.IDEFV = v.BasedOnIDEFV
   WHERE NOT EXISTS (SELECT 1 FROM D05_UserEmissionFactor d
                      WHERE d.IDEFV = v.IDEFV AND d.IDM = p.IDM);
"""

# --------------------------------------------------------------------------
# Calculated tables (C) and run metadata (M)
# --------------------------------------------------------------------------
DDL_CALC = """
CREATE TABLE C01_MassBySubgroup (
  IDV  INTEGER NOT NULL, IDEA INTEGER NOT NULL, IDSG INTEGER NOT NULL,
  IDGG TEXT NOT NULL, IDVP INTEGER NOT NULL,
  GC   REAL NOT NULL, Beta REAL NOT NULL, GCR REAL NOT NULL,
  MR   REAL NOT NULL, fLM  REAL NOT NULL, ME  REAL NOT NULL,
  PRIMARY KEY (IDV, IDEA, IDSG)
);

CREATE TABLE C02_MassByGroup (
  IDV INTEGER NOT NULL, IDEA INTEGER NOT NULL, IDGG TEXT NOT NULL,
  MassIDGG REAL NOT NULL,
  PRIMARY KEY (IDV, IDEA, IDGG)
);

CREATE TABLE C03_MassByMaterialGroup (
  IDV INTEGER NOT NULL, IDEA INTEGER NOT NULL, IDGG TEXT NOT NULL, IDM TEXT NOT NULL,
  MshareGG REAL NOT NULL, MassIDMpGG REAL NOT NULL,
  PRIMARY KEY (IDV, IDEA, IDGG, IDM)
);

CREATE TABLE C04_GHGByMaterialGroup (
  IDV INTEGER NOT NULL, IDEA INTEGER NOT NULL, IDGG TEXT NOT NULL, IDM TEXT NOT NULL,
  EF REAL, GHGIDMpGG REAL NOT NULL, HasFactor INTEGER NOT NULL,
  PRIMARY KEY (IDV, IDEA, IDGG, IDM)
);

CREATE TABLE C05_GHGByGroup (
  IDV INTEGER NOT NULL, IDEA INTEGER NOT NULL, IDGG TEXT NOT NULL,
  GHGIDGG REAL NOT NULL,
  PRIMARY KEY (IDV, IDEA, IDGG)
);

CREATE TABLE C06_BatteryMassByMaterial (
  IDV INTEGER NOT NULL, IDEA INTEGER NOT NULL, IDBMd TEXT NOT NULL,
  IDGG TEXT NOT NULL, IDM TEXT NOT NULL,
  BMshareGG REAL NOT NULL, MassIDMpGGB REAL NOT NULL,
  PRIMARY KEY (IDV, IDEA, IDBMd, IDGG, IDM)
);

CREATE TABLE C07_BatteryGHGByMaterial (
  IDV INTEGER NOT NULL, IDEA INTEGER NOT NULL, IDBMd TEXT NOT NULL,
  IDGG TEXT NOT NULL, IDM TEXT NOT NULL,
  EF REAL, GHGIDMpGGB REAL NOT NULL, HasFactor INTEGER NOT NULL,
  PRIMARY KEY (IDV, IDEA, IDBMd, IDGG, IDM)
);

CREATE TABLE C10_MassGHGByGroup (
  IDV INTEGER NOT NULL, IDEA INTEGER NOT NULL, IDGG TEXT NOT NULL,
  MassIDGG REAL NOT NULL, GHGIDGG REAL NOT NULL,
  PRIMARY KEY (IDV, IDEA, IDGG)
);

CREATE TABLE C11_MassGHGByMaterial (
  IDV INTEGER NOT NULL, IDEA INTEGER NOT NULL, IDM TEXT NOT NULL,
  MassIDM REAL NOT NULL, GHGIDM REAL NOT NULL,
  PRIMARY KEY (IDV, IDEA, IDM)
);

CREATE TABLE C12_MassGHGByVehicle (
  IDV INTEGER NOT NULL, IDEA INTEGER NOT NULL,
  MassIDV REAL NOT NULL, GHGIDV REAL NOT NULL,
  PRIMARY KEY (IDV, IDEA)
);

CREATE TABLE C13_AssemblyGHG (
  IDV INTEGER NOT NULL, IDEA INTEGER NOT NULL, IDAP INTEGER NOT NULL,
  EnergyPerVehicle REAL NOT NULL, GHGAssembly REAL NOT NULL,
  PRIMARY KEY (IDV, IDEA, IDAP)
);

CREATE TABLE C14_CradleToGate (
  IDV INTEGER NOT NULL, IDEA INTEGER NOT NULL,
  MassIDV         REAL NOT NULL,
  GHGMaterials    REAL NOT NULL,
  GHGAssembly     REAL NOT NULL,
  GHGCradleToGate REAL NOT NULL,
  GHGperKg        REAL,
  MassNoFactor    REAL NOT NULL DEFAULT 0,
  ShareNoFactor   REAL NOT NULL DEFAULT 0,
  PRIMARY KEY (IDV, IDEA)
);

CREATE TABLE M01_RunMetadata (
  RunID             TEXT PRIMARY KEY,
  RunTimestamp      TEXT NOT NULL,
  CalculatorVersion TEXT NOT NULL,
  ParamBaseHash     TEXT NOT NULL,
  ProjectName       TEXT,
  ValidationStatus  TEXT NOT NULL
);

CREATE TABLE M02_ValidationLog (
  RunID    TEXT NOT NULL REFERENCES M01_RunMetadata(RunID),
  Severity TEXT NOT NULL CHECK (Severity IN ('INFO','AVISO','ERRO')),
  RuleID   TEXT NOT NULL,
  Message  TEXT NOT NULL,
  Context  TEXT
);
"""

DDL_INDEXES = """
CREATE INDEX ix_P11_EFV ON P11_EmissionFactor (IDEFV);
CREATE INDEX ix_P16_GG  ON P16_MaterialShare  (IDGG, IDM);
CREATE INDEX ix_P20_GG  ON P20_BatteryMaterialShare (IDGG, IDM);
CREATE INDEX ix_D03_VP  ON D03_VehicleParamValue (IDVP);
"""

#: Tables of the reference base, in dependency order (parents first).
PARAM_TABLES = [
    "P01_DataDictionary", "P02_VehicleSubgroup", "P03_GenericGroup",
    "P04_GreetGroup", "P05_MassParamVersion", "P07_VehicleParam",
    "P06_MassEstimationParam", "P08_SubgroupCorrelation", "P09_Material",
    "P10_EFVersion", "P11_EmissionFactor", "P12_Powertrain", "P13_DesignType",
    "P14_VehicleSize", "P15_VehicleMaterialRecipe", "P16_MaterialShare",
    "P17_BatteryType", "P18_BatteryTechnology", "P19_BatteryModel",
    "P20_BatteryMaterialShare", "P21_AssemblyProcess",
    "P23_AssemblyParamVersion", "P24_EnergyCarrier", "P22_AssemblyEnergy",
    "P25_FuelEmissionFactor",
]

#: Tables of the user's project file, in dependency order.
SCENARIO_TABLES = [
    "D01_Vehicle", "D02_EvaluationAlternative", "D03_VehicleParamValue",
    "D04_UserEFVersion", "D05_UserEmissionFactor",
]

#: Sheet name in the source workbook -> table name in the database.
SHEET_TO_TABLE = {t.split("_")[0]: t for t in PARAM_TABLES + SCENARIO_TABLES}


def create_schema(conn: sqlite3.Connection, *, with_calc: bool = True) -> None:
    """Create every table, view and index on an empty connection."""
    conn.executescript("PRAGMA foreign_keys = ON;")
    conn.executescript(DDL_PARAMS)
    conn.executescript(DDL_SCENARIO)
    if with_calc:
        conn.executescript(DDL_CALC)
    conn.executescript(DDL_VIEWS)
    conn.executescript(DDL_INDEXES)
    if with_calc:
        # Os blocos S5 a S7 dependem de M01, que so existe com as tabelas C e M.
        apply_010(conn)
        apply_011(conn)
        apply_012(conn)
        apply_013(conn)
        apply_014(conn)
        apply_015(conn)
        apply_016(conn)
        apply_017(conn)
    conn.commit()


# ==========================================================================
# SCHEMA 0.10 -- Fase A: navegacao, projeto e analise
# ==========================================================================
# Documento de referencia: docs/07-dicionario-de-dados-fase-a.md, que detalha
# docs/06-fase-a-navegacao-projeto-e-analise.md.
#
# Os blocos S1 a S4 sao os da 0.9.0, acima, e nao mudam:
#   S1 parametros (DDL_PARAMS)      S3 visoes e indices (DDL_VIEWS, DDL_INDEXES)
#   S2 cenario (DDL_SCENARIO)       S4 calculo e metadados (DDL_CALC)
# Os blocos novos sao:
#   S5 parametros da Fase A         S7 identidade do projeto
#   S6 analise, rodada e resultado  S8 migracao 0.9 -> 0.10
#
# Todo CREATE dos blocos S5 a S7 usa IF NOT EXISTS. E o que permite aplicar os
# mesmos blocos a um banco vazio e a um projeto da 0.9.0 ja preenchido.

#: Versao do esquema do arquivo de projeto, gravada em M03_Project.
SCHEMA_VERSION = "0.17"

# --------------------------------------------------------------------------
# BLOCO S5 -- Parametros da Fase A (P26 a P30, P35, P36, P49 a P55)
#   O que faz : cria as tabelas de parametros novas, vazias.
#   Le        : nada. Os dados entram no passo 3 (fixtures).
#   Devolve   : DDL_PARAMS_010, executado por create_schema() e migrate().
# --------------------------------------------------------------------------
DDL_PARAMS_010 = """
CREATE TABLE IF NOT EXISTS P54_MarketParam (
  IDMP        INTEGER PRIMARY KEY CHECK (IDMP BETWEEN 1 AND 99),
  DsMP        TEXT NOT NULL,
  utMP        TEXT,
  SheetColumn TEXT NOT NULL,
  IDVP        INTEGER REFERENCES P07_VehicleParam(IDVP),
  ValueKind   TEXT NOT NULL DEFAULT 'Num' CHECK (ValueKind IN ('Num','Text'))
);

CREATE TABLE IF NOT EXISTS P26_MarketVehicle (
  IDMV               INTEGER PRIMARY KEY,
  DsMV               TEXT NOT NULL UNIQUE,
  Brand              TEXT,
  Model              TEXT,
  IDVPT              TEXT NOT NULL REFERENCES P12_Powertrain(IDVPT),
  IDVDT              TEXT NOT NULL REFERENCES P13_DesignType(IDVDT),
  IDVS               TEXT NOT NULL REFERENCES P14_VehicleSize(IDVS),
  IDLR               TEXT NOT NULL CHECK (IDLR IN ('Regular','Luxury')),
  Fuel               TEXT,
  MarketGroup        TEXT,
  SalesClass         TEXT NOT NULL DEFAULT 'ND' CHECK (SalesClass IN ('V','CL','ND')),
  SalesRefYear       INTEGER,
  SalesUnits         INTEGER CHECK (SalesUnits IS NULL OR SalesUnits >= 0),
  IsSelecao          INTEGER NOT NULL DEFAULT 0 CHECK (IsSelecao IN (0,1)),
  IDMVRepresentative INTEGER REFERENCES P26_MarketVehicle(IDMV),
  SheetRow           INTEGER,
  NotesMV            TEXT,
  SourceMV           TEXT
);

CREATE TABLE IF NOT EXISTS P27_MarketVehicleParam (
  IDMV       INTEGER NOT NULL REFERENCES P26_MarketVehicle(IDMV),
  IDMP       INTEGER NOT NULL REFERENCES P54_MarketParam(IDMP),
  Value      REAL,
  ValueText  TEXT,
  ValueClass TEXT NOT NULL
             CHECK (ValueClass IN ('Man','Def','Calc','Eng','PBEV','Avg','Rep')),
  PRIMARY KEY (IDMV, IDMP),
  CHECK ((Value IS NULL) <> (ValueText IS NULL))
);

CREATE TABLE IF NOT EXISTS P36_PBEVEdition (
  IDPBE          TEXT PRIMARY KEY,
  EditionYear    INTEGER NOT NULL,
  EditionVersion TEXT,
  SourcePBE      TEXT NOT NULL,
  PublishedAt    DATE,
  ImportedAt     TEXT,
  RecordCount    INTEGER,
  NotesPBE       TEXT
);

CREATE TABLE IF NOT EXISTS P28_PBEVRecord (
  IDPBR    INTEGER PRIMARY KEY,
  IDPBE    TEXT NOT NULL REFERENCES P36_PBEVEdition(IDPBE),
  MatchKey TEXT NOT NULL,
  Brand    TEXT NOT NULL,
  Model    TEXT NOT NULL,
  Version  TEXT,
  SheetRow INTEGER
);

CREATE TABLE IF NOT EXISTS P55_PBEVRecordValue (
  IDPBR     INTEGER NOT NULL REFERENCES P28_PBEVRecord(IDPBR),
  FieldName TEXT    NOT NULL,
  Value     REAL,
  ValueText TEXT,
  PRIMARY KEY (IDPBR, FieldName),
  CHECK ((Value IS NULL) <> (ValueText IS NULL))
);

CREATE TABLE IF NOT EXISTS P50_MarketVehiclePBEV (
  IDMV         INTEGER NOT NULL REFERENCES P26_MarketVehicle(IDMV),
  IDPBR        INTEGER NOT NULL REFERENCES P28_PBEVRecord(IDPBR),
  IDPBE        TEXT    NOT NULL REFERENCES P36_PBEVEdition(IDPBE),
  IsFirstMatch INTEGER NOT NULL DEFAULT 0 CHECK (IsFirstMatch IN (0,1)),
  PRIMARY KEY (IDMV, IDPBR)
);

CREATE TABLE IF NOT EXISTS P29_VehicleCategory (
  IDVC               TEXT PRIMARY KEY,
  DsVC               TEXT NOT NULL,
  CaseDigit          INTEGER NOT NULL UNIQUE CHECK (CaseDigit BETWEEN 0 AND 9),
  IDVDT              TEXT NOT NULL REFERENCES P13_DesignType(IDVDT),
  IDVS               TEXT NOT NULL REFERENCES P14_VehicleSize(IDVS),
  IDLR               TEXT NOT NULL CHECK (IDLR IN ('Regular','Luxury')),
  MarketGroup        TEXT,
  IDMVSelecao        INTEGER NOT NULL REFERENCES P26_MarketVehicle(IDMV),
  IDMVRepresentative INTEGER REFERENCES P26_MarketVehicle(IDMV)
);

CREATE TABLE IF NOT EXISTS P30_ControlParam (
  IDCP         TEXT PRIMARY KEY,
  Cell         TEXT NOT NULL,
  Section      TEXT NOT NULL,
  Level        TEXT NOT NULL CHECK (Level IN ('B','E','X')),
  DsCP         TEXT NOT NULL,
  utCP         TEXT,
  IsCalculated INTEGER NOT NULL DEFAULT 0 CHECK (IsCalculated IN (0,1)),
  DefaultValue REAL,
  DefaultText  TEXT,
  BasicValue   REAL,
  BasicCell    TEXT,
  MinValue     REAL,
  MostFrequent REAL,
  MaxValue     REAL,
  Distribution TEXT,
  StdDev       REAL,
  Reference    TEXT,
  UsedByModule TEXT CHECK (UsedByModule IS NULL
                           OR UsedByModule IN ('M1M2','M3','M4','M5','M6','UI')),
  CHECK (DefaultValue IS NULL OR DefaultText IS NULL)
);

CREATE TABLE IF NOT EXISTS P49_DefaultRuleVersion (
  IDDRV     TEXT PRIMARY KEY,
  DsDRV     TEXT NOT NULL,
  IsDefault INTEGER NOT NULL DEFAULT 0 CHECK (IsDefault IN (0,1)),
  NotesDRV  TEXT
);

CREATE TABLE IF NOT EXISTS P35_VehicleParamDefaultRule (
  IDDRV        TEXT    NOT NULL REFERENCES P49_DefaultRuleVersion(IDDRV),
  IDMP         INTEGER NOT NULL REFERENCES P54_MarketParam(IDMP),
  RuleSeq      INTEGER NOT NULL,
  IDVPT        TEXT REFERENCES P12_Powertrain(IDVPT),
  IDVDT        TEXT REFERENCES P13_DesignType(IDVDT),
  IDVS         TEXT REFERENCES P14_VehicleSize(IDVS),
  IDLR         TEXT CHECK (IDLR IS NULL OR IDLR IN ('Regular','Luxury')),
  PowerMinHP   REAL,
  PowerMaxHP   REAL,
  AreaMin      REAL,
  AreaMax      REAL,
  Value        REAL,
  ValueText    TEXT,
  FactorOfIDMP INTEGER REFERENCES P54_MarketParam(IDMP),
  SourceCell   TEXT,
  PRIMARY KEY (IDDRV, IDMP, RuleSeq),
  CHECK ((Value IS NULL) <> (ValueText IS NULL))
);

CREATE TABLE IF NOT EXISTS P51_OutputIndicator (
  IDInd        TEXT PRIMARY KEY,
  DsInd        TEXT NOT NULL,
  utInd        TEXT,
  SourceModule TEXT,
  PanelRow     INTEGER,
  IsHeader     INTEGER NOT NULL DEFAULT 0 CHECK (IsHeader IN (0,1)),
  ValueKind    TEXT NOT NULL DEFAULT 'Num' CHECK (ValueKind IN ('Num','Text')),
  FuelScenario TEXT,
  CalcStatus   TEXT NOT NULL DEFAULT 'ExcelReference'
               CHECK (CalcStatus IN ('Calculated','ExcelReference'))
);

CREATE TABLE IF NOT EXISTS P52_ExcelReferenceValue (
  IDXR      INTEGER PRIMARY KEY,
  RefSet    TEXT NOT NULL CHECK (RefSet IN ('CP_OUT_EC','CP_OUT_FC','MV_AUX','M2_IN')),
  CaseKey   TEXT NOT NULL,
  IDInd     TEXT    REFERENCES P51_OutputIndicator(IDInd),
  IDMP      INTEGER REFERENCES P54_MarketParam(IDMP),
  Value     REAL,
  ValueText TEXT,
  Workbook  TEXT NOT NULL,
  Sheet     TEXT NOT NULL,
  Cell      TEXT NOT NULL,
  CHECK ((IDInd IS NULL) <> (IDMP IS NULL)),
  CHECK (Value IS NULL OR ValueText IS NULL)
);

CREATE TABLE IF NOT EXISTS P53_CombinedPowerRule (
  IDVPT         TEXT PRIMARY KEY REFERENCES P12_Powertrain(IDVPT),
  FactorICE     REAL NOT NULL CHECK (FactorICE BETWEEN 0 AND 1),
  FactorEE      REAL NOT NULL CHECK (FactorEE  BETWEEN 0 AND 1),
  IsProvisional INTEGER NOT NULL CHECK (IsProvisional IN (0,1)),
  NotesCPR      TEXT
);

CREATE TABLE IF NOT EXISTS P56_CombinedPowerFit (
  CaseKey       TEXT PRIMARY KEY,
  IDVPT         TEXT NOT NULL REFERENCES P12_Powertrain(IDVPT),
  RefSet        TEXT NOT NULL,
  PowerICE      REAL NOT NULL,
  PowerEE       REAL NOT NULL,
  PowerCombined REAL NOT NULL,
  FactorICE     REAL NOT NULL CHECK (FactorICE BETWEEN 0 AND 1),
  FactorEE      REAL NOT NULL CHECK (FactorEE  BETWEEN 0 AND 1),
  FitKind       TEXT NOT NULL CHECK (FitKind IN ('Fixed','Sum','ICE','EE','Tie','NoFit')),
  IsProvisional INTEGER NOT NULL CHECK (IsProvisional IN (0,1)),
  NotesCPF      TEXT
);

-- Equivalencia entre materiais de versoes diferentes do GREET (aluminio unico ate
-- o G22; chapa e extrudado do G23 em diante). Divergencia D2.
CREATE TABLE IF NOT EXISTS P57_MaterialEquivalence (
  IDMParent    TEXT NOT NULL REFERENCES P09_Material(IDM),
  IDMChild     TEXT NOT NULL REFERENCES P09_Material(IDM),
  Weight       REAL NOT NULL CHECK (Weight > 0 AND Weight <= 1),
  WeightSource TEXT NOT NULL,
  NotesME      TEXT,
  PRIMARY KEY (IDMParent, IDMChild),
  CHECK (IDMParent <> IDMChild)
);

-- Bateria de tracao parametrica: modelos genericos do i3ET (`PB-<tipo>-indefinido`)
-- cuja massa e intensidade de carbono vem de parametros do Control Panel, nao de
-- uma composicao. Massa = parametro de massa por unidade x potencia (Power) ou
-- energia (Energy) da bateria. Os valores ficam em P30/D08, editaveis.
CREATE TABLE IF NOT EXISTS P58_GenericBatteryModel (
  IDBMd         TEXT PRIMARY KEY,
  IDVPT         TEXT NOT NULL REFERENCES P12_Powertrain(IDVPT),
  SizingBasis   TEXT NOT NULL CHECK (SizingBasis IN ('Power','Energy')),
  IDCPMass      TEXT NOT NULL REFERENCES P30_ControlParam(IDCP),
  IDCPCarbon    TEXT NOT NULL REFERENCES P30_ControlParam(IDCP),
  SourceGBM     TEXT NOT NULL,
  NotesGBM      TEXT
);

-- Constantes de equacao como parametros (bloco B0): fator do motor de partida
-- (IDVP 18) e hp por kW. Nada disso fica embutido no codigo.
CREATE TABLE IF NOT EXISTS P59_EquationConstant (
  IDEC          TEXT PRIMARY KEY,
  ValueEC       REAL NOT NULL,
  UnitEC        TEXT,
  SourceEC      TEXT NOT NULL,
  NotesEC       TEXT,
  IsProvisional INTEGER NOT NULL DEFAULT 0 CHECK (IsProvisional IN (0,1))
);

CREATE UNIQUE INDEX IF NOT EXISTS ux_P52_ref
  ON P52_ExcelReferenceValue (RefSet, CaseKey, IFNULL(IDInd, ''), IFNULL(IDMP, 0));
CREATE INDEX IF NOT EXISTS ix_P27_MP    ON P27_MarketVehicleParam (IDMP);
CREATE INDEX IF NOT EXISTS ix_P28_key   ON P28_PBEVRecord (IDPBE, MatchKey);
CREATE INDEX IF NOT EXISTS ix_P30_level ON P30_ControlParam (Level, Section);
"""

# --------------------------------------------------------------------------
# BLOCO S6 -- Analise, rodada e resultado (D06 a D09, D12, R45, R46)
#   O que faz : cria as tabelas do usuario que guardam a configuracao da
#               analise, os casos, os parametros alterados, o ajuste da regra
#               de potencia, a rodada congelada e o resultado da rodada.
#   Le        : nada.
#   Devolve   : DDL_ANALYSIS_010.
#   Nota      : R45 fica gravada no arquivo de projeto. E a excecao deliberada
#               a regra de que tabelas R sao derivadas: a rodada congelada tem
#               de sobreviver a uma troca de base.
# --------------------------------------------------------------------------
DDL_ANALYSIS_010 = """
CREATE TABLE IF NOT EXISTS D06_Analysis (
  IDA               INTEGER PRIMARY KEY,
  DsA               TEXT NOT NULL,
  Mode              TEXT NOT NULL CHECK (Mode IN ('EC','FC')),
  AnalysisType      TEXT NOT NULL DEFAULT 'GHG_LCA_LCC'
                    CHECK (AnalysisType IN ('GHG_LCA_LCC','SENSITIVITY',
                                            'MONTE_CARLO','LIGHTWEIGHTING')),
  IDVC              TEXT    REFERENCES P29_VehicleCategory(IDVC),
  IDMVRef           INTEGER REFERENCES P26_MarketVehicle(IDMV),
  FuelScenario      TEXT NOT NULL,
  TestNorm          TEXT NOT NULL CHECK (TestNorm IN ('NBR','EPA','NEDC','WLTC')),
  DistanceCurve     TEXT NOT NULL,
  IDEFV             TEXT NOT NULL,
  IDMPV             INTEGER NOT NULL,
  IDAPV             TEXT NOT NULL,
  Boundary          TEXT NOT NULL DEFAULT 'MAT_ASM' CHECK (Boundary IN ('MAT','MAT_ASM')),
  SPHEVEco          INTEGER NOT NULL DEFAULT 0 CHECK (SPHEVEco IN (0,1)),
  LightweightingOn  INTEGER NOT NULL DEFAULT 0 CHECK (LightweightingOn IN (0,1)),
  ParamProfile      TEXT NOT NULL DEFAULT 'Expert'
                    CHECK (ParamProfile IN ('Basic','Expert','Expanded')),
  CombinedPowerRule TEXT NOT NULL DEFAULT 'Default'
                    CHECK (CombinedPowerRule IN ('Default','ExcelParity')),
  NotesIDA          TEXT,
  CHECK ((Mode = 'EC' AND IDVC IS NOT NULL AND IDMVRef IS NOT NULL)
      OR (Mode = 'FC' AND IDVC IS NULL     AND IDMVRef IS NULL))
);

CREATE TABLE IF NOT EXISTS D07_AnalysisVehicle (
  IDA          INTEGER NOT NULL REFERENCES D06_Analysis(IDA),
  IDCase       INTEGER NOT NULL CHECK (IDCase BETWEEN 1 AND 7),
  CaseKey      TEXT    NOT NULL,
  CaseRole     TEXT    NOT NULL CHECK (CaseRole IN ('REF','EQ','FC')),
  IDVPT        TEXT    NOT NULL REFERENCES P12_Powertrain(IDVPT),
  IDMV         INTEGER REFERENCES P26_MarketVehicle(IDMV),
  IDV          INTEGER NOT NULL,
  IDEA         INTEGER NOT NULL,
  FuelBlend    TEXT,
  IDPBE        TEXT REFERENCES P36_PBEVEdition(IDPBE),
  SizingOrigin TEXT NOT NULL
               CHECK (SizingOrigin IN ('Manufacturer','ExcelReference',
                                       'Calculated','Pending')),
  PRIMARY KEY (IDA, IDCase),
  UNIQUE (IDA, CaseKey),
  FOREIGN KEY (IDV, IDEA) REFERENCES D02_EvaluationAlternative(IDV, IDEA)
);

CREATE TABLE IF NOT EXISTS D08_ControlParamValue (
  IDA         INTEGER NOT NULL REFERENCES D06_Analysis(IDA),
  IDCP        TEXT    NOT NULL REFERENCES P30_ControlParam(IDCP),
  Profile     TEXT    NOT NULL CHECK (Profile IN ('Basic','Expert','Expanded')),
  Value       REAL,
  ValueText   TEXT,
  ValueSource TEXT NOT NULL CHECK (length(trim(ValueSource)) > 0),
  UpdatedAt   TEXT NOT NULL,
  PRIMARY KEY (IDA, IDCP, Profile),
  CHECK ((Value IS NULL) <> (ValueText IS NULL))
);

CREATE TABLE IF NOT EXISTS D12_CombinedPowerOverride (
  IDA       INTEGER NOT NULL,
  IDCase    INTEGER NOT NULL,
  FactorICE REAL NOT NULL CHECK (FactorICE BETWEEN 0 AND 1),
  FactorEE  REAL NOT NULL CHECK (FactorEE  BETWEEN 0 AND 1),
  NotesCPO  TEXT,
  PRIMARY KEY (IDA, IDCase),
  FOREIGN KEY (IDA, IDCase) REFERENCES D07_AnalysisVehicle(IDA, IDCase)
);

CREATE TABLE IF NOT EXISTS D09_Run (
  RunID             TEXT PRIMARY KEY REFERENCES M01_RunMetadata(RunID),
  IDA               INTEGER NOT NULL REFERENCES D06_Analysis(IDA),
  RunSeq            INTEGER NOT NULL CHECK (RunSeq >= 1),
  FrozenAt          TEXT NOT NULL,
  InputSnapshot     TEXT NOT NULL,
  InputHash         TEXT NOT NULL CHECK (length(InputHash) = 64),
  ParamBaseHash     TEXT NOT NULL,
  ReferenceWorkbook TEXT NOT NULL,
  CalculatorVersion TEXT NOT NULL,
  Status            TEXT NOT NULL DEFAULT 'Frozen'
                    CHECK (Status IN ('Frozen','Calculated','Failed')),
  NotesRun          TEXT,
  UNIQUE (IDA, RunSeq)
);

CREATE TABLE IF NOT EXISTS R45_PowertrainSummary (
  RunID       TEXT NOT NULL REFERENCES D09_Run(RunID),
  CaseKey     TEXT NOT NULL,
  IDVPT       TEXT NOT NULL REFERENCES P12_Powertrain(IDVPT),
  IDInd       TEXT NOT NULL REFERENCES P51_OutputIndicator(IDInd),
  Value       REAL,
  ValueText   TEXT,
  ValueOrigin TEXT NOT NULL
              CHECK (ValueOrigin IN ('Calculated','ExcelReference','Preview')),
  PRIMARY KEY (RunID, CaseKey, IDInd),
  CHECK (Value IS NULL OR ValueText IS NULL)
);

CREATE INDEX IF NOT EXISTS ix_D09_IDA ON D09_Run (IDA, RunSeq);
CREATE INDEX IF NOT EXISTS ix_R45_Ind ON R45_PowertrainSummary (IDInd, CaseKey);

CREATE VIEW IF NOT EXISTS R46_RunComparison AS
  SELECT d.IDA, d.RunSeq, r.RunID, d.FrozenAt, d.InputHash, d.ParamBaseHash,
         r.CaseKey, r.IDVPT, r.IDInd, i.DsInd, i.utInd,
         r.Value, r.ValueText, r.ValueOrigin
    FROM R45_PowertrainSummary r
    JOIN D09_Run d             ON d.RunID = r.RunID
    JOIN P51_OutputIndicator i ON i.IDInd = r.IDInd;
"""

# --------------------------------------------------------------------------
# BLOCO S7 -- Identidade do projeto (M03)
#   O que faz : cria a tabela de uma linha so que identifica o arquivo de
#               projeto. O indice sobre a constante 1 e o que impede a
#               segunda linha.
#   Le        : nada.
#   Devolve   : DDL_PROJECT_010.
# --------------------------------------------------------------------------
DDL_PROJECT_010 = """
CREATE TABLE IF NOT EXISTS M03_Project (
  ProjectID           TEXT PRIMARY KEY
                      CHECK (length(ProjectID) = 12 AND ProjectID GLOB 'PRJ-*'
                             AND substr(ProjectID, 5) NOT GLOB '*[^A-Z0-9]*'),
  ProjectName         TEXT NOT NULL CHECK (length(trim(ProjectName)) > 0),
  Domain              TEXT NOT NULL DEFAULT 'LV' CHECK (Domain IN ('LV')),
  OwnerLabel          TEXT,
  CreatedAt           TEXT NOT NULL,
  CopiedFromProjectID TEXT,
  SchemaVersion       TEXT NOT NULL,
  IsExample           INTEGER NOT NULL DEFAULT 0 CHECK (IsExample IN (0,1))
);
CREATE UNIQUE INDEX IF NOT EXISTS ux_M03_single ON M03_Project ((1));
"""

#: Tabelas de parametros da Fase A, em ordem de dependencia (pais primeiro).
PARAM_TABLES_010 = [
    "P54_MarketParam", "P26_MarketVehicle", "P27_MarketVehicleParam",
    "P36_PBEVEdition", "P28_PBEVRecord", "P55_PBEVRecordValue",
    "P50_MarketVehiclePBEV", "P29_VehicleCategory", "P30_ControlParam",
    "P49_DefaultRuleVersion", "P35_VehicleParamDefaultRule",
    "P51_OutputIndicator", "P52_ExcelReferenceValue", "P53_CombinedPowerRule",
    "P56_CombinedPowerFit", "P57_MaterialEquivalence", "P58_GenericBatteryModel",
    "P59_EquationConstant",
]

#: Tabelas do usuario da Fase A, em ordem de dependencia.
ANALYSIS_TABLES = [
    "D06_Analysis", "D07_AnalysisVehicle", "D08_ControlParamValue",
    "D12_CombinedPowerOverride", "D09_Run", "R45_PowertrainSummary",
]

#: Tabelas de metadados do projeto.
PROJECT_TABLES = ["M03_Project"]

#: Tudo o que a 0.10 acrescenta. O carregador le estas tabelas quando existem.
TABLES_010 = PARAM_TABLES_010 + ANALYSIS_TABLES + PROJECT_TABLES

#: Tabelas da 0.9.0 que ganham a coluna IsCalculable.
CALCULABLE_TABLES = ["P12_Powertrain", "P13_DesignType"]

#: Alfabeto do ProjectID: maiusculas e digitos, sem 0/O e 1/I, que se confundem.
_ID_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"


# --------------------------------------------------------------------------
# BLOCO S8 -- Migracao 0.9 -> 0.10
#   O que faz : leva um arquivo da 0.9.0 ao esquema 0.10 sem tocar em nenhum
#               dado existente. Pode ser chamada mais de uma vez.
#   Le        : uma conexao aberta; opcionalmente o nome do projeto.
#   Devolve   : a lista do que foi feito, para o log.
# --------------------------------------------------------------------------
def new_project_id() -> str:
    """S8.1 -- identificador neutro: nao carrega login, nome nem data."""
    import secrets
    return "PRJ-" + "".join(secrets.choice(_ID_ALPHABET) for _ in range(8))


def table_names(conn: sqlite3.Connection) -> set[str]:
    """S8.2 -- tabelas e visoes presentes no arquivo."""
    return {r[0] for r in conn.execute(
        "SELECT name FROM sqlite_master WHERE type IN ('table','view')")}


def apply_010(conn: sqlite3.Connection) -> None:
    """S8.3 -- aplica os blocos S5, S6 e S7. Nao altera o que ja existe."""
    conn.executescript(DDL_PARAMS_010)
    conn.executescript(DDL_ANALYSIS_010)
    conn.executescript(DDL_PROJECT_010)
    # P12 ganha a marca das motorizacoes que o nucleo sabe calcular. As seis da
    # 0.9.0 valem 1; MHEV e FCEV entram no catalogo, no passo 3, com 0.
    # P13 ganha a mesma marca: Van e Chassis estao no catalogo de mercado, mas
    # a estimativa de massa nao tem parametros para elas.
    for tabela in CALCULABLE_TABLES:
        colunas = {r[1] for r in conn.execute(f"PRAGMA table_info({tabela})")}
        if "IsCalculable" not in colunas:
            conn.execute(f"ALTER TABLE {tabela} ADD COLUMN IsCalculable "
                         "INTEGER NOT NULL DEFAULT 1 CHECK (IsCalculable IN (0,1))")


def migrate(conn: sqlite3.Connection, *, project_name: str | None = None,
            copied_from: str | None = None, is_example: bool = False) -> list[str]:
    """S8.4 -- migra o arquivo e, se `project_name` vier, da-lhe identidade.

    A base de referencia nao e um projeto: migra-se sem `project_name` e ela
    fica sem linha em M03. Um arquivo de projeto recebe exatamente uma linha,
    e uma segunda chamada nao a troca -- o ProjectID e estavel.
    """
    import datetime as dt

    antes = table_names(conn)
    if "P12_Powertrain" not in antes or "D02_EvaluationAlternative" not in antes:
        raise ValueError("o arquivo nao tem o esquema da 0.9.0; nada foi alterado")

    feito: list[str] = []
    conn.execute("PRAGMA foreign_keys = ON")
    sem_marca = [t for t in CALCULABLE_TABLES if "IsCalculable" not in {
        r[1] for r in conn.execute(f"PRAGMA table_info({t})")}]
    apply_010(conn)
    for nome in sorted(table_names(conn) - antes):
        feito.append(f"criada {nome}")
    for tabela in sem_marca:
        feito.append(f"{tabela}: coluna IsCalculable")
    feito.extend(apply_011(conn))
    feito.extend(apply_012(conn))
    feito.extend(apply_013(conn))
    feito.extend(apply_014(conn))
    feito.extend(apply_015(conn))
    feito.extend(apply_016(conn))
    feito.extend(apply_017(conn))

    if project_name is not None:
        if conn.execute("SELECT COUNT(*) FROM M03_Project").fetchone()[0] == 0:
            pid = new_project_id()
            conn.execute(
                "INSERT INTO M03_Project (ProjectID, ProjectName, Domain, CreatedAt, "
                "CopiedFromProjectID, SchemaVersion, IsExample) VALUES (?,?,?,?,?,?,?)",
                (pid, project_name.strip(), "LV",
                 dt.datetime.now().isoformat(timespec="seconds"),
                 copied_from, SCHEMA_VERSION, int(is_example)))
            feito.append(f"M03_Project: {pid}")
        else:
            conn.execute("UPDATE M03_Project SET SchemaVersion = ?", (SCHEMA_VERSION,))
    conn.commit()
    return feito


# ==========================================================================
# SCHEMA 0.11 -- Bloco B1: completar M1 e M2
# ==========================================================================
# Documento de referencia: docs/09-dicionario-de-dados-b1.md.
# Blocos:
#   S11 parametros do B1 (P31, P31b, P32, P61, P62, P63)
#   S12 tabelas do usuario do B1 (D10, D13 a D21)
#   S13 resultados do B1 (C15, C16, C34, C35)
#   S14 colunas acrescentadas a tabelas existentes e migracao 0.10 -> 0.11
# Tudo e CREATE IF NOT EXISTS ou ADD COLUMN condicional: pode ser repetido.
# --------------------------------------------------------------------------
DDL_PARAMS_011 = """
CREATE TABLE IF NOT EXISTS P31_MaintenanceItem (
  IDMI           TEXT PRIMARY KEY,
  DsMI           TEXT NOT NULL,
  ItemKind       TEXT NOT NULL CHECK (ItemKind IN ('PART','BATTERY','FLUID')),
  IDGG           TEXT REFERENCES P04_GreetGroup(IDGG),
  IDM            TEXT REFERENCES P09_Material(IDM),
  IntervalKm     REAL CHECK (IntervalKm IS NULL OR IntervalKm > 0),
  IntervalSource TEXT NOT NULL CHECK (IntervalSource IN ('i3ET-compatible','Entered')),
  RefCount       REAL,
  MassPerUnitKg  REAL CHECK (MassPerUnitKg IS NULL OR MassPerUnitKg >= 0),
  NotesMI        TEXT
);

CREATE TABLE IF NOT EXISTS P31b_MaintenancePartShare (
  IDMI   TEXT NOT NULL REFERENCES P31_MaintenanceItem(IDMI),
  IDM    TEXT NOT NULL REFERENCES P09_Material(IDM),
  Share  REAL NOT NULL CHECK (Share >= 0 AND Share <= 1),
  NotesMPS TEXT,
  PRIMARY KEY (IDMI, IDM)
);

CREATE TABLE IF NOT EXISTS P32_CorrectiveMaintenance (
  IDCM          INTEGER PRIMARY KEY,
  CorrectivePct REAL NOT NULL DEFAULT 0 CHECK (CorrectivePct >= 0),
  Basis         TEXT NOT NULL DEFAULT 'PART_MASS_SHARE'
                CHECK (Basis IN ('PART_MASS_SHARE','PRODUCTION_GHG_SHARE')),
  SourceCM      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS P61_BRRouteFactor (
  IDM                 TEXT NOT NULL REFERENCES P09_Material(IDM),
  Route               TEXT NOT NULL
                      CHECK (Route IN ('RECYCLED','VIRGIN_MAIN','VIRGIN_ALT','GREEN')),
  EFRoute             REAL,
  EFGlobal            REAL,
  LossGlobalAdjusted  REAL,
  LossGlobalAdopted   REAL,
  LossNationalAdjusted REAL,
  LossNationalAdjIDCP TEXT REFERENCES P30_ControlParam(IDCP),
  LossNationalAdopted REAL,
  Origin              TEXT NOT NULL DEFAULT 'Typed',
  SourceRF            TEXT,
  PRIMARY KEY (IDM, Route)
);

CREATE TABLE IF NOT EXISTS P62_BRRouteShare (
  IDM        TEXT NOT NULL REFERENCES P09_Material(IDM),
  Route      TEXT NOT NULL
             CHECK (Route IN ('RECYCLED','VIRGIN_MAIN','VIRGIN_ALT','GREEN',
                              'IMP_ICEV','IMP_ICEV_SUV','IMP_HEV','IMP_PHEV','IMP_BEV')),
  ShareRule  TEXT NOT NULL CHECK (ShareRule IN ('CONSTANT','PARAM','FORMULA')),
  IDCP       TEXT REFERENCES P30_ControlParam(IDCP),
  ShareValue REAL,
  RuleExpr   TEXT,
  SourceRS   TEXT,
  PRIMARY KEY (IDM, Route),
  CHECK ((ShareRule = 'PARAM' AND IDCP IS NOT NULL)
      OR (ShareRule = 'CONSTANT' AND ShareValue IS NOT NULL)
      OR (ShareRule = 'FORMULA' AND RuleExpr IS NOT NULL))
);

CREATE TABLE IF NOT EXISTS P63_RecipeBodyChassisMass (
  IDVMR              TEXT PRIMARY KEY REFERENCES P15_VehicleMaterialRecipe(IDVMR),
  ColumnM2           TEXT NOT NULL,
  BodyMassRefKg      REAL NOT NULL CHECK (BodyMassRefKg > 0),
  ChassisMassRefKg   REAL NOT NULL CHECK (ChassisMassRefKg > 0),
  ChassisBodyRatio   REAL NOT NULL CHECK (ChassisBodyRatio > 0),
  BodyShareOfMassAdj REAL NOT NULL CHECK (BodyShareOfMassAdj BETWEEN 0 AND 1),
  SourceNote         TEXT
);

CREATE TABLE IF NOT EXISTS P64_ParamRevision (
  IDRV           INTEGER PRIMARY KEY,
  IDCP           TEXT NOT NULL REFERENCES P30_ControlParam(IDCP),
  ReviewDate     TEXT NOT NULL,
  PanelNo        INTEGER NOT NULL,
  Action         TEXT NOT NULL CHECK (Action IN ('keep','adjust','verify')),
  Field          TEXT CHECK (Field IS NULL OR Field IN ('min','mf','max')),
  SuggestedValue REAL,
  FromValue      REAL,
  LinkedAlerts   INTEGER,
  Rationale      TEXT NOT NULL,
  Caveat         TEXT,
  Alert          TEXT,
  Tag            TEXT CHECK (Tag IS NULL OR Tag IN ('bat','ice')),
  Spotlight      INTEGER NOT NULL DEFAULT 0 CHECK (Spotlight IN (0,1)),
  Accepted       INTEGER NOT NULL DEFAULT 0 CHECK (Accepted IN (0,1)),
  AcceptedDate   TEXT,
  BaselineDate   TEXT,
  BaselineMin    REAL,
  BaselineMf     REAL,
  BaselineMax    REAL,
  BaselineValue  REAL,
  BaselineText   TEXT,
  UNIQUE (IDCP, ReviewDate)
);

CREATE TABLE IF NOT EXISTS P65_ParamRevisionSource (
  IDRV      INTEGER NOT NULL REFERENCES P64_ParamRevision(IDRV),
  Seq       INTEGER NOT NULL,
  Reference TEXT NOT NULL,
  Year      TEXT,
  PRIMARY KEY (IDRV, Seq)
);

CREATE TABLE IF NOT EXISTS P66_ParamAlert (
  IDAL       INTEGER PRIMARY KEY,
  ReviewDate TEXT NOT NULL,
  Severity   TEXT NOT NULL CHECK (Severity IN ('high','medium','low')),
  Title      TEXT NOT NULL,
  Context    TEXT,
  Reported   TEXT,
  Adopted    TEXT,
  Body       TEXT,
  Url        TEXT
);

CREATE TABLE IF NOT EXISTS P67_ParamAlertParam (
  IDAL INTEGER NOT NULL REFERENCES P66_ParamAlert(IDAL),
  IDCP TEXT NOT NULL REFERENCES P30_ControlParam(IDCP),
  PRIMARY KEY (IDAL, IDCP)
);

CREATE TABLE IF NOT EXISTS P69_ParamRangeAccept (
  IDRV       INTEGER PRIMARY KEY REFERENCES P64_ParamRevision(IDRV),
  IDCP       TEXT NOT NULL REFERENCES P30_ControlParam(IDCP),
  Field      TEXT NOT NULL CHECK (Field IN ('min','mf','max')),
  Value      REAL NOT NULL,
  AcceptedAt TEXT NOT NULL,
  AcceptedBy TEXT NOT NULL,
  UNIQUE (IDCP, Field)
);

CREATE TABLE IF NOT EXISTS P68_ParamReviewNote (
  ReviewDate TEXT NOT NULL,
  Kind       TEXT NOT NULL CHECK (Kind IN ('note','history')),
  Seq        INTEGER NOT NULL,
  Body       TEXT NOT NULL,
  PRIMARY KEY (ReviewDate, Kind, Seq)
);
"""

DDL_USER_011 = """
CREATE TABLE IF NOT EXISTS D10_MaintenanceScenario (
  IDMS            INTEGER PRIMARY KEY,
  IDA             INTEGER NOT NULL UNIQUE REFERENCES D06_Analysis(IDA),
  MaintenanceMode TEXT NOT NULL DEFAULT 'Sim'
                  CHECK (MaintenanceMode IN ('Sim','Sim Bat','Não')),
  Scenario        TEXT NOT NULL DEFAULT 'REFERENCE' CHECK (Scenario IN ('REFERENCE','USER')),
  VehicleLifeKm   REAL CHECK (VehicleLifeKm IS NULL OR VehicleLifeKm > 0),
  BatteryLifeKm   REAL CHECK (BatteryLifeKm IS NULL OR BatteryLifeKm > 0),
  Author          TEXT,
  ChangedAt       TEXT
);

CREATE TABLE IF NOT EXISTS D10_Item (
  IDMS       INTEGER NOT NULL REFERENCES D10_MaintenanceScenario(IDMS),
  IDMI       TEXT NOT NULL REFERENCES P31_MaintenanceItem(IDMI),
  IntervalKm REAL CHECK (IntervalKm IS NULL OR IntervalKm > 0),
  Active     INTEGER NOT NULL DEFAULT 1 CHECK (Active IN (0,1)),
  PRIMARY KEY (IDMS, IDMI)
);

CREATE TABLE IF NOT EXISTS D13_UserRecipe (
  IDVMRU     TEXT PRIMARY KEY,
  DsVMRU     TEXT NOT NULL,
  IDVMRBase  TEXT NOT NULL REFERENCES P15_VehicleMaterialRecipe(IDVMR),
  IDVPT      TEXT NOT NULL REFERENCES P12_Powertrain(IDVPT),
  IDVDT      TEXT NOT NULL,
  IDVS       TEXT NOT NULL,
  Author     TEXT,
  CreatedAt  TEXT,
  UpdatedAt  TEXT NOT NULL,
  NotesU     TEXT
);

CREATE TABLE IF NOT EXISTS D14_UserMaterialShare (
  IDVMRU    TEXT NOT NULL REFERENCES D13_UserRecipe(IDVMRU),
  IDGG      TEXT NOT NULL REFERENCES P04_GreetGroup(IDGG),
  IDM       TEXT NOT NULL REFERENCES P09_Material(IDM),
  MshareGG  REAL NOT NULL CHECK (MshareGG >= 0),
  SourceU   TEXT,
  ChangedBy TEXT,
  ChangedAt TEXT,
  PRIMARY KEY (IDVMRU, IDGG, IDM)
);

CREATE TABLE IF NOT EXISTS D15_UserBatteryModel (
  IDBMdU    TEXT PRIMARY KEY,
  DsBMdU    TEXT NOT NULL,
  IDBMdBase TEXT NOT NULL REFERENCES P19_BatteryModel(IDBMd),
  IDVPT     TEXT REFERENCES P12_Powertrain(IDVPT),
  IDBTe     TEXT REFERENCES P18_BatteryTechnology(IDBTe),
  RefEnergy REAL,
  RefPower  REAL,
  RefWeight REAL,
  Origin    TEXT NOT NULL DEFAULT 'Own',
  Author    TEXT,
  CreatedAt TEXT,
  UpdatedAt TEXT
);

CREATE TABLE IF NOT EXISTS D16_UserBatteryShare (
  IDBMdU     TEXT NOT NULL REFERENCES D15_UserBatteryModel(IDBMdU),
  IDGG       TEXT NOT NULL REFERENCES P04_GreetGroup(IDGG),
  IDM        TEXT NOT NULL REFERENCES P09_Material(IDM),
  BMshareGG  REAL NOT NULL CHECK (BMshareGG >= 0),
  PRIMARY KEY (IDBMdU, IDGG, IDM)
);

CREATE TABLE IF NOT EXISTS D17_UserAssemblyVersion (
  IDAPVU             TEXT PRIMARY KEY,
  DsAPVU             TEXT NOT NULL,
  Method             TEXT NOT NULL CHECK (Method IN ('fixed','from_EF','process')),
  FixedGHGPerVehicle REAL CHECK (FixedGHGPerVehicle IS NULL OR FixedGHGPerVehicle >= 0),
  Origin             TEXT NOT NULL DEFAULT 'Own',
  Author             TEXT,
  CreatedAt          TEXT,
  UpdatedAt          TEXT,
  CHECK (Method <> 'fixed' OR FixedGHGPerVehicle IS NOT NULL)
);

CREATE TABLE IF NOT EXISTS D18_UserAssemblyEnergy (
  IDAPVU           TEXT    NOT NULL REFERENCES D17_UserAssemblyVersion(IDAPVU),
  IDAP             INTEGER NOT NULL REFERENCES P21_AssemblyProcess(IDAP),
  IDFuel           TEXT    NOT NULL REFERENCES P24_EnergyCarrier(IDFuel),
  EnergyPerVehicle REAL    NOT NULL CHECK (EnergyPerVehicle >= 0),
  FuelShare        REAL    NOT NULL CHECK (FuelShare BETWEEN 0 AND 1),
  PRIMARY KEY (IDAPVU, IDAP, IDFuel)
);

CREATE TABLE IF NOT EXISTS D19_EFChangeLog (
  IDLog     INTEGER PRIMARY KEY AUTOINCREMENT,
  IDEFV     TEXT NOT NULL,
  IDM       TEXT NOT NULL,
  Action    TEXT NOT NULL CHECK (Action IN ('edit','override','restore','remove','import')),
  OldEF     REAL,
  NewEF     REAL,
  Author    TEXT,
  ChangedAt TEXT NOT NULL,
  Reason    TEXT
);

CREATE TABLE IF NOT EXISTS D22_FormatSetting (
  SettingKey   TEXT PRIMARY KEY,
  SettingValue TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS D20_UserMassParamVersion (
  IDMPVU    TEXT PRIMARY KEY,
  DsMPVU    TEXT NOT NULL,
  IDMPVBase INTEGER NOT NULL REFERENCES P05_MassParamVersion(IDMPV),
  Origin    TEXT NOT NULL DEFAULT 'Own',
  Author    TEXT,
  CreatedAt TEXT,
  NotesMPV  TEXT
);

CREATE TABLE IF NOT EXISTS D21_UserMassParam (
  IDMPVU    TEXT    NOT NULL REFERENCES D20_UserMassParamVersion(IDMPVU),
  IDSG      INTEGER NOT NULL REFERENCES P02_VehicleSubgroup(IDSG),
  Beta      REAL,
  GCR       REAL CHECK (GCR IS NULL OR GCR > 0),
  utGCR     TEXT,
  MR        REAL CHECK (MR IS NULL OR MR >= 0),
  fLM       REAL CHECK (fLM IS NULL OR fLM >= 0),
  Reference TEXT,
  ChangedBy TEXT,
  ChangedAt TEXT,
  PRIMARY KEY (IDMPVU, IDSG)
);
"""

DDL_CALC_011 = """
CREATE TABLE IF NOT EXISTS C15_Replacement (
  RunID      TEXT    NOT NULL REFERENCES D09_Run(RunID),
  IDA        INTEGER NOT NULL,
  IDCase     INTEGER NOT NULL,
  IDMI       TEXT    NOT NULL REFERENCES P31_MaintenanceItem(IDMI),
  EventIndex INTEGER NOT NULL CHECK (EventIndex >= 1),
  EventKm    REAL    NOT NULL,
  GHGkg      REAL    NOT NULL,
  PRIMARY KEY (RunID, IDCase, IDMI, EventIndex),
  FOREIGN KEY (IDA, IDCase) REFERENCES D07_AnalysisVehicle(IDA, IDCase)
);

CREATE TABLE IF NOT EXISTS C16_EndOfLife (
  RunID         TEXT    NOT NULL REFERENCES D09_Run(RunID),
  IDA           INTEGER NOT NULL,
  IDCase        INTEGER NOT NULL,
  EoLMethod     TEXT    NOT NULL
                CHECK (EoLMethod IN ('GLIDER_BATTERY','AGGREGATE_VEHICLE','EXCLUDED')),
  GliderMassKg  REAL,
  BatteryKWh    REAL,
  FactorGlider  REAL,
  FactorBattery REAL,
  FactorVehicle REAL,
  GHGEoL        REAL    NOT NULL,
  PRIMARY KEY (RunID, IDCase),
  FOREIGN KEY (IDA, IDCase) REFERENCES D07_AnalysisVehicle(IDA, IDCase)
);

CREATE TABLE IF NOT EXISTS C34_MassValidation (
  RunID                 TEXT    NOT NULL REFERENCES D09_Run(RunID),
  IDA                   INTEGER NOT NULL,
  IDCase                INTEGER NOT NULL,
  IDV                   INTEGER NOT NULL,
  IDEA                  INTEGER NOT NULL,
  MassBasis             TEXT,
  DeclaredMassKg        REAL,
  CalculatedMassKg      REAL    NOT NULL,
  DiffKg                REAL,
  DiffPct               REAL,
  AdjustmentKg          REAL    NOT NULL DEFAULT 0,
  ResidualKg            REAL,
  DeclaredSource        TEXT,
  BodyShare             REAL CHECK (BodyShare IS NULL OR BodyShare BETWEEN 0 AND 1),
  BodyShareEstimated    REAL CHECK (BodyShareEstimated IS NULL
                                    OR BodyShareEstimated BETWEEN 0 AND 1),
  BodyShareReference    REAL CHECK (BodyShareReference IS NULL
                                    OR BodyShareReference BETWEEN 0 AND 1),
  BodyChassisMassBefore REAL,
  BodyChassisMassAfter  REAL,
  PRIMARY KEY (RunID, IDCase),
  FOREIGN KEY (IDA, IDCase) REFERENCES D07_AnalysisVehicle(IDA, IDCase)
);

CREATE TABLE IF NOT EXISTS C35_VehicleLifeStage (
  RunID      TEXT    NOT NULL REFERENCES D09_Run(RunID),
  IDA        INTEGER NOT NULL,
  IDCase     INTEGER NOT NULL,
  IDV        INTEGER NOT NULL,
  Stage      TEXT    NOT NULL
             CHECK (Stage IN ('INITIAL_PRODUCTION','LIFETIME_REPLACEMENTS','END_OF_LIFE')),
  SubStage   TEXT    NOT NULL DEFAULT '',
  GHGkg      REAL    NOT NULL,
  SourceCell TEXT,
  Method     TEXT,
  Note       TEXT,
  PRIMARY KEY (RunID, IDCase, Stage, SubStage),
  FOREIGN KEY (IDA, IDCase) REFERENCES D07_AnalysisVehicle(IDA, IDCase)
);
"""

#: Tabelas de parametros do B1, pais primeiro.
PARAM_TABLES_011 = ["P31_MaintenanceItem", "P31b_MaintenancePartShare",
                    "P32_CorrectiveMaintenance", "P61_BRRouteFactor",
                    "P62_BRRouteShare", "P63_RecipeBodyChassisMass",
                    "P64_ParamRevision", "P65_ParamRevisionSource",
                    "P66_ParamAlert", "P67_ParamAlertParam", "P68_ParamReviewNote",
                    "P69_ParamRangeAccept"]

#: Tabelas de parametros que so informam (revisao periodica dos parametros): nao entram
#: no calculo e por isso ficam fora do ParamBaseHash. Uma revisao nova nao muda a
#: identidade da base nem invalida rodadas congeladas.
EDITORIAL_TABLES = (# 0.12: o dicionario de dados so descreve as tabelas; regenerado a cada
                    # versao por tools/load_dictionary.py (mesma fonte de docs/13). Saiu do
                    # hash uma vez, na 0.12.0 (decisao de 03/12/2026).
                    "P01_DataDictionary",
                    "P64_ParamRevision", "P65_ParamRevisionSource",
                    "P66_ParamAlert", "P67_ParamAlertParam", "P68_ParamReviewNote",
                    "P69_ParamRangeAccept",
                    # B2: dados de mercado importados (so a tela do master e a referencia
                    # ponderada os leem; ver docs/11).
                    "P48_MarketSalesEdition", "P47_MarketSales", "P60_FleetLicensingTotal",
                    "P70_ReferenceSegment", "P71_FleetEstimate",
                    "P72_FleetLicensingByPowertrain",
                    # 0.12 (03/12/2026): o PBEV vira dado de mercado como a FENABRAVE. O master
                    # grava edicoes novas e associa os veiculos (T39); nenhuma conta le estas
                    # tabelas (o que entra na conta e o veiculo de mercado, P26/P27). Saem do
                    # hash na mesma versao que a P01.
                    "P36_PBEVEdition", "P28_PBEVRecord", "P55_PBEVRecordValue",
                    "P50_MarketVehiclePBEV", "P73_PBEVAssociation",
                    # 0.12 (06/12/2026): a tabela adotada no aplicativo de cada biblioteca
                    "P74_AdoptedEdition")

#: Tabelas do usuario do B1, pais primeiro.
USER_TABLES_011 = ["D10_MaintenanceScenario", "D10_Item", "D13_UserRecipe",
                   "D14_UserMaterialShare", "D15_UserBatteryModel",
                   "D16_UserBatteryShare", "D17_UserAssemblyVersion",
                   "D18_UserAssemblyEnergy", "D19_EFChangeLog",
                   "D20_UserMassParamVersion", "D21_UserMassParam", "D22_FormatSetting"]

#: Tabelas de resultado do B1.
CALC_TABLES_011 = ["C15_Replacement", "C16_EndOfLife", "C34_MassValidation",
                   "C35_VehicleLifeStage"]

#: Tudo o que a 0.11 cria.
TABLES_011 = PARAM_TABLES_011 + USER_TABLES_011 + CALC_TABLES_011

# ==========================================================================
# SCHEMA 0.12 -- Bloco B2: importacoes e veiculos de referencia
# ==========================================================================
# Documento de referencia: docs/11-dicionario-de-dados-b2.md.
# Bloco S15: P47 licenciamentos por modelo (FENABRAVE), P48 edicoes, P60 totais de
# licenciamento (ANFAVEA), P70 segmentos que compoem cada veiculo de referencia.
# As edicoes do PBEV continuam em P36, P28 e P55 (Fase A).
# --------------------------------------------------------------------------
DDL_PARAMS_012 = """
CREATE TABLE IF NOT EXISTS P48_MarketSalesEdition (
  IDMSE        TEXT PRIMARY KEY,
  SourceName   TEXT NOT NULL CHECK (SourceName IN ('FENABRAVE')),
  PeriodKind   TEXT NOT NULL CHECK (PeriodKind IN ('YTD','Month','Range')),
  PeriodStart  TEXT,
  PeriodEnd    TEXT NOT NULL,
  EditionRef   TEXT,
  SourceMSE    TEXT NOT NULL,
  PublishedAt  DATE,
  ImportedAt   TEXT,
  RecordCount  INTEGER,
  IsAdopted    INTEGER NOT NULL DEFAULT 0 CHECK (IsAdopted IN (0,1)),
  NotesMSE     TEXT
);

CREATE TABLE IF NOT EXISTS P47_MarketSales (
  IDMS               INTEGER PRIMARY KEY,
  IDMSE              TEXT NOT NULL REFERENCES P48_MarketSalesEdition(IDMSE),
  SalesClass         TEXT NOT NULL CHECK (SalesClass IN ('V','CL')),
  Ranking            INTEGER,
  Brand              TEXT NOT NULL,
  Model              TEXT NOT NULL,
  MatchKey           TEXT NOT NULL,
  UnitsSource        INTEGER NOT NULL CHECK (UnitsSource >= 0),
  UnitsAdopted       INTEGER NOT NULL CHECK (UnitsAdopted >= 0),
  IDMV               INTEGER REFERENCES P26_MarketVehicle(IDMV),
  AdjustmentNote     TEXT,
  SheetRow           INTEGER,
  UnitsReported      INTEGER,
  UnitsPrevious      INTEGER,
  UnitsPBEV          INTEGER,
  SplitMethod        TEXT,
  SplitBasis         TEXT
);

CREATE TABLE IF NOT EXISTS P60_FleetLicensingTotal (
  IDFL          INTEGER PRIMARY KEY,
  SourceName    TEXT NOT NULL CHECK (SourceName IN ('ANFAVEA','FENABRAVE')),
  SourceEdition TEXT NOT NULL,
  RefYear       INTEGER NOT NULL,
  VehicleClass  TEXT NOT NULL CHECK (VehicleClass IN ('LightVehicles','Automobiles',
                                     'LightCommercials','Trucks','Buses','Total')),
  Units         INTEGER NOT NULL CHECK (Units >= 0),
  IsAdopted     INTEGER NOT NULL DEFAULT 0 CHECK (IsAdopted IN (0,1)),
  SourceFL      TEXT NOT NULL,
  NotesFL       TEXT
);

CREATE TABLE IF NOT EXISTS P71_FleetEstimate (
  IDFE          INTEGER PRIMARY KEY,
  SourceName    TEXT NOT NULL CHECK (SourceName IN ('ANFAVEA')),
  SourceEdition TEXT NOT NULL,
  RefYear       INTEGER NOT NULL,
  VehicleClass  TEXT NOT NULL CHECK (VehicleClass IN ('Automobiles','LightCommercials',
                                     'Trucks','Buses','Total')),
  Units         INTEGER NOT NULL CHECK (Units >= 0),
  IsAdopted     INTEGER NOT NULL DEFAULT 0 CHECK (IsAdopted IN (0,1)),
  SourceFE      TEXT NOT NULL,
  NotesFE       TEXT
);

CREATE TABLE IF NOT EXISTS P72_FleetLicensingByPowertrain (
  IDFP          INTEGER PRIMARY KEY,
  SourceName    TEXT NOT NULL CHECK (SourceName IN ('ANFAVEA','i3EF')),
  SourceEdition TEXT NOT NULL,
  SourceTable   TEXT NOT NULL,
  RefYear       INTEGER NOT NULL,
  VehicleClass  TEXT NOT NULL CHECK (VehicleClass IN ('Automobiles','LightCommercials',
                                     'Trucks','Buses')),
  Dimension     TEXT NOT NULL CHECK (Dimension IN ('Fuel','Electrified','Displacement')),
  Category      TEXT NOT NULL,
  Units         INTEGER NOT NULL CHECK (Units >= 0),
  IsAdopted     INTEGER NOT NULL DEFAULT 1 CHECK (IsAdopted IN (0,1)),
  NotesFP       TEXT
);

CREATE TABLE IF NOT EXISTS P73_PBEVAssociation (
  IDMV       INTEGER NOT NULL REFERENCES P26_MarketVehicle(IDMV),
  IDPBE      TEXT    NOT NULL REFERENCES P36_PBEVEdition(IDPBE),
  IDPBR      INTEGER REFERENCES P28_PBEVRecord(IDPBR),
  LinkOrigin TEXT    NOT NULL CHECK (LinkOrigin IN ('Workbook','Previous','Suggested',
                                                     'Master')),
  Similarity REAL CHECK (Similarity IS NULL OR Similarity BETWEEN 0 AND 1),
  LinkedAt   TEXT,
  NotesLink  TEXT,
  AlertLink  TEXT,
  PRIMARY KEY (IDMV, IDPBE)
);

CREATE TABLE IF NOT EXISTS P74_AdoptedEdition (
  Source       TEXT PRIMARY KEY CHECK (Source IN ('FENABRAVE','PBEV')),
  IDEdition    TEXT NOT NULL,
  AdoptedAt    TEXT,
  NotesAdopted TEXT
);

CREATE TABLE IF NOT EXISTS P70_ReferenceSegment (
  IDRS      INTEGER PRIMARY KEY,
  IDVC      TEXT REFERENCES P29_VehicleCategory(IDVC),
  IDVDT     TEXT NOT NULL,
  IDVS      TEXT NOT NULL,
  FuelGroup TEXT NOT NULL CHECK (FuelGroup IN ('EG','D','X')),
  IDVPT     TEXT NOT NULL DEFAULT 'ICEV',
  SheetRow  INTEGER,
  NotesRS   TEXT,
  Origin    TEXT NOT NULL DEFAULT 'Workbook' CHECK (Origin IN ('Workbook','Master'))
);
"""

#: Tabelas de parametros do B2, pais primeiro.
PARAM_TABLES_012 = ["P48_MarketSalesEdition", "P47_MarketSales", "P60_FleetLicensingTotal",
                    "P70_ReferenceSegment", "P71_FleetEstimate", "P72_FleetLicensingByPowertrain"]
#: Tabelas do B2 gravadas so pelo master (nao recarregadas de CSV por tools/load_b2.py).
MASTER_TABLES_012 = ["P73_PBEVAssociation", "P74_AdoptedEdition"]
TABLES_012 = PARAM_TABLES_012 + MASTER_TABLES_012


#: S16: colunas de divisao por motorizacao em P47 (decisao 9, 22/11/2026) e, em 23/11, os
#: semitotais do informativo (V e CL) em P48, para conferir com o adotado.
COLUMNS_012B = [("P47_MarketSales", "UnitsReported", "INTEGER"),
                ("P47_MarketSales", "UnitsPrevious", "INTEGER"),
                ("P47_MarketSales", "UnitsPBEV", "INTEGER"),
                ("P47_MarketSales", "SplitMethod", "TEXT"),
                ("P47_MarketSales", "SplitBasis", "TEXT"),
                ("P48_MarketSalesEdition", "BulletinUnitsV", "INTEGER"),
                ("P48_MarketSalesEdition", "BulletinUnitsCL", "INTEGER"),
                ("P26_MarketVehicle", "IsPending",
                 "INTEGER NOT NULL DEFAULT 0 CHECK (IsPending IN (0,1))"),
                ("P70_ReferenceSegment", "Origin",
                 "TEXT NOT NULL DEFAULT 'Workbook' CHECK (Origin IN ('Workbook','Master'))"),
                ("P36_PBEVEdition", "TitlePBE", "TEXT")]


def apply_012(conn: sqlite3.Connection) -> list[str]:
    """S15/S16 -- cria as tabelas do B2 e acrescenta as colunas da divisao por motorizacao.

    Nao altera os dados dos parametros; pode ser repetido. A P60 da primeira versao do B2
    (sem SourceEdition) e recriada: e tabela editorial recarregada por tools/load_b2.py.
    """
    antes = table_names(conn)
    msgs: list[str] = []
    if "P60_FleetLicensingTotal" in antes:
        cols = {r[1] for r in conn.execute("PRAGMA table_info(P60_FleetLicensingTotal)")}
        if "SourceEdition" not in cols:
            conn.execute("DROP TABLE P60_FleetLicensingTotal")
            msgs.append("recriada P60_FleetLicensingTotal")
    if "P72_FleetLicensingByPowertrain" in antes:
        sql = conn.execute("SELECT sql FROM sqlite_master WHERE name = "
                           "'P72_FleetLicensingByPowertrain'").fetchone()[0]
        if "'i3EF'" not in sql:        # P72 do B2b aceitava so ANFAVEA; recarregada pelo load_b2
            conn.execute("DROP TABLE P72_FleetLicensingByPowertrain")
            msgs.append("recriada P72_FleetLicensingByPowertrain")
    if "P73_PBEVAssociation" in antes:
        sql = conn.execute("SELECT sql FROM sqlite_master WHERE name = "
                           "'P73_PBEVAssociation'").fetchone()[0]
        if "'Previous'" not in sql:     # P73 do primeiro B2f: refeita guardando as linhas
            conn.execute("ALTER TABLE P73_PBEVAssociation RENAME TO _P73_antiga")
            conn.executescript(DDL_PARAMS_012)
            conn.execute("INSERT INTO P73_PBEVAssociation (IDMV, IDPBE, IDPBR, LinkOrigin, "
                         "Similarity, LinkedAt, NotesLink) SELECT IDMV, IDPBE, IDPBR, "
                         "LinkOrigin, Similarity, LinkedAt, NotesLink FROM _P73_antiga")
            conn.execute("DROP TABLE _P73_antiga")
            msgs.append("refeita P73_PBEVAssociation (origem Previous e alerta)")
    conn.executescript(DDL_PARAMS_012)
    for tabela, coluna, decl in COLUMNS_012B:
        cols = {r[1] for r in conn.execute(f"PRAGMA table_info({tabela})")}
        if coluna not in cols:
            conn.execute(f"ALTER TABLE {tabela} ADD COLUMN {coluna} {decl}")
            msgs.append(f"coluna {tabela}.{coluna}")
    dic_p26 = ([] if "P01_DataDictionary" not in antes else [r[0] for r in conn.execute(
        "SELECT ColumnName FROM P01_DataDictionary WHERE IDTable = 'P26'")])
    if dic_p26 and "IsPending" not in dic_p26:
        # a coluna entra no dicionario (o teste de cobertura exige), mas essa linha fica fora
        # do ParamBaseHash (param_base_hash), que nao muda com o B2
        ordem = conn.execute("SELECT MAX(ColumnOrder) FROM P01_DataDictionary WHERE "
                             "IDTable = 'P26'").fetchone()[0] + 1
        conn.execute(
            "INSERT INTO P01_DataDictionary (IDTable, ColumnName, ColumnOrder, SQLType, KeyRole, "
            "Required, DsColumnName, ParamClass, TableName) VALUES ('P26', 'IsPending', ?, "
            "'INTEGER', '-', 1, 'Veículo incluído pelo Master a partir de um boletim, ainda sem "
            "parâmetros (1) ou completo (0)', 'Dsc', 'veículos de mercado')", (ordem,))
        msgs.append("dicionario P26.IsPending")
    return msgs + [f"criada {n}" for n in TABLES_012 if n not in antes]


_ORIGIN = "CHECK (Origin IN ('Typed','Published','Own'))"
_EFV_SOURCE = [("SourceDocTitle", "TEXT"), ("SourceInstitution", "TEXT"),
               ("SourceEdition", "TEXT"), ("SourceURL", "TEXT"),
               ("SourceAccessDate", "TEXT"), ("ImportFile", "TEXT"),
               ("ImportHash", "TEXT"), ("ImportedBy", "TEXT"), ("ImportedAt", "TEXT")]

#: Colunas que a 0.11 acrescenta a tabelas ja existentes: (tabela, coluna, declaracao).
COLUMNS_011 = (
    [("P02_VehicleSubgroup", "IDVPGC", "INTEGER REFERENCES P54_MarketParam(IDMP)"),
     ("P02_VehicleSubgroup", "SourceRow", "INTEGER"),
     ("P02_VehicleSubgroup", "NotesSG", "TEXT"),
     ("P10_EFVersion", "Origin", f"TEXT NOT NULL DEFAULT 'Typed' {_ORIGIN}")]
    + [("P10_EFVersion", c, d) for c, d in _EFV_SOURCE]
    + [("D04_UserEFVersion", "Origin", f"TEXT NOT NULL DEFAULT 'Own' {_ORIGIN}")]
    + [("D04_UserEFVersion", c, d) for c, d in _EFV_SOURCE]
    + [("P11_EmissionFactor", "Route", "TEXT"), ("P11_EmissionFactor", "Region", "TEXT"),
       ("P11_EmissionFactor", "RefYear", "INTEGER"), ("P11_EmissionFactor", "EFLow", "REAL"),
       ("P11_EmissionFactor", "EFHigh", "REAL"),
       ("P16_MaterialShare", "MshareRaw", "REAL"),
       ("D05_UserEmissionFactor", "Author", "TEXT"),
       ("D05_UserEmissionFactor", "ChangedAt", "TEXT"),
       ("D05_UserEmissionFactor", "Reason", "TEXT"),
       ("C02_MassByGroup", "EstimatedMassKg", "REAL"),
       ("C02_MassByGroup", "CalibrationKg", "REAL NOT NULL DEFAULT 0"),
       ("C02_MassByGroup", "FinalMassKg", "REAL"),
       ("C34_MassValidation", "BodyShareEstimated", "REAL CHECK (BodyShareEstimated IS NULL OR "
        "BodyShareEstimated BETWEEN 0 AND 1)"),
       ("C34_MassValidation", "BodyShareReference", "REAL CHECK (BodyShareReference IS NULL OR "
        "BodyShareReference BETWEEN 0 AND 1)"),
       ("D07_AnalysisVehicle", "DeclaredMassKg", "REAL CHECK (DeclaredMassKg IS NULL OR "
        "DeclaredMassKg > 0)"),
       ("D07_AnalysisVehicle", "MassAdjustmentKg", "REAL NOT NULL DEFAULT 0"),
       ("D07_AnalysisVehicle", "MassBodyShare", "REAL CHECK (MassBodyShare IS NULL OR "
        "MassBodyShare BETWEEN 0 AND 1)"),
       ("D07_AnalysisVehicle", "DeclaredSource", "TEXT"),
       ("D07_AnalysisVehicle", "MassCalibrationMode", "TEXT CHECK (MassCalibrationMode IS NULL OR "
        "MassCalibrationMode IN ('ON','OFF'))"),
       ("D06_Analysis", "EoLMethod", "TEXT NOT NULL DEFAULT 'GLIDER_BATTERY' "
        "CHECK (EoLMethod IN ('GLIDER_BATTERY','AGGREGATE_VEHICLE','EXCLUDED'))")]
)


def apply_011(conn: sqlite3.Connection) -> list[str]:
    """S14 -- aplica os blocos S11 a S13 e as colunas novas. Nao altera dados.

    Devolve o que foi feito, para o log da migracao.
    """
    feito: list[str] = []
    antes = table_names(conn)
    conn.executescript(DDL_PARAMS_011)
    conn.executescript(DDL_USER_011)
    conn.executescript(DDL_CALC_011)
    for nome in TABLES_011:
        if nome not in antes:
            feito.append(f"criada {nome}")
    for tabela, coluna, decl in COLUMNS_011:
        if tabela not in antes:
            continue
        existentes = {r[1] for r in conn.execute(f"PRAGMA table_info({tabela})")}
        if coluna not in existentes:
            conn.execute(f"ALTER TABLE {tabela} ADD COLUMN {coluna} {decl}")
            feito.append(f"{tabela}: coluna {coluna}")
    feito.extend(relax_d05(conn))
    feito.extend(relax_d02_d06(conn))
    return feito


def relax_d05(conn: sqlite3.Connection) -> list[str]:
    """Recria D05 sem a chave estrangeira para D04 (decisao 11, 19/11/2026).

    O SQLite nao remove uma chave de tabela existente; por isso a tabela e
    recriada com as mesmas colunas e linhas, e a visao EF_Effective acompanha.
    Nao faz nada se D05 nao existe ou ja esta sem a chave.
    """
    if "D05_UserEmissionFactor" not in table_names(conn):
        return []
    if not any(r[2] == "D04_UserEFVersion"
               for r in conn.execute("PRAGMA foreign_key_list(D05_UserEmissionFactor)")):
        return []
    colunas = ", ".join(r[1] for r in conn.execute("PRAGMA table_info(D05_UserEmissionFactor)"))
    conn.commit()
    conn.execute("PRAGMA foreign_keys = OFF")
    try:
        conn.execute("DROP VIEW IF EXISTS EF_Effective")
        conn.execute("ALTER TABLE D05_UserEmissionFactor RENAME TO D05_old")
        conn.executescript(
            "CREATE TABLE D05_UserEmissionFactor ("
            " IDM TEXT NOT NULL REFERENCES P09_Material(IDM), IDEFV TEXT NOT NULL,"
            " EF REAL NOT NULL CHECK (EF >= 0), EFnotes TEXT, PRIMARY KEY (IDM, IDEFV));")
        for coluna in ("Author", "ChangedAt", "Reason"):
            conn.execute(f"ALTER TABLE D05_UserEmissionFactor ADD COLUMN {coluna} TEXT")
        conn.execute(f"INSERT INTO D05_UserEmissionFactor ({colunas}) "
                     f"SELECT {colunas} FROM D05_old")
        conn.execute("DROP TABLE D05_old")
        conn.executescript(DDL_VIEWS)
        conn.commit()
    finally:
        conn.execute("PRAGMA foreign_keys = ON")
    return ["D05_UserEmissionFactor: chave para D04 removida"]


# ==========================================================================
# SCHEMA 0.13 -- Bloco B3: M3, energia e dimensionamento
# ==========================================================================
# Documento de referencia: docs/15-dicionario-de-dados-b3.md (passo 2 do metodo),
# que detalha a especificacao EspecificacaoB3_EnergiaEDimensionamento (pasta Documentacao).
#
#   S17 parametros do B3 (P37 a P40): ciclos de teste, normas e regras por motorizacao.
#       Entram no ParamBaseHash: o calculo de energia e de dimensionamento os le.
#   S18 resultados do B3 (C17 a C22), por rodada congelada, como C15 e C16.
#   S19 apply_013: cria S17 e S18. Os parametros novos do M3 sao linhas de P30
#       (data/csv/fase_a/P30_ControlParam.energia.csv), nao colunas novas.

# --------------------------------------------------------------------------
# BLOCO S17 -- Parametros do B3
# --------------------------------------------------------------------------
DDL_PARAMS_013 = """
CREATE TABLE IF NOT EXISTS P37_TestCycle (
  IDTC        TEXT PRIMARY KEY,
  DsTC        TEXT NOT NULL,
  Kind        TEXT NOT NULL CHECK (Kind IN ('Urban','Road','Combined')),
  DurationS   INTEGER NOT NULL CHECK (DurationS > 0),
  DistanceKm  REAL NOT NULL CHECK (DistanceKm > 0),
  SourceSheet TEXT,
  SourceRange TEXT,
  SpeedSource TEXT,
  Reference   TEXT,
  NotesTC     TEXT
);

CREATE TABLE IF NOT EXISTS P38_TestCyclePoint (
  IDTC     TEXT NOT NULL REFERENCES P37_TestCycle(IDTC),
  Second   INTEGER NOT NULL CHECK (Second >= 1),
  SpeedKmh REAL NOT NULL CHECK (SpeedKmh >= 0),
  AccelMs2 REAL NOT NULL,
  PRIMARY KEY (IDTC, Second)
);

CREATE TABLE IF NOT EXISTS P39_TestNorm (
  IDTN       TEXT NOT NULL CHECK (IDTN IN ('NBR','EPA','NEDC','WLTC')),
  IDTC       TEXT NOT NULL REFERENCES P37_TestCycle(IDTC),
  SeqTN      INTEGER NOT NULL CHECK (SeqTN >= 1),
  Weight     REAL NOT NULL CHECK (Weight > 0 AND Weight <= 1),
  WeightIDCP TEXT REFERENCES P30_ControlParam(IDCP),
  DsTN       TEXT NOT NULL,
  PRIMARY KEY (IDTN, IDTC)
);

CREATE TABLE IF NOT EXISTS P40_PowertrainSystem (
  IDVPT             TEXT PRIMARY KEY REFERENCES P12_Powertrain(IDVPT),
  SeqPS             INTEGER NOT NULL,
  PathKind          TEXT NOT NULL CHECK (PathKind IN ('Combustion','Series','PlugInParallel',
                                                      'PlugInSeries','Electric')),
  EngineEffRule     TEXT CHECK (EngineEffRule IS NULL OR EngineEffRule IN ('ICEV','HEV','PHEV')),
  TransmissionIDCP  TEXT NOT NULL REFERENCES P30_ControlParam(IDCP),
  MotorEffIDCP      TEXT REFERENCES P30_ControlParam(IDCP),
  RangeExtenderIDCP TEXT REFERENCES P30_ControlParam(IDCP),
  PlugIDCP          TEXT REFERENCES P30_ControlParam(IDCP),
  RTEIDCP           TEXT REFERENCES P30_ControlParam(IDCP),
  PowerElecIDCP     TEXT REFERENCES P30_ControlParam(IDCP),
  GeneratorIDCP     TEXT REFERENCES P30_ControlParam(IDCP),
  RBUsageIDCP       TEXT REFERENCES P30_ControlParam(IDCP),
  UFIDCP            TEXT REFERENCES P30_ControlParam(IDCP),
  IdleSavingIDCP    TEXT REFERENCES P30_ControlParam(IDCP),
  AuxIDCP           TEXT REFERENCES P30_ControlParam(IDCP),
  RBInEID           INTEGER NOT NULL CHECK (RBInEID IN (0,1)),
  RBInPD            INTEGER NOT NULL CHECK (RBInPD IN (0,1)),
  ICEPowerRule      TEXT NOT NULL CHECK (ICEPowerRule IN ('Reference','Scaled','FromTraction',
                                                          'None')),
  EEPowerRule       TEXT NOT NULL CHECK (EEPowerRule IN ('Scaled','ShareOfICE','None')),
  GenPowerRule      TEXT NOT NULL CHECK (GenPowerRule IN ('EqualsEE','EqualsICE','None')),
  EEShareIDCP       TEXT REFERENCES P30_ControlParam(IDCP),
  BatteryRule       TEXT NOT NULL CHECK (BatteryRule IN ('Range','Parameter','None')),
  BatteryRangeIDCP  TEXT REFERENCES P30_ControlParam(IDCP),
  BatteryUsableIDCP TEXT REFERENCES P30_ControlParam(IDCP),
  BatteryKWhIDCP    TEXT REFERENCES P30_ControlParam(IDCP),
  TankVolumeIDCP    TEXT REFERENCES P30_ControlParam(IDCP),
  SourceCells       TEXT,
  NotesPS           TEXT,
  CHECK (BatteryRule <> 'Range' OR (BatteryRangeIDCP IS NOT NULL
                                    AND BatteryUsableIDCP IS NOT NULL)),
  CHECK (BatteryRule <> 'Parameter' OR BatteryKWhIDCP IS NOT NULL),
  CHECK (EEPowerRule <> 'ShareOfICE' OR EEShareIDCP IS NOT NULL)
);
"""

# --------------------------------------------------------------------------
# BLOCO S18 -- Resultados do B3 (por rodada congelada)
#   Run: 'EID' (consumo, inclinacao 0) ou 'PD' (potencia, rampa de dimensionamento).
#   IDTC vazio ('') = norma agregada (pesos de P39).
# --------------------------------------------------------------------------
DDL_CALC_013 = """
CREATE TABLE IF NOT EXISTS C17_CycleStatistics (
  RunID         TEXT    NOT NULL REFERENCES D09_Run(RunID),
  IDA           INTEGER NOT NULL,
  IDCase        INTEGER NOT NULL,
  IDTN          TEXT    NOT NULL,
  IDTC          TEXT    NOT NULL DEFAULT '',
  Run           TEXT    NOT NULL CHECK (Run IN ('EID','PD')),
  DistanceKm    REAL,
  TotalTimeS    REAL,
  IdleTimeS     REAL,
  AvgSpeedKmh   REAL,
  AvgDrivingSpeedKmh REAL,
  MaxSpeedKmh   REAL,
  AvgAccelMs2   REAL,
  MaxAccelMs2   REAL,
  AvgDecelMs2   REAL,
  MaxDecelMs2   REAL,
  PRIMARY KEY (RunID, IDCase, IDTN, IDTC, Run),
  FOREIGN KEY (IDA, IDCase) REFERENCES D07_AnalysisVehicle(IDA, IDCase)
);

CREATE TABLE IF NOT EXISTS C18_TractiveEnergy (
  RunID      TEXT    NOT NULL REFERENCES D09_Run(RunID),
  IDA        INTEGER NOT NULL,
  IDCase     INTEGER NOT NULL,
  IDTN       TEXT    NOT NULL,
  IDTC       TEXT    NOT NULL DEFAULT '',
  Run        TEXT    NOT NULL CHECK (Run IN ('EID','PD')),
  KineticTotal REAL,
  KineticToRB  REAL,
  KineticToForces REAL,
  ERegen     REAL,
  EEngine5F  REAL,
  EAero      REAL,
  ERolling   REAL,
  EInertia   REAL,
  EGrade     REAL,
  ETransmission REAL,
  ENetRequired REAL,
  PRIMARY KEY (RunID, IDCase, IDTN, IDTC, Run),
  FOREIGN KEY (IDA, IDCase) REFERENCES D07_AnalysisVehicle(IDA, IDCase)
);

CREATE TABLE IF NOT EXISTS C19_EnergyIntensity (
  RunID        TEXT    NOT NULL REFERENCES D09_Run(RunID),
  IDA          INTEGER NOT NULL,
  IDCase       INTEGER NOT NULL,
  IDTN         TEXT    NOT NULL,
  Run          TEXT    NOT NULL CHECK (Run IN ('EID','PD')),
  OperatingMassKg REAL NOT NULL,
  EIWheel      REAL,
  EIWheelNoRB  REAL,
  EIFromForces REAL,
  MaxPowerKW   REAL,
  AvgPowerKW   REAL,
  AvgPowerFromForcesKW REAL,
  RBImpact     REAL,
  PathEfficiency REAL,
  EnergyTankMJkm REAL,
  EnergyPlugMJkm REAL,
  EnergyWeightedMJkm REAL,
  PRIMARY KEY (RunID, IDCase, IDTN, Run),
  FOREIGN KEY (IDA, IDCase) REFERENCES D07_AnalysisVehicle(IDA, IDCase)
);

CREATE TABLE IF NOT EXISTS C20_PowerSizing (
  RunID          TEXT    NOT NULL REFERENCES D09_Run(RunID),
  IDA            INTEGER NOT NULL,
  IDCase         INTEGER NOT NULL,
  Iteration      INTEGER NOT NULL CHECK (Iteration >= 0),
  IDTN           TEXT    NOT NULL,
  RequiredPowerKW REAL,
  ReferenceMarginFactor REAL,
  ICEPowerKW     REAL,
  EEPowerKW      REAL,
  GeneratorKW    REAL,
  CombinedPowerKW REAL,
  SizingOrigin   TEXT NOT NULL CHECK (SizingOrigin IN ('Calculated','ExcelReference',
                                                       'Manufacturer')),
  PRIMARY KEY (RunID, IDCase, Iteration),
  FOREIGN KEY (IDA, IDCase) REFERENCES D07_AnalysisVehicle(IDA, IDCase)
);

CREATE TABLE IF NOT EXISTS C21_BatterySizing (
  RunID          TEXT    NOT NULL REFERENCES D09_Run(RunID),
  IDA            INTEGER NOT NULL,
  IDCase         INTEGER NOT NULL,
  Iteration      INTEGER NOT NULL CHECK (Iteration >= 0),
  BatteryRule    TEXT NOT NULL CHECK (BatteryRule IN ('Range','Parameter','None')),
  TargetRangeKm  REAL,
  EnergyPlugMJkm REAL,
  UsableFactor   REAL,
  BatteryKWh     REAL,
  ResultRangeKm  REAL,
  IDB            TEXT,
  PRIMARY KEY (RunID, IDCase, Iteration),
  FOREIGN KEY (IDA, IDCase) REFERENCES D07_AnalysisVehicle(IDA, IDCase)
);

CREATE TABLE IF NOT EXISTS C22_EqualizationLog (
  RunID          TEXT    NOT NULL REFERENCES D09_Run(RunID),
  IDA            INTEGER NOT NULL,
  IDCase         INTEGER NOT NULL,
  Iteration      INTEGER NOT NULL CHECK (Iteration >= 0),
  OperatingMassKg REAL,
  ICEPowerKW     REAL,
  EEPowerKW      REAL,
  GeneratorKW    REAL,
  BatteryKWh     REAL,
  MaxRelChange   REAL,
  Status         TEXT NOT NULL CHECK (Status IN ('Iterating','Converged','NotConverged')),
  Tolerance      REAL,
  PRIMARY KEY (RunID, IDCase, Iteration),
  FOREIGN KEY (IDA, IDCase) REFERENCES D07_AnalysisVehicle(IDA, IDCase)
);
"""

#: Tabelas de parametros do B3, pais primeiro (entram no ParamBaseHash).
PARAM_TABLES_013 = ["P37_TestCycle", "P38_TestCyclePoint", "P39_TestNorm",
                    "P40_PowertrainSystem"]
#: Tabelas de resultado do B3.
CALC_TABLES_013 = ["C17_CycleStatistics", "C18_TractiveEnergy", "C19_EnergyIntensity",
                   "C20_PowerSizing", "C21_BatterySizing", "C22_EqualizationLog"]
#: Tudo o que a 0.13 cria.
TABLES_013 = PARAM_TABLES_013 + CALC_TABLES_013


# --------------------------------------------------------------------------
# BLOCO S19 -- apply_013
# --------------------------------------------------------------------------
def apply_013(conn: sqlite3.Connection) -> list[str]:
    """Cria as tabelas do B3 (S17, S18). Nao altera dados; pode ser repetido."""
    antes = table_names(conn)
    conn.executescript(DDL_PARAMS_013)
    conn.executescript(DDL_CALC_013)
    return [f"criada {n}" for n in TABLES_013 if n not in antes]


# ==========================================================================
# SCHEMA 0.14 -- B4: fase de uso e ciclo de vida (M4)
#   S20 parametros: energeticos veiculares e misturas (P41), curvas de distancia
#       diaria (P42), valores de comparacao dos fatores (P75)
#   S21 resultados por rodada: C23 (fator de utilizacao) a C27 (emissoes acumuladas)
#   S22 apply_014. Os parametros novos do M4 sao linhas de P30
#       (data/csv/fase_a/P30_ControlParam.uso.csv), nao colunas novas.
#   P24 e P25 nao mudam: continuam sendo os energeticos e fatores da montagem,
#   ligados as listas de fatores (P10). Os energeticos do veiculo ficam em P41.
# ==========================================================================

# --------------------------------------------------------------------------
# BLOCO S20 -- Parametros do B4
# --------------------------------------------------------------------------
DDL_PARAMS_014 = """
CREATE TABLE IF NOT EXISTS P41_VehicleFuel (
  IDVF          TEXT PRIMARY KEY,
  DsVF          TEXT NOT NULL,
  SeqVF         INTEGER NOT NULL,
  Kind          TEXT NOT NULL CHECK (Kind IN ('Electricity','Liquid','Gas')),
  Role          TEXT NOT NULL CHECK (Role IN ('Single','Component','Blend')),
  UnitVF        TEXT NOT NULL CHECK (UnitVF IN ('kWh','L','Nm3')),
  MJIDCP        TEXT REFERENCES P30_ControlParam(IDCP),
  GHGIDCP       TEXT REFERENCES P30_ControlParam(IDCP),
  GHGRatioIDCP  TEXT REFERENCES P30_ControlParam(IDCP),
  GHGBaseIDVF   TEXT REFERENCES P41_VehicleFuel(IDVF),
  FossilIDVF    TEXT REFERENCES P41_VehicleFuel(IDVF),
  BioIDVF       TEXT REFERENCES P41_VehicleFuel(IDVF),
  ShareIDCP     TEXT REFERENCES P30_ControlParam(IDCP),
  EngineFamily  TEXT CHECK (EngineFamily IS NULL OR EngineFamily IN ('GE','Diesel')),
  ScenarioLabel TEXT,
  SourceCells   TEXT,
  NotesVF       TEXT,
  CHECK (Role <> 'Blend' OR (FossilIDVF IS NOT NULL AND BioIDVF IS NOT NULL
                             AND ShareIDCP IS NOT NULL)),
  CHECK (Role = 'Blend' OR MJIDCP IS NOT NULL),
  CHECK (Role = 'Blend' OR GHGIDCP IS NOT NULL OR (GHGRatioIDCP IS NOT NULL
                                                   AND GHGBaseIDVF IS NOT NULL))
);

CREATE TABLE IF NOT EXISTS P42_DailyDistanceCurve (
  IDProfile  TEXT    NOT NULL,
  Segment    INTEGER NOT NULL CHECK (Segment BETWEEN 1 AND 3),
  UpperKm    REAL,
  CoefA      REAL    NOT NULL,
  CoefB      REAL    NOT NULL,
  CoefC      REAL    NOT NULL,
  CoefK      REAL    NOT NULL,
  DsProfile  TEXT    NOT NULL,
  Reference  TEXT,
  PRIMARY KEY (IDProfile, Segment),
  CHECK (Segment = 3 OR UpperKm IS NOT NULL)
);

CREATE TABLE IF NOT EXISTS P75_FuelFactorReference (
  IDVF       TEXT NOT NULL REFERENCES P41_VehicleFuel(IDVF),
  RefSet     TEXT NOT NULL,
  MJPerUnit  REAL,
  GHGPerMJ   REAL,
  SourceRef  TEXT,
  PRIMARY KEY (IDVF, RefSet)
);
"""

# --------------------------------------------------------------------------
# BLOCO S21 -- Resultados do B4 (por rodada congelada)
#   IDVF: cenario de combustivel (P41); IsAnalysisFuel = 1 no combustivel da analise.
# --------------------------------------------------------------------------
DDL_CALC_014 = """
CREATE TABLE IF NOT EXISTS C23_UtilityFactor (
  RunID          TEXT NOT NULL PRIMARY KEY REFERENCES D09_Run(RunID),
  IDA            INTEGER NOT NULL,
  Method         TEXT NOT NULL CHECK (Method IN ('Calculated','Entered')),
  IDProfile      TEXT,
  ElectricRangeKm REAL,
  AnnualKm       REAL NOT NULL,
  DaysBelow      REAL,
  AvgBelowKm     REAL,
  AvgAboveKm     REAL,
  BRF            REAL,
  ElectricKmYear REAL,
  FuelKmYear     REAL,
  UFFullCharge   REAL,
  UF             REAL NOT NULL CHECK (UF BETWEEN 0 AND 1)
);

CREATE TABLE IF NOT EXISTS C24_UsePhaseEnergy (
  RunID            TEXT    NOT NULL REFERENCES D09_Run(RunID),
  IDA              INTEGER NOT NULL,
  IDCase           INTEGER NOT NULL,
  IDVF             TEXT    NOT NULL,
  IsAnalysisFuel   INTEGER NOT NULL CHECK (IsAnalysisFuel IN (0,1)),
  EngineEfficiency REAL,
  EnergyTankMJkm   REAL,
  EnergyPlugMJkm   REAL,
  UF               REAL,
  ElectricKmYear   REAL,
  FuelKmYear       REAL,
  KmPerUnit        REAL,
  KmPerKWh         REAL,
  FuelUnitsYear    REAL,
  KWhYear          REAL,
  FuelAutonomyKm   REAL,
  TankForTargetL   REAL,
  PRIMARY KEY (RunID, IDCase, IDVF)
);

CREATE TABLE IF NOT EXISTS C25_UsePhaseGHG (
  RunID           TEXT    NOT NULL REFERENCES D09_Run(RunID),
  IDA             INTEGER NOT NULL,
  IDCase          INTEGER NOT NULL,
  IDVF            TEXT    NOT NULL,
  FuelGPerUnit    REAL,
  ElecGPerMJ      REAL,
  FuelKgYear      REAL,
  ElecKgYear      REAL,
  UseKgYear       REAL,
  FuelGkm         REAL,
  ElecGkm         REAL,
  UseGkm          REAL,
  PRIMARY KEY (RunID, IDCase, IDVF)
);

CREATE TABLE IF NOT EXISTS C26_CradleToGrave (
  RunID           TEXT    NOT NULL REFERENCES D09_Run(RunID),
  IDA             INTEGER NOT NULL,
  IDCase          INTEGER NOT NULL,
  IDVF            TEXT    NOT NULL,
  LifespanKm      REAL    NOT NULL,
  LifespanYears   REAL    NOT NULL,
  ProductionKg    REAL,
  ReplacementsKg  REAL,
  EndOfLifeKg     REAL,
  VehicleKg       REAL,
  UseKg           REAL,
  TotalKg         REAL,
  VehicleGkm      REAL,
  UseGkm          REAL,
  TotalGkm        REAL,
  PRIMARY KEY (RunID, IDCase, IDVF)
);

CREATE TABLE IF NOT EXISTS C27_CumulativeGHG (
  RunID      TEXT    NOT NULL REFERENCES D09_Run(RunID),
  IDA        INTEGER NOT NULL,
  IDCase     INTEGER NOT NULL,
  IDVF       TEXT    NOT NULL,
  Year       INTEGER NOT NULL CHECK (Year >= 0),
  Km         REAL    NOT NULL,
  CumulativeKg REAL  NOT NULL,
  PRIMARY KEY (RunID, IDCase, IDVF, Year)
);
"""

#: Tabelas de parametros do B4, pais primeiro (entram no ParamBaseHash).
PARAM_TABLES_014 = ["P41_VehicleFuel", "P42_DailyDistanceCurve", "P75_FuelFactorReference"]
#: Tabelas de resultado do B4.
CALC_TABLES_014 = ["C23_UtilityFactor", "C24_UsePhaseEnergy", "C25_UsePhaseGHG",
                   "C26_CradleToGrave", "C27_CumulativeGHG"]
#: Tudo o que a 0.14 cria.
TABLES_014 = PARAM_TABLES_014 + CALC_TABLES_014


# --------------------------------------------------------------------------
# BLOCO S22 -- apply_014
# --------------------------------------------------------------------------
def apply_014(conn: sqlite3.Connection) -> list[str]:
    """Cria as tabelas do B4 (S20, S21). Nao altera dados; pode ser repetido."""
    antes = table_names(conn)
    conn.executescript(DDL_PARAMS_014)
    conn.executescript(DDL_CALC_014)
    return [f"criada {n}" for n in TABLES_014 if n not in antes]


# ==========================================================================
# SCHEMA 0.15 -- B5: reducao de massa (M5)
#   S23 parametros: biblioteca de materiais leves (P44, aba 3-LWP) e o mapa dos
#       materiais de carroceria e chassi no M5 (P76, M5 Lightweighting linhas 18 a 32)
#   S24 resultados por rodada: C28 (efeito por caso e material)
#   S25 apply_015. Os parametros do M5 sao linhas de P30 (X130 a X144, X122 a X128 e
#       data/csv/fase_a/P30_ControlParam.leveza.csv), nao colunas novas.
#   A escolha das substituicoes e por analise (decisao do autor de 07/12/2026): a tabela
#   D11 do plano nao foi criada. Com a reducao ligada, a equalizacao e refeita com o
#   veiculo mais leve (motor, gerador e bateria redimensionados), como a planilha.
# ==========================================================================

# --------------------------------------------------------------------------
# BLOCO S23 -- Parametros do B5
# --------------------------------------------------------------------------
DDL_PARAMS_015 = """
CREATE TABLE IF NOT EXISTS P44_LightweightMaterial (
  IDLM              TEXT PRIMARY KEY,
  SeqLM             INTEGER NOT NULL,
  MaterialType      TEXT NOT NULL,
  DsLM              TEXT NOT NULL UNIQUE,
  MaterialClass     TEXT,
  Applications      TEXT,
  YoungModulusGPa   REAL,
  YieldStrengthMPa  REAL,
  UTSMPa            REAL,
  DensityGcm3       REAL,
  MSRDesign         REAL,
  ReplacementPotential REAL,
  AreaRatio         REAL,
  WeightRatio       REAL,
  MSRStrength       REAL,
  MSRChosen         REAL,
  RecycledContent   TEXT,
  CO2ePrimary       REAL,
  CO2eRecycled      REAL,
  EnergyPrimaryMJkg REAL,
  EnergyRecycledMJkg REAL,
  CostUSDkg         REAL,
  PriceRange        TEXT,
  Composition       TEXT,
  RefIDs            TEXT,
  Authors           TEXT,
  Title             TEXT,
  Source            TEXT,
  SourceYear        TEXT,
  DOI               TEXT,
  ReviewStatus      TEXT,
  ValidationNotes   TEXT,
  RecommendedUse    TEXT,
  SourceCells       TEXT
);

CREATE TABLE IF NOT EXISTS P76_LightweightMaterialMap (
  IDM          TEXT PRIMARY KEY,
  SeqLMM       INTEGER NOT NULL,
  IDLM         TEXT NOT NULL REFERENCES P44_LightweightMaterial(IDLM),
  Role         TEXT NOT NULL CHECK (Role IN ('Replaced','Substitute','Unchanged')),
  ShareIDCP    TEXT REFERENCES P30_ControlParam(IDCP),
  MSRIDCP      TEXT REFERENCES P30_ControlParam(IDCP),
  CostIDCP     TEXT REFERENCES P30_ControlParam(IDCP),
  EFBaseIDM    TEXT,
  EFRatioIDCP  TEXT REFERENCES P30_ControlParam(IDCP),
  SourceCells  TEXT,
  NotesLMM     TEXT,
  CHECK (Role <> 'Substitute' OR (ShareIDCP IS NOT NULL AND MSRIDCP IS NOT NULL)),
  CHECK ((EFBaseIDM IS NULL) = (EFRatioIDCP IS NULL))
);
"""

# --------------------------------------------------------------------------
# BLOCO S24 -- Resultados do B5 por rodada
# --------------------------------------------------------------------------
DDL_CALC_015 = """
CREATE TABLE IF NOT EXISTS C28_LightweightingEffect (
  RunID          TEXT    NOT NULL REFERENCES D09_Run(RunID),
  IDA            INTEGER NOT NULL,
  IDCase         INTEGER NOT NULL,
  IDM            TEXT    NOT NULL,
  OriginalKg     REAL    NOT NULL,
  ReducedKg      REAL    NOT NULL,
  EF             REAL,
  OriginalGHGKg  REAL,
  ReducedGHGKg   REAL,
  CostUSDkg      REAL,
  OriginalCostUSD REAL,
  ReducedCostUSD REAL,
  PRIMARY KEY (RunID, IDCase, IDM)
);
"""

#: Tabelas de parametros do B5, pais primeiro (entram no ParamBaseHash).
PARAM_TABLES_015 = ["P44_LightweightMaterial", "P76_LightweightMaterialMap"]
#: Tabelas de resultado do B5.
CALC_TABLES_015 = ["C28_LightweightingEffect"]
#: Tudo o que a 0.15 cria.
TABLES_015 = PARAM_TABLES_015 + CALC_TABLES_015


# --------------------------------------------------------------------------
# BLOCO S25 -- apply_015
# --------------------------------------------------------------------------
def apply_015(conn: sqlite3.Connection) -> list[str]:
    """Cria as tabelas do B5 (S23, S24). Nao altera dados; pode ser repetido."""
    antes = table_names(conn)
    conn.executescript(DDL_PARAMS_015)
    conn.executescript(DDL_CALC_015)
    return [f"criada {n}" for n in TABLES_015 if n not in antes]


# ==========================================================================
# SCHEMA 0.16 -- B6: custo de ciclo de vida (M6)
#   S26 parametros: grupos de custo do preco do veiculo (P45, M6 linhas 153 a 158 e
#       230 a 234) e regras de custo por motorizacao (P46, as colunas G:L de M6
#       G188:L242 que a planilha digita). Os demais parametros do M6 sao linhas de P30
#       (secao AUC; as novas em data/csv/fase_a/P30_ControlParam.custo.csv).
#   S27 resultados por rodada: preco do veiculo (C29), fluxo de caixa anual por
#       combustivel (C30) e custo de ciclo de vida e abatimento (C31).
#   S28 apply_016. A tabela R52 do plano nao e criada: como R47 a R51, o resultado e
#       lido das tabelas C (telas, relatorio e exportacao).
#   Referencia: LCA_LV_i3ET_20261207.xlsx (M6 corrigido pelo autor em 07/12/2026).
# ==========================================================================

# --------------------------------------------------------------------------
# BLOCO S26 -- Parametros do B6
# --------------------------------------------------------------------------
DDL_PARAMS_016 = """
CREATE TABLE IF NOT EXISTS P45_CostGroup (
  IDCG         TEXT PRIMARY KEY,
  SeqCG        INTEGER NOT NULL,
  DsCG         TEXT NOT NULL,
  MassGroups   TEXT,
  Basis        TEXT NOT NULL CHECK (Basis IN ('kg','kWh')),
  CostIDCP     TEXT REFERENCES P30_ControlParam(IDCP),
  UsesLW       INTEGER NOT NULL DEFAULT 0 CHECK (UsesLW IN (0,1)),
  SourceCells  TEXT,
  NotesCG      TEXT,
  CHECK ((Basis = 'kg') = (MassGroups IS NOT NULL)),
  CHECK (Basis = 'kWh' OR CostIDCP IS NOT NULL)
);

CREATE TABLE IF NOT EXISTS P46_CostRule (
  IDVPT              TEXT PRIMARY KEY REFERENCES P12_Powertrain(IDVPT),
  SeqCR              INTEGER NOT NULL,
  DepFirstIDCP       TEXT NOT NULL REFERENCES P30_ControlParam(IDCP),
  DepRateIDCP        TEXT NOT NULL REFERENCES P30_ControlParam(IDCP),
  MaintRatioIDCP     TEXT REFERENCES P30_ControlParam(IDCP),
  BatteryPriceIDCP   TEXT REFERENCES P30_ControlParam(IDCP),
  ElecHomeIDCP       TEXT REFERENCES P30_ControlParam(IDCP),
  ElecCompanyIDCP    TEXT REFERENCES P30_ControlParam(IDCP),
  HomeChargerIDCP    TEXT REFERENCES P30_ControlParam(IDCP),
  PublicChargerIDCP  TEXT REFERENCES P30_ControlParam(IDCP),
  SubsidyIDCP        TEXT NOT NULL REFERENCES P30_ControlParam(IDCP),
  ReplaceBattery     INTEGER NOT NULL CHECK (ReplaceBattery IN (0,1)),
  SourceCells        TEXT,
  NotesCR            TEXT,
  CHECK ((ElecHomeIDCP IS NULL) = (ElecCompanyIDCP IS NULL))
);
"""

# --------------------------------------------------------------------------
# BLOCO S27 -- Resultados do B6 por rodada
# --------------------------------------------------------------------------
DDL_CALC_016 = """
CREATE TABLE IF NOT EXISTS C29_VehiclePrice (
  RunID          TEXT    NOT NULL REFERENCES D09_Run(RunID),
  IDA            INTEGER NOT NULL,
  IDCase         INTEGER NOT NULL,
  IDCG           TEXT    NOT NULL,
  Quantity       REAL    NOT NULL,
  UnitCostUSD    REAL    NOT NULL,
  PriceFactor    REAL    NOT NULL,
  CostUSD        REAL    NOT NULL,
  PRIMARY KEY (RunID, IDCase, IDCG)
);

CREATE TABLE IF NOT EXISTS C30_CostCashFlow (
  RunID          TEXT    NOT NULL REFERENCES D09_Run(RunID),
  IDA            INTEGER NOT NULL,
  IDCase         INTEGER NOT NULL,
  IDVF           TEXT    NOT NULL,
  Year           INTEGER NOT NULL,
  Km             REAL    NOT NULL,
  ResidualUSD    REAL    NOT NULL,
  PurchaseUSD    REAL    NOT NULL,
  LoanUSD        REAL    NOT NULL,
  FuelUSD        REAL    NOT NULL,
  ElectricityUSD REAL    NOT NULL,
  InsuranceUSD   REAL    NOT NULL,
  MaintenanceUSD REAL    NOT NULL,
  TaxesUSD       REAL    NOT NULL,
  ChargersUSD    REAL    NOT NULL,
  CarbonUSD      REAL    NOT NULL,
  TotalUSD       REAL    NOT NULL,
  GHGKg          REAL    NOT NULL,
  PRIMARY KEY (RunID, IDCase, IDVF, Year)
);

CREATE TABLE IF NOT EXISTS C31_LifeCycleCost (
  RunID              TEXT    NOT NULL REFERENCES D09_Run(RunID),
  IDA                INTEGER NOT NULL,
  IDCase             INTEGER NOT NULL,
  IDVF               TEXT    NOT NULL,
  IsAnalysisFuel     INTEGER NOT NULL CHECK (IsAnalysisFuel IN (0,1)),
  Years              INTEGER NOT NULL,
  PriceUSD           REAL    NOT NULL,
  PVKm               REAL    NOT NULL,
  PurchasePV         REAL    NOT NULL,
  LoanPV             REAL    NOT NULL,
  EnergyPV           REAL    NOT NULL,
  InsurancePV        REAL    NOT NULL,
  MaintenancePV      REAL    NOT NULL,
  TaxesPV            REAL    NOT NULL,
  ChargersPV         REAL    NOT NULL,
  CarbonPV           REAL    NOT NULL,
  LCCUSD             REAL    NOT NULL,
  LCCUSDkm           REAL    NOT NULL,
  GHGgkm             REAL    NOT NULL,
  BaseIDCase         INTEGER,
  AbatementUSDt      REAL,
  AbatementCarbonUSDt REAL,
  AbatementFlag      TEXT CHECK (AbatementFlag IS NULL OR AbatementFlag IN
                                 ('Base','EmitsMore','DoubleGain','Unstable','Ok')),
  PRIMARY KEY (RunID, IDCase, IDVF)
);
"""

#: Tabelas de parametros do B6, pais primeiro (entram no ParamBaseHash).
PARAM_TABLES_016 = ["P45_CostGroup", "P46_CostRule"]
#: Tabelas de resultado do B6.
CALC_TABLES_016 = ["C29_VehiclePrice", "C30_CostCashFlow", "C31_LifeCycleCost"]
#: Tudo o que a 0.16 cria.
TABLES_016 = PARAM_TABLES_016 + CALC_TABLES_016


# --------------------------------------------------------------------------
# BLOCO S28 -- apply_016
# --------------------------------------------------------------------------
def apply_016(conn: sqlite3.Connection) -> list[str]:
    """Cria as tabelas do B6 (S26, S27). Nao altera dados; pode ser repetido."""
    antes = table_names(conn)
    conn.executescript(DDL_PARAMS_016)
    conn.executescript(DDL_CALC_016)
    feito = [f"criada {n}" for n in TABLES_016 if n not in antes]
    # C26 ganha a manutencao corretiva (B6, CM_EMISSIONS)
    if "C26_CradleToGrave" in table_names(conn) and "CorrectiveKg" not in {
            r[1] for r in conn.execute("PRAGMA table_info(C26_CradleToGrave)")}:
        conn.execute("ALTER TABLE C26_CradleToGrave ADD COLUMN CorrectiveKg REAL")
        feito.append("C26_CradleToGrave: coluna CorrectiveKg")
    return feito


# ==========================================================================
# SCHEMA 0.17 -- E1: sensibilidade (T36)
#   S29 parametros: conjunto padrao (P79) e cenarios combinados de referencia da planilha
#       (P77, P78: R12 / Monte Carlo Model Z:AI).
#   S30 dados do usuario: cenarios combinados proprios (D23, D24) e resumo dos pontos
#       calculados (C36, por rodada base e ponto; cache).
#   S31 apply_017. docs/23. Tambem: C16.BatteryEoLShare, C16.SecondLifeCreditKg e
#       C26.SecondLifeCreditKg (bateria de tracao pela vida da bateria, docs/23 secao 9).
# ==========================================================================
DDL_PARAMS_017 = """
CREATE TABLE IF NOT EXISTS P77_SensitivityScenario (
  IDSS        TEXT PRIMARY KEY,
  SeqSS       INTEGER NOT NULL,
  DsSS        TEXT NOT NULL,
  SourceCells TEXT,
  NotesSS     TEXT
);

CREATE TABLE IF NOT EXISTS P78_SensitivityScenarioValue (
  IDSS        TEXT NOT NULL REFERENCES P77_SensitivityScenario(IDSS),
  IDCP        TEXT NOT NULL REFERENCES P30_ControlParam(IDCP),
  Value       REAL NOT NULL,
  Mode        TEXT NOT NULL CHECK (Mode IN ('Ratio','Absolute')),
  SourceCells TEXT,
  PRIMARY KEY (IDSS, IDCP)
);

CREATE TABLE IF NOT EXISTS P79_SensitivityDefault (
  IDCP        TEXT PRIMARY KEY,
  SeqSD       INTEGER NOT NULL,
  Topic       TEXT NOT NULL CHECK (Topic IN ('GHG','Cost')),
  Handling    TEXT NOT NULL DEFAULT 'Value' CHECK (Handling IN ('Value','UF','Mass')),
  NotesSD     TEXT
);
"""

DDL_USER_017 = """
CREATE TABLE IF NOT EXISTS D23_UserScenario (
  IDUS        TEXT PRIMARY KEY,
  IDA         INTEGER NOT NULL REFERENCES D06_Analysis(IDA),
  DsUS        TEXT NOT NULL,
  CreatedAt   TEXT,
  NotesUS     TEXT
);

CREATE TABLE IF NOT EXISTS D24_UserScenarioValue (
  IDUS        TEXT NOT NULL REFERENCES D23_UserScenario(IDUS),
  IDCP        TEXT NOT NULL,
  Value       REAL NOT NULL,
  Mode        TEXT NOT NULL CHECK (Mode IN ('Ratio','Absolute')),
  PRIMARY KEY (IDUS, IDCP)
);

CREATE TABLE IF NOT EXISTS C36_SensitivityPoint (
  BaseRunID       TEXT    NOT NULL REFERENCES D09_Run(RunID),
  PointHash       TEXT    NOT NULL,
  IDA             INTEGER NOT NULL,
  Changes         TEXT    NOT NULL,
  IDCase          INTEGER NOT NULL,
  IDVF            TEXT    NOT NULL,
  GHGgkm          REAL,
  CradleToGateKg  REAL,
  MassKg          REAL,
  LCCUSDkm        REAL,
  AbatementUSDt   REAL,
  PRIMARY KEY (BaseRunID, PointHash, IDCase, IDVF)
);
"""

#: Tabelas de parametros da E1 (entram no ParamBaseHash).
PARAM_TABLES_017 = ["P77_SensitivityScenario", "P78_SensitivityScenarioValue",
                    "P79_SensitivityDefault"]
USER_TABLES_017 = ["D23_UserScenario", "D24_UserScenarioValue", "C36_SensitivityPoint"]
TABLES_017 = PARAM_TABLES_017 + USER_TABLES_017


def apply_017(conn: sqlite3.Connection) -> list[str]:
    """Cria as tabelas da E1 (S29, S30). Nao altera dados; pode ser repetido."""
    antes = table_names(conn)
    conn.executescript(DDL_PARAMS_017)
    conn.executescript(DDL_USER_017)
    feito = [f"criada {n}" for n in TABLES_017 if n not in antes]
    # bateria de tracao pela vida da bateria (BATT_METHOD = BatteryLife, 08/12/2026): parcela
    # do fim de vida da bateria que fica com o veiculo e credito da segunda vida
    # e o nome da rodada (D09.RunName, 08/12/2026)
    novas = (("C16_EndOfLife", "BatteryEoLShare"), ("C16_EndOfLife", "SecondLifeCreditKg"),
             ("C26_CradleToGrave", "SecondLifeCreditKg"), ("D09_Run", "RunName"))
    for tabela, coluna in novas:
        if tabela in table_names(conn) and coluna not in {
                r[1] for r in conn.execute(f"PRAGMA table_info({tabela})")}:
            tipo = "TEXT" if coluna == "RunName" else "REAL"
            conn.execute(f"ALTER TABLE {tabela} ADD COLUMN {coluna} {tipo}")
            feito.append(f"{tabela}: coluna {coluna}")
    return feito


# --------------------------------------------------------------------------
# BLOCO S9 -- Impressao digital da base (ParamBaseHash)
#   O que faz : calcula o SHA-256 do conteudo das tabelas de parametros. E a
#               mesma conta de tools/make_db.py, estendida as tabelas da 0.10.
#   Le        : uma conexao aberta.
#   Devolve   : o hash, em 64 caracteres hexadecimais.
#   Nota      : a ordem das linhas e a da chave primaria, para que duas bases
#               com o mesmo conteudo tenham o mesmo hash, qualquer que tenha
#               sido a ordem de insercao.
# --------------------------------------------------------------------------
def param_base_hash(conn: sqlite3.Connection) -> str:
    import hashlib

    presentes = table_names(conn)
    h = hashlib.sha256()
    for tabela in (PARAM_TABLES + PARAM_TABLES_010 + PARAM_TABLES_011 + PARAM_TABLES_012
                   + PARAM_TABLES_013 + PARAM_TABLES_014 + PARAM_TABLES_015
                   + PARAM_TABLES_016 + PARAM_TABLES_017):
        if tabela not in presentes or tabela in EDITORIAL_TABLES:
            continue
        h.update(tabela.encode("utf-8"))
        chave = [r[1] for r in sorted(conn.execute(f"PRAGMA table_info({tabela})"),
                                      key=lambda r: r[5]) if r[5] > 0]
        ordem = ", ".join(chave) if chave else "rowid"
        colunas, filtro = "*", ""
        if tabela == "P26_MarketVehicle":
            # veiculos pendentes (incluidos pelo master a partir do boletim, ainda sem
            # parametros) nao fazem parte da base de parametros: nem a coluna nem as linhas
            todas = [r[1] for r in conn.execute(f"PRAGMA table_info({tabela})")]
            if "IsPending" in todas:
                colunas = ", ".join(c for c in todas if c != "IsPending")
                filtro = " WHERE IsPending = 0"
        if tabela == "P01_DataDictionary":
            filtro = " WHERE NOT (IDTable = 'P26' AND ColumnName = 'IsPending')"
        for row in conn.execute(f"SELECT {colunas} FROM {tabela}{filtro} ORDER BY {ordem}"):
            h.update(repr(row).encode("utf-8"))
    return h.hexdigest()


# --------------------------------------------------------------------------
# BLOCO S10 -- Parametros da Fase A num projeto que veio da 0.9.0
#   O que faz : um projeto migrado tem as tabelas da 0.10 vazias. Este bloco
#               copia para ele, da base de referencia, as tabelas de
#               parametros da Fase A e as linhas acrescentadas a P10, P11, P12,
#               P13, P15 e P16. So acrescenta: nenhuma linha que o projeto ja tinha e
#               alterada, e por isso nenhum resultado existente muda.
#   Le        : a conexao do projeto (ja migrado) e o caminho da base.
#   Devolve   : {tabela: linhas copiadas}.
#   Nota      : o ParamBaseHash do projeto continua sendo o da base de que
#               ele nasceu; o da base de onde vieram os parametros da Fase A
#               fica em M00_BaseInfo, chave FaseABaseHash.
# --------------------------------------------------------------------------
def sync_fase_a(conn: sqlite3.Connection, reference_db: str) -> dict[str, int]:
    feito: dict[str, int] = {}
    conn.commit()
    conn.execute("ATTACH DATABASE ? AS ref", (reference_db,))
    try:
        conn.execute("BEGIN")
        conn.execute("PRAGMA defer_foreign_keys = ON")
        for tabela in (["P10_EFVersion", "P11_EmissionFactor"] + CALCULABLE_TABLES
                       + ["P15_VehicleMaterialRecipe", "P16_MaterialShare"]):
            cols = ", ".join(r[1] for r in conn.execute(f"PRAGMA table_info({tabela})"))
            cur = conn.execute(
                f"INSERT OR IGNORE INTO {tabela} ({cols}) SELECT {cols} FROM ref.{tabela}")
            feito[tabela] = cur.rowcount
        todas = PARAM_TABLES_010 + PARAM_TABLES_011
        for tabela in reversed(todas):
            conn.execute(f"DELETE FROM {tabela}")
        for tabela in todas:
            cols = ", ".join(r[1] for r in conn.execute(f"PRAGMA table_info({tabela})"))
            cur = conn.execute(
                f"INSERT INTO {tabela} ({cols}) SELECT {cols} FROM ref.{tabela}")
            feito[tabela] = cur.rowcount
        origem = conn.execute(
            "SELECT Value FROM ref.M00_BaseInfo WHERE Key = 'ParamBaseHash'").fetchone()
        conn.execute("INSERT OR REPLACE INTO M00_BaseInfo VALUES ('FaseABaseHash', ?)",
                     (origem[0] if origem else None,))
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.execute("DETACH DATABASE ref")
    return feito


_VERSION_REFS = (r"\s+REFERENCES\s+P05_MassParamVersion\(IDMPV\)",
                 r"\s+REFERENCES\s+P23_AssemblyParamVersion\(IDAPV\)")


def relax_d02_d06(conn: sqlite3.Connection) -> list[str]:
    """Tira de D02 e D06 as chaves de IDMPV (para P05) e IDAPV (para P23).

    Permite escolher numa analise a versao de parametros de massa (UM-) ou de montagem
    (UA-) do usuario. O SQLite nao remove chave de tabela existente: cada tabela e
    recriada a partir do proprio SQL, com os mesmos dados e indices.
    """
    import re
    feito: list[str] = []
    presentes = table_names(conn)
    conn.commit()
    conn.execute("PRAGMA foreign_keys = OFF")
    try:
        for tabela in ("D02_EvaluationAlternative", "D06_Analysis"):
            if tabela not in presentes:
                continue
            sql = conn.execute("SELECT sql FROM sqlite_master WHERE type = 'table' AND name = ?",
                               (tabela,)).fetchone()[0]
            novo = sql
            for padrao in _VERSION_REFS:
                novo = re.sub(padrao, "", novo)
            if novo == sql:
                continue
            indices = [r[0] for r in conn.execute(
                "SELECT sql FROM sqlite_master WHERE type = 'index' AND tbl_name = ? "
                "AND sql IS NOT NULL", (tabela,))]
            colunas = ", ".join(r[1] for r in conn.execute(f"PRAGMA table_info({tabela})"))
            conn.execute(re.sub(rf"CREATE TABLE\s+{tabela}\b", f"CREATE TABLE {tabela}_new",
                                novo, count=1))
            conn.execute(f"INSERT INTO {tabela}_new ({colunas}) SELECT {colunas} FROM {tabela}")
            conn.execute(f"DROP TABLE {tabela}")
            conn.execute(f"ALTER TABLE {tabela}_new RENAME TO {tabela}")
            for criar in indices:
                conn.execute(criar)
            feito.append(f"{tabela}: chaves de IDMPV e IDAPV removidas")
        conn.commit()
    finally:
        conn.execute("PRAGMA foreign_keys = ON")
    return feito
