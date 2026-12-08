# Inventário de tabelas do aplicativo i3ET Calculator

**Gerado por** `tools/doc_inventory.py` · **SCHEMA_VERSION no código** 0.17 · **código** fb9f6e6 2026-12-08 · **data** 2026-12-08

Este documento unifica os dicionários de dados por fase (`docs/02`, `docs/07`, `docs/09`, `docs/11` e `docs/15`). Não é escrito à mão: é gerado do esquema que o próprio aplicativo cria, por isso mostra a composição atual de cada tabela, com as colunas acrescentadas nas versões 0.10, 0.11 e 0.12. As regras e equações detalhadas continuam nos dicionários por fase e na especificação funcional. Refazer a cada versão publicada (§8.1 de `docs/04`).

## Como ler

| Marca | Significado |
|---|---|
| **Nome em negrito** | Coluna da chave primária da tabela; em chave composta, todas as colunas da chave, na ordem |
| `Nome` (Tabela) | A coluna é a chave primária de outra tabela; entre parênteses, a tabela de origem |
| Chave `PK` | Integra a chave primária desta tabela |
| Chave `FK` | Chave estrangeira declarada no banco (o SQLite verifica) |
| Chave `ref` | Mesmo nome e mesmo significado da chave de origem, sem FK declarada (caso das tabelas C, recalculadas a cada rodada) |
| Obr. | `S` = obrigatória (NOT NULL ou parte da chave); `N` = opcional |
| Descrição, Un. | Dos dicionários por fase; quando a coluna repete a chave de outra tabela, a da origem; as demais, redigidas a partir do código |
| Domínio | Valores aceitos pelo banco (restrição CHECK), quando há |
| Desde | Versão do esquema em que a coluna entrou, quando foi depois da tabela |

Prefixos: **P** parâmetros da base de referência (imutável) · **D** dados do usuário no arquivo de projeto · **C** cálculo, derivado · **R** resultado · **M** metadados. Versões do esquema: 0.9 (setembro), 0.10 (Fase A), 0.11 (B1 e Painel de parâmetros), 0.12 (B2).

## Índice — 139 tabelas, 1215 colunas

| Tabela | Conteúdo | Desde | Colunas | Chave primária |
|---|---|---|---|---|
| [P01_DataDictionary](#p01_datadictionary) | Dicionário de dados dentro da base: uma linha por coluna de tabela; editorial (fora do ParamBaseHash desde a 0.12), regerado por tools/load_dictionary.py da mesma fonte deste inventário | 0.9 | 13 | IDTable + ColumnName |
| [P02_VehicleSubgroup](#p02_vehiclesubgroup) | Subgrupos do veículo (43) usados na estimativa de massa | 0.9 | 5 | IDSG |
| [P03_GenericGroup](#p03_genericgroup) | Grupos genéricos de sistemas do veículo | 0.9 | 2 | IDG |
| [P04_GreetGroup](#p04_greetgroup) | Grupos do GREET (A a K) que recebem receita de materiais | 0.9 | 3 | IDGG |
| [P05_MassParamVersion](#p05_massparamversion) | Versões do conjunto de parâmetros de massa | 0.9 | 4 | IDMPV |
| [P06_MassEstimationParam](#p06_massestimationparam) | Parâmetros da lei de escala ME = MR·(GC/GCR)^β por subgrupo e versão | 0.9 | 8 | IDMPV + IDSG |
| [P07_VehicleParam](#p07_vehicleparam) | Catálogo dos parâmetros do veículo (IDVP) | 0.9 | 6 | IDVP |
| [P08_SubgroupCorrelation](#p08_subgroupcorrelation) | Correlação subgrupo × grupo genérico × grupo GREET | 0.9 | 5 | IDSG |
| [P09_Material](#p09_material) | Lista de materiais | 0.9 | 7 | IDM |
| [P10_EFVersion](#p10_efversion) | Versões (listas) de fatores de emissão de materiais | 0.9 | 16 | IDEFV |
| [P11_EmissionFactor](#p11_emissionfactor) | Fatores de emissão por material e versão | 0.9 | 9 | IDM + IDEFV |
| [P12_Powertrain](#p12_powertrain) | Motorizações (ICEV, HEV, SHEV, PHEV, SPHEV, BEV, FCEV, MHEV) | 0.9 | 3 | IDVPT |
| [P13_DesignType](#p13_designtype) | Tipos de carroceria | 0.9 | 3 | IDVDT |
| [P14_VehicleSize](#p14_vehiclesize) | Portes de veículo | 0.9 | 2 | IDVS |
| [P15_VehicleMaterialRecipe](#p15_vehiclematerialrecipe) | Receitas de materiais (cabeçalho) | 0.9 | 5 | IDVMR |
| [P16_MaterialShare](#p16_materialshare) | Participação de cada material por grupo GREET em cada receita | 0.9 | 5 | IDVMR + IDGG + IDM |
| [P17_BatteryType](#p17_batterytype) | Tipos de bateria | 0.9 | 2 | IDBTy |
| [P18_BatteryTechnology](#p18_batterytechnology) | Tecnologias de bateria | 0.9 | 3 | IDBTe |
| [P19_BatteryModel](#p19_batterymodel) | Modelos de bateria do GREET e seus parâmetros | 0.9 | 17 | IDBMd |
| [P20_BatteryMaterialShare](#p20_batterymaterialshare) | Composição de materiais por modelo de bateria | 0.9 | 4 | IDBMd + IDGG + IDM |
| [P21_AssemblyProcess](#p21_assemblyprocess) | Processos de montagem do veículo | 0.9 | 4 | IDAP |
| [P22_AssemblyEnergy](#p22_assemblyenergy) | Energia por processo de montagem e versão | 0.9 | 5 | IDAPV + IDAP + IDFuel |
| [P23_AssemblyParamVersion](#p23_assemblyparamversion) | Versões dos parâmetros de montagem | 0.9 | 8 | IDAPV |
| [P24_EnergyCarrier](#p24_energycarrier) | Vetores energéticos da montagem | 0.9 | 2 | IDFuel |
| [P25_FuelEmissionFactor](#p25_fuelemissionfactor) | Fatores de emissão dos vetores energéticos | 0.9 | 4 | IDFuel + IDEFV |
| [P26_MarketVehicle](#p26_marketvehicle) | Veículos de mercado (guia Market Vehicles) | 0.10 | 19 | IDMV |
| [P27_MarketVehicleParam](#p27_marketvehicleparam) | Valores dos 58 parâmetros por veículo de mercado, com a classe do valor | 0.10 | 5 | IDMV + IDMP |
| [P28_PBEVRecord](#p28_pbevrecord) | Registros do PBEV/INMETRO | 0.10 | 7 | IDPBR |
| [P29_VehicleCategory](#p29_vehiclecategory) | Categorias A0 a A5, SELEÇÃO e veículo representativo | 0.10 | 9 | IDVC |
| [P30_ControlParam](#p30_controlparam) | Catálogo de parâmetros do i3ET Control Panel (Basic, Expert, Expanded) | 0.10 | 18 | IDCP |
| [P31_MaintenanceItem](#p31_maintenanceitem) | Itens de reposição da manutenção | 0.11 | 10 | IDMI |
| [P31b_MaintenancePartShare](#p31b_maintenancepartshare) | Composição do jogo de pneus | 0.11 | 4 | IDMI + IDM |
| [P32_CorrectiveMaintenance](#p32_correctivemaintenance) | Manutenção corretiva (extensão do aplicativo, 0% nesta fase) | 0.11 | 4 | IDCM |
| [P35_VehicleParamDefaultRule](#p35_vehicleparamdefaultrule) | Regras de valor padrão dos parâmetros do veículo | 0.10 | 15 | IDDRV + IDMP + RuleSeq |
| [P36_PBEVEdition](#p36_pbevedition) | Edições do PBEV/INMETRO | 0.10 | 9 | IDPBE |
| [P37_TestCycle](#p37_testcycle) |  | 0.13 | 10 | IDTC |
| [P38_TestCyclePoint](#p38_testcyclepoint) |  | 0.13 | 4 | IDTC + Second |
| [P39_TestNorm](#p39_testnorm) |  | 0.13 | 6 | IDTN + IDTC |
| [P40_PowertrainSystem](#p40_powertrainsystem) |  | 0.13 | 28 | IDVPT |
| [P41_VehicleFuel](#p41_vehiclefuel) |  | 0.14 | 17 | IDVF |
| [P42_DailyDistanceCurve](#p42_dailydistancecurve) |  | 0.14 | 9 | IDProfile + Segment |
| [P44_LightweightMaterial](#p44_lightweightmaterial) |  | 0.15 | 34 | IDLM |
| [P45_CostGroup](#p45_costgroup) |  | 0.16 | 9 | IDCG |
| [P46_CostRule](#p46_costrule) |  | 0.16 | 14 | IDVPT |
| [P47_MarketSales](#p47_marketsales) | Licenciamentos por modelo e motorização (FENABRAVE) | 0.12 | 17 | IDMS |
| [P48_MarketSalesEdition](#p48_marketsalesedition) | Edições (boletins) da FENABRAVE importadas | 0.12 | 14 | IDMSE |
| [P49_DefaultRuleVersion](#p49_defaultruleversion) | Versões das regras de valor padrão | 0.10 | 4 | IDDRV |
| [P50_MarketVehiclePBEV](#p50_marketvehiclepbev) | Vínculo veículo de mercado × registro do PBEV, por edição | 0.10 | 4 | IDMV + IDPBR |
| [P51_OutputIndicator](#p51_outputindicator) | Indicadores da tabela de saídas do Control Panel | 0.10 | 9 | IDInd |
| [P52_ExcelReferenceValue](#p52_excelreferencevalue) | Valores gravados na planilha, com a célula de origem | 0.10 | 10 | IDXR |
| [P53_CombinedPowerRule](#p53_combinedpowerrule) | Fatores de uso combinado padrão por motorização | 0.10 | 5 | IDVPT |
| [P54_MarketParam](#p54_marketparam) | Catálogo dos 58 parâmetros da guia Market Vehicles | 0.10 | 6 | IDMP |
| [P55_PBEVRecordValue](#p55_pbevrecordvalue) | Campos de cada registro do PBEV (formato longo) | 0.10 | 4 | IDPBR + FieldName |
| [P56_CombinedPowerFit](#p56_combinedpowerfit) | Fatores de uso combinado arbitrados para igualar a planilha | 0.10 | 11 | CaseKey |
| [P57_MaterialEquivalence](#p57_materialequivalence) | Equivalência de materiais entre versões do GREET (alumínio) | 0.10 | 5 | IDMParent + IDMChild |
| [P58_GenericBatteryModel](#p58_genericbatterymodel) | Modelos genéricos de bateria de tração | 0.10 | 7 | IDBMd |
| [P59_EquationConstant](#p59_equationconstant) | Constantes de equação tratadas como parâmetros | 0.10 | 6 | IDEC |
| [P60_FleetLicensingTotal](#p60_fleetlicensingtotal) | Totais de licenciamento por ano (ANFAVEA) | 0.12 | 9 | IDFL |
| [P61_BRRouteFactor](#p61_brroutefactor) | Fatores de emissão por rota da lista BR23 | 0.11 | 11 | IDM + Route |
| [P62_BRRouteShare](#p62_brrouteshare) | Participações das rotas e da fração importada (BR23) | 0.11 | 7 | IDM + Route |
| [P63_RecipeBodyChassisMass](#p63_recipebodychassismass) | Massas de referência de carroceria e chassi por receita | 0.11 | 7 | IDVMR |
| [P64_ParamRevision](#p64_paramrevision) | Revisões periódicas dos parâmetros (Painel de parâmetros) | 0.11 | 22 | IDRV |
| [P65_ParamRevisionSource](#p65_paramrevisionsource) | Fontes citadas em cada revisão | 0.11 | 4 | IDRV + Seq |
| [P66_ParamAlert](#p66_paramalert) | Alertas da revisão de parâmetros | 0.11 | 9 | IDAL |
| [P67_ParamAlertParam](#p67_paramalertparam) | Parâmetros ligados a cada alerta | 0.11 | 2 | IDAL + IDCP |
| [P68_ParamReviewNote](#p68_paramreviewnote) | Notas da revisão por parâmetro | 0.11 | 4 | ReviewDate + Kind + Seq |
| [P69_ParamRangeAccept](#p69_paramrangeaccept) | Ajustes de faixa aceitos pelo Master | 0.11 | 6 | IDRV |
| [P70_ReferenceSegment](#p70_referencesegment) | Segmentos que compõem cada veículo de referência | 0.12 | 9 | IDRS |
| [P71_FleetEstimate](#p71_fleetestimate) | Frota estimada (ANFAVEA) | 0.12 | 9 | IDFE |
| [P72_FleetLicensingByPowertrain](#p72_fleetlicensingbypowertrain) | Emplacamento por combustível, tecnologia e cilindrada (ANFAVEA e i3EF) | 0.12 | 11 | IDFP |
| [P73_PBEVAssociation](#p73_pbevassociation) | Associação de cada veículo de mercado a um registro de cada edição do PBEV: sugerida pela importação, ajustada pelo master na T39 | 0.12 | 8 | IDMV + IDPBE |
| [P74_AdoptedEdition](#p74_adoptededition) | Tabela adotada no aplicativo de cada biblioteca (FENABRAVE e PBEV INMETRO), escolhida pelo master na T40 e na T39 (decisão de 06/12/2026) | 0.12 | 4 | Source |
| [P75_FuelFactorReference](#p75_fuelfactorreference) |  | 0.14 | 5 | IDVF + RefSet |
| [P76_LightweightMaterialMap](#p76_lightweightmaterialmap) |  | 0.15 | 11 | IDM |
| [P77_SensitivityScenario](#p77_sensitivityscenario) |  | 0.17 | 5 | IDSS |
| [P78_SensitivityScenarioValue](#p78_sensitivityscenariovalue) |  | 0.17 | 5 | IDSS + IDCP |
| [P79_SensitivityDefault](#p79_sensitivitydefault) |  | 0.17 | 5 | IDCP |
| [D01_Vehicle](#d01_vehicle) | Veículos do projeto | 0.9 | 8 | IDV |
| [D02_EvaluationAlternative](#d02_evaluationalternative) | Alternativas de avaliação do veículo (versões de massa, receita, fatores, montagem) | 0.9 | 8 | IDV + IDEA |
| [D03_VehicleParamValue](#d03_vehicleparamvalue) | Valores dos parâmetros de cada veículo do projeto | 0.9 | 5 | IDV + IDVP |
| [D04_UserEFVersion](#d04_userefversion) | Versões de fatores de emissão criadas pelo usuário | 0.9 | 17 | IDEFV |
| [D05_UserEmissionFactor](#d05_useremissionfactor) | Fatores de emissão do usuário | 0.9 | 7 | IDM + IDEFV |
| [D06_Analysis](#d06_analysis) | Configuração da análise (modo EC ou FC, categoria, combustível, versões) | 0.10 | 19 | IDA |
| [D07_AnalysisVehicle](#d07_analysisvehicle) | Casos da análise (um por motorização ou veículo escolhido) | 0.10 | 16 | IDA + IDCase |
| [D08_ControlParamValue](#d08_controlparamvalue) | Parâmetros do Control Panel alterados pelo usuário | 0.10 | 7 | IDA + IDCP + Profile |
| [D09_Run](#d09_run) | Rodada congelada (entradas, hash e estado) | 0.10 | 12 | RunID |
| [D10_Item](#d10_item) | Itens do cenário de manutenção do usuário | 0.11 | 4 | IDMS + IDMI |
| [D10_MaintenanceScenario](#d10_maintenancescenario) | Cenário de manutenção e vida útil da análise | 0.11 | 8 | IDMS |
| [D12_CombinedPowerOverride](#d12_combinedpoweroverride) | Ajuste do usuário dos fatores de uso combinado por caso | 0.10 | 5 | IDA + IDCase |
| [D13_UserRecipe](#d13_userrecipe) | Receita de materiais do usuário (cabeçalho) | 0.11 | 10 | IDVMRU |
| [D14_UserMaterialShare](#d14_usermaterialshare) | Linhas da receita do usuário | 0.11 | 7 | IDVMRU + IDGG + IDM |
| [D15_UserBatteryModel](#d15_userbatterymodel) | Modelo de bateria do usuário | 0.11 | 12 | IDBMdU |
| [D16_UserBatteryShare](#d16_userbatteryshare) | Composição do modelo de bateria do usuário | 0.11 | 4 | IDBMdU + IDGG + IDM |
| [D17_UserAssemblyVersion](#d17_userassemblyversion) | Versão de montagem do usuário | 0.11 | 8 | IDAPVU |
| [D18_UserAssemblyEnergy](#d18_userassemblyenergy) | Energia de montagem da versão do usuário | 0.11 | 5 | IDAPVU + IDAP + IDFuel |
| [D19_EFChangeLog](#d19_efchangelog) | Histórico de alterações dos fatores de emissão | 0.11 | 9 | IDLog |
| [D20_UserMassParamVersion](#d20_usermassparamversion) | Conjunto de parâmetros de massa do usuário | 0.11 | 7 | IDMPVU |
| [D21_UserMassParam](#d21_usermassparam) | Valores do conjunto de parâmetros de massa do usuário | 0.11 | 10 | IDMPVU + IDSG |
| [D22_FormatSetting](#d22_formatsetting) | Formato de exibição dos números (T47) | 0.11 | 2 | SettingKey |
| [D23_UserScenario](#d23_userscenario) |  | 0.17 | 5 | IDUS |
| [D24_UserScenarioValue](#d24_userscenariovalue) |  | 0.17 | 4 | IDUS + IDCP |
| [C01_MassBySubgroup](#c01_massbysubgroup) | Massa por subgrupo | 0.9 | 11 | IDV + IDEA + IDSG |
| [C02_MassByGroup](#c02_massbygroup) | Massa por grupo GREET, com a calibração | 0.9 | 7 | IDV + IDEA + IDGG |
| [C03_MassByMaterialGroup](#c03_massbymaterialgroup) | Massa por material e grupo | 0.9 | 6 | IDV + IDEA + IDGG + IDM |
| [C04_GHGByMaterialGroup](#c04_ghgbymaterialgroup) | GEE por material e grupo | 0.9 | 7 | IDV + IDEA + IDGG + IDM |
| [C05_GHGByGroup](#c05_ghgbygroup) | GEE por grupo | 0.9 | 4 | IDV + IDEA + IDGG |
| [C06_BatteryMassByMaterial](#c06_batterymassbymaterial) | Massa da bateria por material | 0.9 | 7 | IDV + IDEA + IDBMd + IDGG + IDM |
| [C07_BatteryGHGByMaterial](#c07_batteryghgbymaterial) | GEE da bateria por material | 0.9 | 8 | IDV + IDEA + IDBMd + IDGG + IDM |
| [C10_MassGHGByGroup](#c10_massghgbygroup) | Massa e GEE por grupo | 0.9 | 5 | IDV + IDEA + IDGG |
| [C11_MassGHGByMaterial](#c11_massghgbymaterial) | Massa e GEE por material | 0.9 | 5 | IDV + IDEA + IDM |
| [C12_MassGHGByVehicle](#c12_massghgbyvehicle) | Massa e GEE do veículo | 0.9 | 4 | IDV + IDEA |
| [C13_AssemblyGHG](#c13_assemblyghg) | GEE da montagem por processo | 0.9 | 5 | IDV + IDEA + IDAP |
| [C14_CradleToGate](#c14_cradletogate) | Total do berço ao portão | 0.9 | 9 | IDV + IDEA |
| [C15_Replacement](#c15_replacement) | Reposições da manutenção (T16) | 0.11 | 7 | RunID + IDCase + IDMI + EventIndex |
| [C16_EndOfLife](#c16_endoflife) | Fim de vida (T17) | 0.11 | 12 | RunID + IDCase |
| [C17_CycleStatistics](#c17_cyclestatistics) |  | 0.13 | 16 | RunID + IDCase + IDTN + IDTC + Run |
| [C18_TractiveEnergy](#c18_tractiveenergy) |  | 0.13 | 17 | RunID + IDCase + IDTN + IDTC + Run |
| [C19_EnergyIntensity](#c19_energyintensity) |  | 0.13 | 17 | RunID + IDCase + IDTN + Run |
| [C20_PowerSizing](#c20_powersizing) |  | 0.13 | 12 | RunID + IDCase + Iteration |
| [C21_BatterySizing](#c21_batterysizing) |  | 0.13 | 11 | RunID + IDCase + Iteration |
| [C22_EqualizationLog](#c22_equalizationlog) |  | 0.13 | 12 | RunID + IDCase + Iteration |
| [C23_UtilityFactor](#c23_utilityfactor) |  | 0.14 | 14 | RunID |
| [C24_UsePhaseEnergy](#c24_usephaseenergy) |  | 0.14 | 17 | RunID + IDCase + IDVF |
| [C25_UsePhaseGHG](#c25_usephaseghg) |  | 0.14 | 12 | RunID + IDCase + IDVF |
| [C26_CradleToGrave](#c26_cradletograve) |  | 0.14 | 17 | RunID + IDCase + IDVF |
| [C27_CumulativeGHG](#c27_cumulativeghg) |  | 0.14 | 7 | RunID + IDCase + IDVF + Year |
| [C28_LightweightingEffect](#c28_lightweightingeffect) |  | 0.15 | 12 | RunID + IDCase + IDM |
| [C29_VehiclePrice](#c29_vehicleprice) |  | 0.16 | 8 | RunID + IDCase + IDCG |
| [C30_CostCashFlow](#c30_costcashflow) |  | 0.16 | 18 | RunID + IDCase + IDVF + Year |
| [C31_LifeCycleCost](#c31_lifecyclecost) |  | 0.16 | 23 | RunID + IDCase + IDVF |
| [C34_MassValidation](#c34_massvalidation) | Validação de massa contra o fabricante (T38) | 0.11 | 18 | RunID + IDCase |
| [C35_VehicleLifeStage](#c35_vehiclelifestage) | Vida do veículo por estágio (T18) | 0.11 | 10 | RunID + IDCase + Stage + SubStage |
| [C36_SensitivityPoint](#c36_sensitivitypoint) |  | 0.17 | 11 | BaseRunID + PointHash + IDCase + IDVF |
| [R45_PowertrainSummary](#r45_powertrainsummary) | Resultado da rodada por caso e indicador | 0.10 | 7 | RunID + CaseKey + IDInd |
| [M00_BaseInfo](#m00_baseinfo) | Identificação da base de referência (versão do esquema, hash, origem) | 0.9 | 2 | Key |
| [M01_RunMetadata](#m01_runmetadata) | Metadados de cada execução do cálculo | 0.9 | 6 | RunID |
| [M02_ValidationLog](#m02_validationlog) | Registro das verificações de cada execução | 0.9 | 5 | — |
| [M03_Project](#m03_project) | Identidade do projeto (uma linha) | 0.10 | 8 | ProjectID |
| [Account](#account) | Contas locais e papéis Master/User (arquivo de contas, fora do Git) | 0.12 | 8 | Email |

Visões (montadas a partir das tabelas): `EF_Effective`, `R46_RunComparison`.

## Tabelas de parâmetros (P) — base de referência, somente leitura

### P01_DataDictionary

Dicionário de dados dentro da base: uma linha por coluna de tabela; editorial (fora do ParamBaseHash desde a 0.12), regerado por tools/load_dictionary.py da mesma fonte deste inventário · desde 0.9 · chave primária: **IDTable + ColumnName**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDTable** | TEXT | PK | S | Identificação da tabela (`P01`…`R99`) |  |  |  |
| 2 | **ColumnName** | TEXT | PK | S | Nome da coluna |  |  |  |
| 3 | `ColumnOrder` | INTEGER | — | S | Ordem de apresentação |  |  |  |
| 4 | `SQLType` | TEXT | — | S | `INTEGER`, `REAL`, `TEXT`, `DATE` |  | 'INTEGER', 'REAL', 'TEXT', 'DATE' |  |
| 5 | `KeyRole` | TEXT | — | S | `PK`, `FK`, `—` |  | 'PK', 'FK', '-' |  |
| 6 | `FKTarget` | TEXT | — | N | `tabela.coluna` quando `KeyRole = FK` |  |  |  |
| 7 | `Unit` | TEXT | — | N | Unidade de medida |  |  |  |
| 8 | `ParamClass` | TEXT | — | S | `Exo`, `End`, `Res`, `Idx`, `Dsc` |  |  |  |
| 9 | `Required` | INTEGER | — | S | 1 = `NOT NULL` |  | 0, 1 |  |
| 10 | `Domain` | TEXT | — | N | Domínio admissível (lista, faixa) |  |  |  |
| 11 | `DsColumnName` | TEXT | — | N | Descrição em linguagem natural |  |  |  |
| 12 | `ColumnCalculationFormula` | TEXT | — | N | Equação, quando `ParamClass ∈ {End, Res}` |  |  |  |
| 13 | `TableName` | TEXT | — | S | Nome extenso da tabela |  |  |  |

### P02_VehicleSubgroup

Subgrupos do veículo (43) usados na estimativa de massa · desde 0.9 · chave primária: **IDSG**

Sua chave é usada em: C01_MassBySubgroup, D21_UserMassParam, P06_MassEstimationParam, P08_SubgroupCorrelation.

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDSG** | INTEGER | PK | S | Subgrupo do veículo (1 a 43) |  |  |  |
| 2 | `DsSG` | TEXT | — | S | Nome do subgrupo |  |  |  |
| 3 | `IDVPGC` (P54_MarketParam) | INTEGER | FK | N | FK→P54; parâmetro do veículo usado como GC |  |  | +0.11 |
| 4 | `SourceRow` | INTEGER | — | N | linha do M1 |  |  | +0.11 |
| 5 | `NotesSG` | TEXT | — | N | nota livre; a linha 37 do M1, IDSG 43, é o módulo de combinação híbrida, que soma massa à caixa de câmbio da linha 36, IDSG 23, e tem parâmetros próprios |  |  | +0.11 |

### P03_GenericGroup

Grupos genéricos de sistemas do veículo · desde 0.9 · chave primária: **IDG**

Sua chave é usada em: P08_SubgroupCorrelation.

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDG** | INTEGER | PK | S | Grupo genérico (1 a 9) |  |  |  |
| 2 | `DsG` | TEXT | — | S | Nome do grupo |  |  |  |

### P04_GreetGroup

Grupos do GREET (A a K) que recebem receita de materiais · desde 0.9 · chave primária: **IDGG**

Sua chave é usada em: C01_MassBySubgroup, C02_MassByGroup, C03_MassByMaterialGroup, C04_GHGByMaterialGroup, C05_GHGByGroup, C06_BatteryMassByMaterial, C07_BatteryGHGByMaterial, C10_MassGHGByGroup, D14_UserMaterialShare, D16_UserBatteryShare, P08_SubgroupCorrelation, P16_MaterialShare, P20_BatteryMaterialShare, P31_MaintenanceItem.

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDGG** | TEXT | PK | S | Grupo GREET: `A`, `B`, `C`, `D`, `E`, `F`, `G`, `H`, `Iaux`, `Iprinc`, `J`, `K` |  |  |  |
| 2 | `DsGG` | TEXT | — | S | Nome do grupo |  |  |  |
| 3 | `IsBattery` | INTEGER | — | S | 1 para `Iaux` e `Iprinc`; controla o tratamento de §11 do Documento 1 |  | 0, 1 |  |

### P05_MassParamVersion

Versões do conjunto de parâmetros de massa · desde 0.9 · chave primária: **IDMPV**

Sua chave é usada em: D02_EvaluationAlternative, D06_Analysis, D20_UserMassParamVersion, P06_MassEstimationParam.

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDMPV** | INTEGER | PK | S | Versão dos parâmetros de massa |  |  |  |
| 2 | `DsMPV` | TEXT | — | S | Nome da versão |  |  |  |
| 3 | `DateIDMPV` | DATE | — | S | Data de referência |  |  |  |
| 4 | `SourceMPV` | TEXT | — | N | Origem da versão |  |  |  |

### P06_MassEstimationParam

Parâmetros da lei de escala ME = MR·(GC/GCR)^β por subgrupo e versão · desde 0.9 · chave primária: **IDMPV + IDSG**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDMPV** (P05_MassParamVersion) | INTEGER | PK · FK | S | Versão dos parâmetros |  |  |  |
| 2 | **IDSG** (P02_VehicleSubgroup) | INTEGER | PK · FK | S | Subgrupo |  |  |  |
| 3 | `Beta` | REAL | — | S | Expoente da lei de escala; `Beta ≥ 0` |  | >= 0 |  |
| 4 | `GCR` | REAL | — | S | Valor de referência do parâmetro; `GCR > 0` | conf. `utGCR` | > 0 |  |
| 5 | `utGCR` | TEXT | — | N | Unidade de `GCR` |  |  |  |
| 6 | `MR` | REAL | — | S | Massa de referência; `MR ≥ 0` | kg | >= 0 |  |
| 7 | `fLM` | REAL | — | S | Fator de leveza; padrão `1,0`; ver §15.3 do Documento 1 |  | > 0 |  |
| 8 | `Reference` | TEXT | — | N | Fonte do parâmetro |  |  |  |

### P07_VehicleParam

Catálogo dos parâmetros do veículo (IDVP) · desde 0.9 · chave primária: **IDVP**

Sua chave é usada em: C01_MassBySubgroup, D03_VehicleParamValue, P08_SubgroupCorrelation, P09_Material, P54_MarketParam.

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDVP** | INTEGER | PK | S | Parâmetro do veículo (2 a 42) |  |  |  |
| 2 | `DsVP` | TEXT | — | S | Nome do parâmetro |  |  |  |
| 3 | `utVP` | TEXT | — | N | Unidade |  |  |  |
| 4 | `ParamClass` | TEXT | — | S | `Exo`, `End` ou `Res` |  | 'Exo', 'End', 'Res' |  |
| 5 | `GCEquation` | TEXT | — | N | Equação quando `ParamClass ≠ Exo` (§7.2 do Documento 1) |  |  |  |
| 6 | `AppliesTo` | TEXT | — | N | Lista de `IDVPT` a que o parâmetro se aplica; vazio = todos |  |  |  |

### P08_SubgroupCorrelation

Correlação subgrupo × grupo genérico × grupo GREET · desde 0.9 · chave primária: **IDSG**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDSG** (P02_VehicleSubgroup) | INTEGER | PK · FK | S | Subgrupo |  |  |  |
| 2 | `IDVP` (P07_VehicleParam) | INTEGER | FK | S | Parâmetro dimensionador do subgrupo |  |  |  |
| 3 | `IDG` (P03_GenericGroup) | INTEGER | FK | S | Grupo genérico |  |  |  |
| 4 | `IDGG` (P04_GreetGroup) | TEXT | FK | S | Grupo GREET |  |  |  |
| 5 | `ExcludedVPT` | TEXT | — | N | Lista de `IDVPT` em que o subgrupo **não existe**; nesses veículos `GC = 0` e `ME = 0` |  |  |  |

### P09_Material

Lista de materiais · desde 0.9 · chave primária: **IDM**

Sua chave é usada em: C03_MassByMaterialGroup, C04_GHGByMaterialGroup, C06_BatteryMassByMaterial, C07_BatteryGHGByMaterial, C11_MassGHGByMaterial, C28_LightweightingEffect, D05_UserEmissionFactor, D14_UserMaterialShare, D16_UserBatteryShare, D19_EFChangeLog, P11_EmissionFactor, P16_MaterialShare, P20_BatteryMaterialShare, P31_MaintenanceItem, P31b_MaintenancePartShare, P57_MaterialEquivalence, P61_BRRouteFactor, P62_BRRouteShare, P76_LightweightMaterialMap.

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDM** | TEXT | PK | S | Material. **É texto**: além de códigos numéricos, a base usa `4a`, `4b`, `46a` e `46b` |  |  |  |
| 2 | `DsM` | TEXT | — | S | Nome do material |  |  |  |
| 3 | `Mspec` | TEXT | — | N | Especificação |  |  |  |
| 4 | `EFBasis` | TEXT | — | S | Base de aplicação do fator: `mass` (kg CO₂e/kg), `energy` (kg CO₂e/kWh), `vehicle` (kg CO₂e/veículo) |  | 'mass', 'energy', 'vehicle' |  |
| 5 | `EFBasisParam` (P07_VehicleParam) | INTEGER | FK | N | `IDVP` que fornece a base quando `EFBasis ≠ mass` (ex.: `5` para `IDM 86`) |  |  |  |
| 6 | `IsProcess` | INTEGER | — | S | 1 para pseudo-materiais de processo (montagem, descarte) |  | 0, 1 |  |
| 7 | `ShareRole` | TEXT | — | S | `material`, `process` ou `breakdown`. **Só os de papel `material` entram na soma que deve dar 1** |  | 'material', 'process', 'breakdown' |  |

### P10_EFVersion

Versões (listas) de fatores de emissão de materiais · desde 0.9 · chave primária: **IDEFV**

Sua chave é usada em: D02_EvaluationAlternative, D04_UserEFVersion, D05_UserEmissionFactor, D06_Analysis, D19_EFChangeLog, P11_EmissionFactor, P19_BatteryModel, P23_AssemblyParamVersion, P25_FuelEmissionFactor.

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDEFV** | TEXT | PK | S | Versão dos fatores: `G22`, `G23`, `G24`, `BR25BR`, `BR25m`, `BR25GLO`, … |  |  |  |
| 2 | `DsEFV` | TEXT | — | S | Nome da versão |  |  |  |
| 3 | `DateIDEFV` | DATE | — | S | Data de referência |  |  |  |
| 4 | `GWPSet` | TEXT | — | S | Conjunto de GWP: `AR6-100` (diretriz D12) |  |  |  |
| 5 | `SourceEFV` | TEXT | — | S | Fonte: `GREET 2022`, `FGV/Unicamp — Berço ao Portão / Fundep — Programa Move`, … |  |  |  |
| 6 | `LicenseEFV` | TEXT | — | N | Condições de redistribuição |  |  |  |
| 7 | `Origin` | TEXT | — | S | `Typed`, `Published`, `Own`; padrão `Typed` |  | 'Typed', 'Published', 'Own' | +0.11 |
| 8 | `SourceDocTitle` | TEXT | — | N | Título do documento de origem da lista |  |  | +0.11 |
| 9 | `SourceInstitution` | TEXT | — | N | Instituição que publica a lista |  |  | +0.11 |
| 10 | `SourceEdition` | TEXT | — | N | Edição do documento de origem |  |  | +0.11 |
| 11 | `SourceURL` | TEXT | — | N | Endereço do documento de origem |  |  | +0.11 |
| 12 | `SourceAccessDate` | TEXT | — | N | Data de acesso ao documento de origem |  |  | +0.11 |
| 13 | `ImportFile` | TEXT | — | N | Arquivo importado |  |  | +0.11 |
| 14 | `ImportHash` | TEXT | — | N | Hash SHA-256 do arquivo importado |  |  | +0.11 |
| 15 | `ImportedBy` | TEXT | — | N | Quem importou |  |  | +0.11 |
| 16 | `ImportedAt` | TEXT | — | N | Data e hora da importação |  |  | +0.11 |

### P11_EmissionFactor

Fatores de emissão por material e versão · desde 0.9 · chave primária: **IDM + IDEFV**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDM** (P09_Material) | TEXT | PK · FK | S | Material |  |  |  |
| 2 | **IDEFV** (P10_EFVersion) | TEXT | PK · FK | S | Versão dos fatores |  |  |  |
| 3 | `EF` | REAL | — | N | Fator de emissão; `EF ≥ 0` | conf. `P09.EFBasis` |  |  |
| 4 | `EFnotes` | TEXT | — | S | Procedência do valor. Obrigatório: identifica a fonte, a versão e se o dado foi processado. Quando o fator é nulo, registra que a emissão é contabilizada como zero por ausência de dado |  |  |  |
| 5 | `Route` | TEXT | — | N | `RECYCLED` (M), `VIRGIN_MAIN` (N), `VIRGIN_ALT` (O), `GREEN` (P) |  |  | +0.11 |
| 6 | `Region` | TEXT | — | N | Região do fator |  |  | +0.11 |
| 7 | `RefYear` | INTEGER | — | N | Ano de referência |  |  | +0.11 |
| 8 | `EFLow` | REAL | — | N | Limite inferior do fator, quando a fonte dá faixa |  |  | +0.11 |
| 9 | `EFHigh` | REAL | — | N | Limite superior do fator, quando a fonte dá faixa |  |  | +0.11 |

### P12_Powertrain

Motorizações (ICEV, HEV, SHEV, PHEV, SPHEV, BEV, FCEV, MHEV) · desde 0.9 · chave primária: **IDVPT**

Sua chave é usada em: D01_Vehicle, D07_AnalysisVehicle, D13_UserRecipe, D15_UserBatteryModel, P15_VehicleMaterialRecipe, P19_BatteryModel, P26_MarketVehicle, P35_VehicleParamDefaultRule, P40_PowertrainSystem, P46_CostRule, P53_CombinedPowerRule, P56_CombinedPowerFit, P58_GenericBatteryModel, P70_ReferenceSegment, R45_PowertrainSummary.

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDVPT** | TEXT | PK | S | trem de forca |  |  |  |
| 2 | `DsVPT` | TEXT | — | S | descricao |  |  |  |
| 3 | `IsCalculable` | INTEGER | — | S | 1 quando o núcleo sabe calcular este item; 0 quando só existe no catálogo |  | 0, 1 | +0.10 |

### P13_DesignType

Tipos de carroceria · desde 0.9 · chave primária: **IDVDT**

Sua chave é usada em: D01_Vehicle, D13_UserRecipe, P15_VehicleMaterialRecipe, P26_MarketVehicle, P29_VehicleCategory, P35_VehicleParamDefaultRule, P70_ReferenceSegment.

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDVDT** | TEXT | PK | S | tipo de carroceria |  |  |  |
| 2 | `DsVDT` | TEXT | — | S | descricao |  |  |  |
| 3 | `IsCalculable` | INTEGER | — | S | 1 quando o núcleo sabe calcular este item; 0 quando só existe no catálogo |  | 0, 1 | +0.10 |

### P14_VehicleSize

Portes de veículo · desde 0.9 · chave primária: **IDVS**

Sua chave é usada em: D01_Vehicle, D13_UserRecipe, P15_VehicleMaterialRecipe, P26_MarketVehicle, P29_VehicleCategory, P35_VehicleParamDefaultRule, P70_ReferenceSegment.

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDVS** | TEXT | PK | S | porte |  |  |  |
| 2 | `DsVS` | TEXT | — | S | descricao |  |  |  |

### P15_VehicleMaterialRecipe

Receitas de materiais (cabeçalho) · desde 0.9 · chave primária: **IDVMR**

Sua chave é usada em: D02_EvaluationAlternative, D13_UserRecipe, P16_MaterialShare, P63_RecipeBodyChassisMass.

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDVMR** | TEXT | PK | S | Receita de materiais |  |  |  |
| 2 | `IDVPT` (P12_Powertrain) | TEXT | FK | S | Trem de força típico da receita |  |  |  |
| 3 | `IDVDT` (P13_DesignType) | TEXT | FK | N | Carroceria típica |  |  |  |
| 4 | `IDVS` (P14_VehicleSize) | TEXT | FK | N | Porte típico |  |  |  |
| 5 | `DsVMR` | TEXT | — | N | Descrição |  |  |  |

### P16_MaterialShare

Participação de cada material por grupo GREET em cada receita · desde 0.9 · chave primária: **IDVMR + IDGG + IDM**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDVMR** (P15_VehicleMaterialRecipe) | TEXT | PK · FK | S | Receita |  |  |  |
| 2 | **IDGG** (P04_GreetGroup) | TEXT | PK · FK | S | Grupo GREET |  |  |  |
| 3 | **IDM** (P09_Material) | TEXT | PK · FK | S | Material |  |  |  |
| 4 | `MshareGG` | REAL | — | S | Participação mássica; `0 ≤ MshareGG ≤ 1` | fração | >= 0 |  |
| 5 | `MshareRaw` | REAL | — | N | REAL, opcional |  |  | +0.11 |

### P17_BatteryType

Tipos de bateria · desde 0.9 · chave primária: **IDBTy**

Sua chave é usada em: P18_BatteryTechnology.

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDBTy** | TEXT | PK | S | tipo de bateria |  |  |  |
| 2 | `DsBTy` | TEXT | — | S | descricao |  |  |  |

### P18_BatteryTechnology

Tecnologias de bateria · desde 0.9 · chave primária: **IDBTe**

Sua chave é usada em: D15_UserBatteryModel, P19_BatteryModel.

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDBTe** | TEXT | PK | S | tecnologia |  |  |  |
| 2 | `IDBTy` (P17_BatteryType) | TEXT | FK | S | tipo |  |  |  |
| 3 | `DsBTe` | TEXT | — | N | descricao |  |  |  |

### P19_BatteryModel

Modelos de bateria do GREET e seus parâmetros · desde 0.9 · chave primária: **IDBMd**

Sua chave é usada em: C06_BatteryMassByMaterial, C07_BatteryGHGByMaterial, D15_UserBatteryModel, P20_BatteryMaterialShare.

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDBMd** | TEXT | PK | S | Modelo de bateria; `'NA'` = veículo sem bateria de tração |  |  |  |
| 2 | `IDEFV` (P10_EFVersion) | TEXT | FK | N | Versão de fatores de origem |  |  |  |
| 3 | `IDVPT` (P12_Powertrain) | TEXT | FK | N | Trem de força de destino |  |  |  |
| 4 | `IDBTe` (P18_BatteryTechnology) | TEXT | FK | N | Tecnologia |  |  |  |
| 5 | `RefRange` | REAL | — | N | Autonomia de referência | km |  |  |
| 6 | `RefEnergy` | REAL | — | N | Capacidade de referência | kWh |  |  |
| 7 | `RefPower` | REAL | — | N | Potência de referência | kW |  |  |
| 8 | `RefWeight` | REAL | — | N | `HEV`: `RefPower × PowerDensity`; demais: `RefEnergy × EnergyDensity` | kg |  |  |
| 9 | `RefGHGIDBMd` | REAL | — | N | `HEV`: `RefWeight × GravimetricGHGDensity`; demais: `RefEnergy × EnergyGHGDensity` | kg CO₂e |  |  |
| 10 | `EnergyDensity` | REAL | — | N | `HEV`: `RefWeight / RefEnergy`; demais: exógeno | kg/kWh |  |  |
| 11 | `PowerDensity` | REAL | — | N | Exógeno | kg/kW |  |  |
| 12 | `GravimetricEnergyDensity` | REAL | — | N | `1 / EnergyDensity`, com `EnergyDensity ≠ 0` | kWh/kg |  |  |
| 13 | `GravimetricPowerDensity` | REAL | — | N | `1 / PowerDensity`, com `PowerDensity ≠ 0` | kW/kg |  |  |
| 14 | `GravimetricGHGDensity` | REAL | — | N | `HEV`: exógeno; demais: `RefGHGIDBMd / RefWeight` | kg CO₂e/kg |  |  |
| 15 | `EnergyGHGDensity` | REAL | — | N | `HEV`: `RefGHGIDBMd / RefEnergy`; demais: exógeno | kg CO₂e/kWh |  |  |
| 16 | `GHGMethod` | TEXT | — | S | `composition` (soma os materiais de `P20`), `gravimetric` (massa × `GravimetricGHGDensity`) ou `none` (sem bateria). Ver §11.5 do Documento 1 |  | 'composition', 'gravimetric', 'none' |  |
| 17 | `DsBMd` | TEXT | — | N | Descrição |  |  |  |

### P20_BatteryMaterialShare

Composição de materiais por modelo de bateria · desde 0.9 · chave primária: **IDBMd + IDGG + IDM**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDBMd** (P19_BatteryModel) | TEXT | PK · FK | S | Modelo de bateria |  |  |  |
| 2 | **IDGG** (P04_GreetGroup) | TEXT | PK · FK | S | Grupo GREET (`Iprinc` ou `Iaux`) |  |  |  |
| 3 | **IDM** (P09_Material) | TEXT | PK · FK | S | Material |  |  |  |
| 4 | `BMshareGG` | REAL | — | S | Participação mássica; renomeada de `BMshare` (divergência 1) | fração | >= 0 |  |

### P21_AssemblyProcess

Processos de montagem do veículo · desde 0.9 · chave primária: **IDAP**

Sua chave é usada em: C13_AssemblyGHG, D18_UserAssemblyEnergy, P22_AssemblyEnergy.

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDAP** | INTEGER | PK | S | Processo de montagem |  |  |  |
| 2 | `DsAP` | TEXT | — | S | Nome do processo |  |  |  |
| 3 | `IncludedInA` | INTEGER | — | S | 1 se o processo compõe o agregado **A (Assembling)**. `Paint Production` tem 0: é energia de produção de material, já contada pelo `IDM` da tinta |  | 0, 1 |  |
| 4 | `NotesAP` | TEXT | — | N | Observações |  |  |  |

### P22_AssemblyEnergy

Energia por processo de montagem e versão · desde 0.9 · chave primária: **IDAPV + IDAP + IDFuel**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDAPV** (P23_AssemblyParamVersion) | TEXT | PK · FK | S | Versão dos parâmetros de montagem |  |  |  |
| 2 | **IDAP** (P21_AssemblyProcess) | INTEGER | PK · FK | S | Processo |  |  |  |
| 3 | **IDFuel** (P24_EnergyCarrier) | TEXT | PK · FK | S | Portador de energia |  |  |  |
| 4 | `EnergyPerVehicle` | REAL | — | S | Energia do processo por veículo | MJ/veículo | >= 0 |  |
| 5 | `FuelShare` | REAL | — | S | Participação do portador no processo | fração | 0 a 1 |  |

### P23_AssemblyParamVersion

Versões dos parâmetros de montagem · desde 0.9 · chave primária: **IDAPV**

Sua chave é usada em: D02_EvaluationAlternative, D06_Analysis, P22_AssemblyEnergy.

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDAPV** | TEXT | PK | S | Versão dos parâmetros de montagem |  |  |  |
| 2 | `DsAPV` | TEXT | — | S | Nome |  |  |  |
| 3 | `DateIDAPV` | DATE | — | S | Data de referência |  |  |  |
| 4 | `Method` | TEXT | — | S | `from_EF` (lê o `IDM 99` de `P11` na versão `IDEFV` do cenário — **padrão**), `process` (calcula por `P22` × `P25`) ou `fixed` (usa o valor agregado) |  | 'from_EF', 'process', 'fixed' |  |
| 5 | `FixedGHGPerVehicle` | REAL | — | N | Valor agregado, quando `Method = fixed` | kg CO₂e/veículo |  |  |
| 6 | `Status` | TEXT | — | S | `recommended` ou `legacy`. Versões `legacy` existem para reproduzir resultados anteriores e não são selecionadas por padrão |  | 'recommended', 'legacy' |  |
| 7 | `IDEFVdefault` (P10_EFVersion) | TEXT | FK | N | Versão de fatores a que esta versão de montagem corresponde |  |  |  |
| 8 | `SourceAPV` | TEXT | — | S | Fonte |  |  |  |

### P24_EnergyCarrier

Vetores energéticos da montagem · desde 0.9 · chave primária: **IDFuel**

Sua chave é usada em: D18_UserAssemblyEnergy, P22_AssemblyEnergy, P25_FuelEmissionFactor.

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDFuel** | TEXT | PK | S | `ResidOil`, `Diesel`, `NaturalGas`, `Coal`, `Electricity` |  |  |  |
| 2 | `DsFuel` | TEXT | — | S | Descrição |  |  |  |

### P25_FuelEmissionFactor

Fatores de emissão dos vetores energéticos · desde 0.9 · chave primária: **IDFuel + IDEFV**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDFuel** (P24_EnergyCarrier) | TEXT | PK · FK | S | Portador |  |  |  |
| 2 | **IDEFV** (P10_EFVersion) | TEXT | PK · FK | S | Versão dos fatores |  |  |  |
| 3 | `EFfuel` | REAL | — | S | Fator de emissão; é aqui que entram os fatores brasileiros (D13) | g CO₂e/MJ |  |  |
| 4 | `EFfuelNotes` | TEXT | — | N | Rastreabilidade |  |  |  |

### P26_MarketVehicle

Veículos de mercado (guia Market Vehicles) · desde 0.10 · chave primária: **IDMV**

Sua chave é usada em: D06_Analysis, D07_AnalysisVehicle, P27_MarketVehicleParam, P29_VehicleCategory, P47_MarketSales, P50_MarketVehiclePBEV, P73_PBEVAssociation.

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDMV** | INTEGER | PK | S | Veículo de mercado |  |  |  |
| 2 | `DsMV` | TEXT | — | S | ID Vehicle da planilha (parâmetro 1), como `FIAT ARGO` |  |  |  |
| 3 | `Brand` | TEXT | — | N | Marca |  |  |  |
| 4 | `Model` | TEXT | — | N | Modelo |  |  |  |
| 5 | `IDVPT` (P12_Powertrain) | TEXT | FK | S | Motorização |  |  |  |
| 6 | `IDVDT` (P13_DesignType) | TEXT | FK | S | Carroceria |  |  |  |
| 7 | `IDVS` (P14_VehicleSize) | TEXT | FK | S | Porte |  |  |  |
| 8 | `IDLR` | TEXT | — | S | `Regular` ou `Luxury` |  | 'Regular', 'Luxury' |  |
| 9 | `Fuel` | TEXT | — | N | Combustível declarado |  |  |  |
| 10 | `MarketGroup` | TEXT | — | N | Grupo de mercado (`HATCH C`, `SUV C`, …, `Other`) |  |  |  |
| 11 | `SalesClass` | TEXT | — | S | `V` (60 automóveis mais licenciados), `CL` (50 comerciais leves) ou `ND` |  | 'V', 'CL', 'ND' |  |
| 12 | `SalesRefYear` | INTEGER | — | N | Ano dos licenciamentos gravados na planilha |  |  |  |
| 13 | `SalesUnits` | INTEGER | — | N | Unidades licenciadas nesse ano. Substituído por `P47` na Fase B |  |  |  |
| 14 | `IsSelecao` | INTEGER | — | S | 1 para os seis veículos SELEÇÃO |  | 0, 1 |  |
| 15 | `IDMVRepresentative` (P26_MarketVehicle) | INTEGER | FK | N | Para um SELEÇÃO, o veículo real de que herda os parâmetros não ponderados |  |  |  |
| 16 | `SheetRow` | INTEGER | — | N | Linha na planilha |  |  |  |
| 17 | `NotesMV` | TEXT | — | N | Observação |  |  |  |
| 18 | `SourceMV` | TEXT | — | N | Fonte dos dados |  |  |  |
| 19 | `IsPending` | INTEGER | — | S | 0 = veículo da planilha ou completo; 1 = incluído pelo Master a partir de um boletim da FENABRAVE (T40), ainda sem parâmetros em `P27`. Pendente pareia com o boletim, mas fica fora das listas do usuário (T02, T03), da ponderação (T42) e do `ParamBaseHash`. Coluna do B2 (24/11/2026) |  | 0, 1 | +0.12 |

### P27_MarketVehicleParam

Valores dos 58 parâmetros por veículo de mercado, com a classe do valor · desde 0.10 · chave primária: **IDMV + IDMP**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDMV** (P26_MarketVehicle) | INTEGER | PK · FK | S | Veículo |  |  |  |
| 2 | **IDMP** (P54_MarketParam) | INTEGER | PK · FK | S | Parâmetro |  |  |  |
| 3 | `Value` | REAL | — | N | Valor numérico |  |  |  |
| 4 | `ValueText` | TEXT | — | N | Valor textual |  |  |  |
| 5 | `ValueClass` | TEXT | — | S | Classe do valor: `Man` (fabricante), `Def` (regra de valor padrão), `Calc` (calculado), `Eng` (estimativa de engenharia), `PBEV`, `Avg` (média ponderada do SELEÇÃO) ou `Rep` (copiado do representativo) |  | 'Man', 'Def', 'Calc', 'Eng', 'PBEV', 'Avg', 'Rep' |  |

### P28_PBEVRecord

Registros do PBEV/INMETRO · desde 0.10 · chave primária: **IDPBR**

Sua chave é usada em: P50_MarketVehiclePBEV, P55_PBEVRecordValue, P73_PBEVAssociation.

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDPBR** | INTEGER | PK | S | Registro |  |  |  |
| 2 | `IDPBE` (P36_PBEVEdition) | TEXT | FK | S | Edição |  |  |  |
| 3 | `MatchKey` | TEXT | — | S | Chave padronizada de cruzamento: marca, espaço, modelo, em maiúsculas |  |  |  |
| 4 | `Brand` | TEXT | — | S | Marca |  |  |  |
| 5 | `Model` | TEXT | — | S | Modelo |  |  |  |
| 6 | `Version` | TEXT | — | N | Versão |  |  |  |
| 7 | `SheetRow` | INTEGER | — | N | Linha na planilha |  |  |  |

### P29_VehicleCategory

Categorias A0 a A5, SELEÇÃO e veículo representativo · desde 0.10 · chave primária: **IDVC**

Sua chave é usada em: D06_Analysis, P70_ReferenceSegment.

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDVC** | TEXT | PK | S | Categoria, de `A0` a `A5` |  |  |  |
| 2 | `DsVC` | TEXT | — | S | Nome, como `Hatch Compact Regular` |  |  |  |
| 3 | `CaseDigit` | INTEGER | — | S | Dígito da categoria no rótulo dos casos (`A0` → casos `A01` a `A06`) |  | 0 a 9 |  |
| 4 | `IDVDT` (P13_DesignType) | TEXT | FK | S | Carroceria |  |  |  |
| 5 | `IDVS` (P14_VehicleSize) | TEXT | FK | S | Porte |  |  |  |
| 6 | `IDLR` | TEXT | — | S | `Regular` ou `Luxury` |  | 'Regular', 'Luxury' |  |
| 7 | `MarketGroup` | TEXT | — | N | Grupo de mercado de onde saem os ICEV elegíveis como referência |  |  |  |
| 8 | `IDMVSelecao` (P26_MarketVehicle) | INTEGER | FK | S | Veículo SELEÇÃO da categoria |  |  |  |
| 9 | `IDMVRepresentative` (P26_MarketVehicle) | INTEGER | FK | N | Veículo real representativo |  |  |  |

### P30_ControlParam

Catálogo de parâmetros do i3ET Control Panel (Basic, Expert, Expanded) · desde 0.10 · chave primária: **IDCP**

Sua chave é usada em: D08_ControlParamValue, D24_UserScenarioValue, P39_TestNorm, P40_PowertrainSystem, P41_VehicleFuel, P45_CostGroup, P46_CostRule, P58_GenericBatteryModel, P61_BRRouteFactor, P62_BRRouteShare, P64_ParamRevision, P67_ParamAlertParam, P69_ParamRangeAccept, P76_LightweightMaterialMap, P78_SensitivityScenarioValue, P79_SensitivityDefault.

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDCP** | TEXT | PK | S | Código do parâmetro, como `X23` |  |  |  |
| 2 | `Cell` | TEXT | — | S | Célula do valor no Control Panel |  |  |  |
| 3 | `Section` | TEXT | — | S | Seção (`UPP`, `PET`, `LMP`, `FEF`, `MEF`, `AUC`, `LWP`) |  |  |  |
| 4 | `Level` | TEXT | — | S | `B` (Basic), `E` (Expert) ou `X` (Expanded) |  | 'B', 'E', 'X' |  |
| 5 | `DsCP` | TEXT | — | S | Nome |  |  |  |
| 6 | `utCP` | TEXT | — | N | Unidade |  |  |  |
| 7 | `IsCalculated` | INTEGER | — | S | 1 quando a planilha calcula o valor |  | 0, 1 |  |
| 8 | `DefaultValue` | REAL | — | N | Valor do Expert no arquivo de referência |  |  |  |
| 9 | `DefaultText` | TEXT | — | N | Valor textual, para parâmetros de escolha |  |  |  |
| 10 | `BasicValue` | REAL | — | N | Valor próprio do bloco Basic, quando existe |  |  |  |
| 11 | `BasicCell` | TEXT | — | N | Célula do valor Basic |  |  |  |
| 12 | `MinValue` | REAL | — | N | Mínimo da faixa usual |  |  |  |
| 13 | `MostFrequent` | REAL | — | N | Valor mais frequente |  |  |  |
| 14 | `MaxValue` | REAL | — | N | Máximo da faixa usual |  |  |  |
| 15 | `Distribution` | TEXT | — | N | Distribuição de probabilidade |  |  |  |
| 16 | `StdDev` | REAL | — | N | Desvio padrão |  |  |  |
| 17 | `Reference` | TEXT | — | N | Fonte bibliográfica |  |  |  |
| 18 | `UsedByModule` | TEXT | — | N | Módulo que consome o parâmetro: `M1M2`, `M3`, `M4`, `M5`, `M6` ou `UI` |  |  |  |

### P31_MaintenanceItem

Itens de reposição da manutenção · desde 0.11 · chave primária: **IDMI**

Sua chave é usada em: C15_Replacement, D10_Item, P31b_MaintenancePartShare.

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDMI** | TEXT | PK | S | `TIRE`, `BATT_AUX`, `BATT_TRAC`, `FLD_77` a `FLD_83` |  |  |  |
| 2 | `DsMI` | TEXT | — | S | Nome |  |  |  |
| 3 | `ItemKind` | TEXT | — | S | `PART`, `BATTERY` ou `FLUID` |  | 'PART', 'BATTERY', 'FLUID' |  |
| 4 | `IDGG` (P04_GreetGroup) | TEXT | FK | N | Grupo GREET reposto (`Iaux`, `Iprinc`, `K`) |  |  |  |
| 5 | `IDM` (P09_Material) | TEXT | FK | N | Material do fluido (77 a 83) |  |  |  |
| 6 | `IntervalKm` | REAL | — | N | Intervalo de reposição, km; nulo = item inativo |  |  |  |
| 7 | `IntervalSource` | TEXT | — | S | `i3ET-compatible` ou `Entered` |  | 'i3ET-compatible', 'Entered' |  |
| 8 | `RefCount` | REAL | — | N | Contagem da planilha (teste de paridade) |  |  |  |
| 9 | `MassPerUnitKg` | REAL | — | N | Só `PART`: 9,0718 kg por jogo |  |  |  |
| 10 | `NotesMI` | TEXT | — | N | Origem da célula |  |  |  |

### P31b_MaintenancePartShare

Composição do jogo de pneus · desde 0.11 · chave primária: **IDMI + IDM**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDMI** (P31_MaintenanceItem) | TEXT | PK · FK | S | FK→P31 |  |  |  |
| 2 | **IDM** (P09_Material) | TEXT | PK · FK | S | FK→P09 |  |  |  |
| 3 | `Share` | REAL | — | S | REAL; aço 1/3, borracha 2/3 |  |  |  |
| 4 | `NotesMPS` | TEXT | — | N | Origem da participação |  |  |  |

### P32_CorrectiveMaintenance

Manutenção corretiva (extensão do aplicativo, 0% nesta fase) · desde 0.11 · chave primária: **IDCM**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDCM** | INTEGER | PK | S | Registro da manutenção corretiva |  |  |  |
| 2 | `CorrectivePct` | REAL | — | S | REAL, 0 por padrão |  | >= 0 |  |
| 3 | `Basis` | TEXT | — | S | `PART_MASS_SHARE` ou `PRODUCTION_GHG_SHARE` |  | 'PART_MASS_SHARE', 'PRODUCTION_GHG_SHARE' |  |
| 4 | `SourceCM` | TEXT | — | S | texto; "extensão sem fonte" enquanto 0 |  |  |  |

### P35_VehicleParamDefaultRule

Regras de valor padrão dos parâmetros do veículo · desde 0.10 · chave primária: **IDDRV + IDMP + RuleSeq**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDDRV** (P49_DefaultRuleVersion) | TEXT | PK · FK | S | Versão da regra |  |  |  |
| 2 | **IDMP** (P54_MarketParam) | INTEGER | PK · FK | S | Parâmetro que recebe o valor padrão |  |  |  |
| 3 | **RuleSeq** | INTEGER | PK | S | Ordem de avaliação |  |  |  |
| 4 | `IDVPT` (P12_Powertrain) | TEXT | FK | N | Critério: motorização |  |  |  |
| 5 | `IDVDT` (P13_DesignType) | TEXT | FK | N | Critério: carroceria |  |  |  |
| 6 | `IDVS` (P14_VehicleSize) | TEXT | FK | N | Critério: porte |  |  |  |
| 7 | `IDLR` | TEXT | — | N | Critério: `Regular` ou `Luxury` |  |  |  |
| 8 | `PowerMinHP` | REAL | — | N | Critério: potência do motor a combustão maior ou igual, em hp |  |  |  |
| 9 | `PowerMaxHP` | REAL | — | N | Critério: potência menor que, em hp |  |  |  |
| 10 | `AreaMin` | REAL | — | N | Critério: área (comprimento × largura) maior ou igual, em m² |  |  |  |
| 11 | `AreaMax` | REAL | — | N | Critério: área menor que, em m² |  |  |  |
| 12 | `Value` | REAL | — | N | Valor atribuído, ou multiplicador quando `FactorOfIDMP` está preenchido |  |  |  |
| 13 | `ValueText` | TEXT | — | N | Valor textual atribuído (porte; fórmula da potência combinada) |  |  |  |
| 14 | `FactorOfIDMP` (P54_MarketParam) | INTEGER | FK | N | Parâmetro que `Value` multiplica (partida = 0,03 × potência do motor a combustão) |  |  |  |
| 15 | `SourceCell` | TEXT | — | N | Célula de origem |  |  |  |

### P36_PBEVEdition

Edições do PBEV/INMETRO · desde 0.10 · chave primária: **IDPBE**

Sua chave é usada em: D07_AnalysisVehicle, P28_PBEVRecord, P50_MarketVehiclePBEV, P73_PBEVAssociation.

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDPBE** | TEXT | PK | S | Edição, como `PBEV2026` |  |  |  |
| 2 | `EditionYear` | INTEGER | — | S | Ano |  |  |  |
| 3 | `EditionVersion` | TEXT | — | N | Versão dentro do ano |  |  |  |
| 4 | `SourcePBE` | TEXT | — | S | Fonte (arquivo ou endereço) |  |  |  |
| 5 | `PublishedAt` | DATE | — | N | Data de publicação |  |  |  |
| 6 | `ImportedAt` | TEXT | — | N | Data e hora da importação |  |  |  |
| 7 | `RecordCount` | INTEGER | — | N | Registros da edição |  |  |  |
| 8 | `NotesPBE` | TEXT | — | N | Observações |  |  |  |
| 9 | `TitlePBE` | TEXT | — | N | Título na biblioteca do PBEV, editável pelo master na T39 (desde 03/12/2026, B2f; ver `docs/11`, 4f) |  |  | +0.12 |

### P37_TestCycle

 · desde 0.13 · chave primária: **IDTC**

Sua chave é usada em: C17_CycleStatistics, C18_TractiveEnergy, P38_TestCyclePoint, P39_TestNorm.

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDTC** | TEXT | PK | S | Código do ciclo: NBR6601, NBR7024, FTP75, HWFET, NEDC, WLTC3B |  |  |  |
| 2 | `DsTC` | TEXT | — | S | Nome do ciclo |  |  |  |
| 3 | `Kind` (P68_ParamReviewNote) | TEXT | ref | S | Tipo: Urban, Road ou Combined |  | 'Urban', 'Road', 'Combined' |  |
| 4 | `DurationS` | INTEGER | — | S | Duração, em segundos (número de pontos de `P38`) | s | > 0 |  |
| 5 | `DistanceKm` | REAL | — | S | Distância do ciclo, soma de v/3,6 + a/2 em todos os segundos (conferência da regra I63) | km | > 0 |  |
| 6 | `SourceSheet` | TEXT | — | N | Guia de cálculo da planilha de onde a série foi lida (EID-ICEV_…) |  |  |  |
| 7 | `SourceRange` | TEXT | — | N | Intervalo da série na guia de cálculo (colunas C, D e E) |  |  |  |
| 8 | `SpeedSource` | TEXT | — | N | Guia de ciclo de onde a planilha tira a velocidade |  |  |  |
| 9 | `Reference` | TEXT | — | N | Norma ou publicação do ciclo |  |  |  |
| 10 | `NotesTC` | TEXT | — | N | Observações, como a distância gravada na planilha |  |  |  |

### P38_TestCyclePoint

 · desde 0.13 · chave primária: **IDTC + Second**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDTC** (P37_TestCycle) | TEXT | PK · FK | S | Ciclo |  |  |  |
| 2 | **Second** | INTEGER | PK | S | Segundo do ciclo, de 1 até `DurationS`, sem lacunas | s | >= 1 |  |
| 3 | `SpeedKmh` | REAL | — | S | Velocidade no início do segundo | km/h | >= 0 |  |
| 4 | `AccelMs2` | REAL | — | S | Aceleração do segundo, gravada como na planilha (coluna E), não recalculada, para a paridade ser exata | m/s² |  |  |

### P39_TestNorm

 · desde 0.13 · chave primária: **IDTN + IDTC**

Sua chave é usada em: C17_CycleStatistics, C18_TractiveEnergy, C19_EnergyIntensity, C20_PowerSizing.

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDTN** | TEXT | PK | S | Norma: NBR, EPA, NEDC ou WLTC (`P30` `X31` escolhe a ativa) |  | 'NBR', 'EPA', 'NEDC', 'WLTC' |  |
| 2 | **IDTC** (P37_TestCycle) | TEXT | PK · FK | S | Ciclo que compõe a norma |  |  |  |
| 3 | `SeqTN` | INTEGER | — | S | Ordem do ciclo na norma (1 = urbano) |  | >= 1 |  |
| 4 | `Weight` | REAL | — | S | Peso do ciclo na média da norma, valor de referência da planilha |  |  |  |
| 5 | `WeightIDCP` (P30_ControlParam) | TEXT | FK | N | Parâmetro que dá o peso no projeto (`M3E47`, `M3E48`): o ciclo 1 recebe o valor, o ciclo 2 recebe 1 − valor. Vazio = peso fixo 1 |  |  |  |
| 6 | `DsTN` | TEXT | — | S | Nome da norma |  |  |  |

### P40_PowertrainSystem

 · desde 0.13 · chave primária: **IDVPT**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDVPT** (P12_Powertrain) | TEXT | PK · FK | S | Motorização |  |  |  |
| 2 | `SeqPS` | INTEGER | — | S | Ordem de apresentação (ICEV, HEV, SHEV, PHEV, SPHEV, BEV, como no M4) |  |  |  |
| 3 | `PathKind` | TEXT | — | S | Caminho da energia: Combustion, Series, PlugInParallel, PlugInSeries ou Electric |  | 'Combustion', 'Series', 'PlugInParallel', 'PlugInSeries', 'Electric' |  |
| 4 | `EngineEffRule` | TEXT | — | N | Qual eficiência de motor a combustão usar (ICEV, HEV, PHEV); a tecnologia (GE Compact, GE ou Diesel) sai do combustível e da cilindrada contra `CPV35` |  |  |  |
| 5 | `TransmissionIDCP` (P30_ControlParam) | TEXT | FK | S | Eficiência da transmissão (`X50` CV ou `X62` EV) |  |  |  |
| 6 | `MotorEffIDCP` (P30_ControlParam) | TEXT | FK | N | Eficiência do motor elétrico de tração (`X61`) |  |  |  |
| 7 | `RangeExtenderIDCP` (P30_ControlParam) | TEXT | FK | N | Eficiência do motor a combustão estacionário dos híbridos série (`X51`) |  |  |  |
| 8 | `PlugIDCP` (P30_ControlParam) | TEXT | FK | N | Eficiência da carga na tomada (`X58`) |  |  |  |
| 9 | `RTEIDCP` (P30_ControlParam) | TEXT | FK | N | Eficiência de ida e volta da bateria (`X59`) |  |  |  |
| 10 | `PowerElecIDCP` (P30_ControlParam) | TEXT | FK | N | Eficiência da eletrônica de potência, com o inversor (`X60`) |  |  |  |
| 11 | `GeneratorIDCP` (P30_ControlParam) | TEXT | FK | N | Eficiência do gerador e da retificação (`X52`) |  |  |  |
| 12 | `RBUsageIDCP` (P30_ControlParam) | TEXT | FK | N | Uso da frenagem regenerativa (`X63`) |  |  |  |
| 13 | `UFIDCP` (P30_ControlParam) | TEXT | FK | N | Fator de utilização dos plug-in (`X30`) |  |  |  |
| 14 | `IdleSavingIDCP` (P30_ControlParam) | TEXT | FK | N | Economia de energia em marcha lenta (`F84`, `F85`, `F86`) |  |  |  |
| 15 | `AuxIDCP` (P30_ControlParam) | TEXT | FK | N | Sistemas auxiliares (`X64` CV, `X65` EV) |  |  |  |
| 16 | `RBInEID` | INTEGER | — | S | 1 = a rodada EID usa frenagem regenerativa |  | 0, 1 |  |
| 17 | `RBInPD` | INTEGER | — | S | 1 = a rodada PD usa frenagem regenerativa (o ICEV não, M3 AD9) |  | 0, 1 |  |
| 18 | `ICEPowerRule` | TEXT | — | S | Potência do motor a combustão: Reference (a informada do ICEV de referência), Scaled (exigida × folga), FromTraction (motor elétrico ÷ cadeia dos híbridos série) ou None |  | 'Reference', 'Scaled', 'FromTraction', 'None' |  |
| 19 | `EEPowerRule` | TEXT | — | S | Potência do motor elétrico: Scaled, ShareOfICE (motor a combustão × `EEShareIDCP`) ou None |  | 'Scaled', 'ShareOfICE', 'None' |  |
| 20 | `GenPowerRule` | TEXT | — | S | Gerador: EqualsEE (HEV), EqualsICE (híbridos série) ou None |  | 'EqualsEE', 'EqualsICE', 'None' |  |
| 21 | `EEShareIDCP` (P30_ControlParam) | TEXT | FK | N | Razão motor elétrico / motor a combustão do HEV (`M4P42`) |  |  |  |
| 22 | `BatteryRule` | TEXT | — | S | Bateria: Range (pela autonomia), Parameter (kWh escolhido) ou None |  | 'Range', 'Parameter', 'None' |  |
| 23 | `BatteryRangeIDCP` (P30_ControlParam) | TEXT | FK | N | Autonomia elétrica alvo (`X23` BEV, `X24` PHEV e SPHEV) |  |  |  |
| 24 | `BatteryUsableIDCP` (P30_ControlParam) | TEXT | FK | N | Fator de capacidade utilizável ao longo da vida (`X53` BEV, `X54` PHEV e SPHEV) |  |  |  |
| 25 | `BatteryKWhIDCP` (P30_ControlParam) | TEXT | FK | N | Energia da bateria escolhida (`M4W73`, HEV e SHEV) |  |  |  |
| 26 | `TankVolumeIDCP` (P30_ControlParam) | TEXT | FK | N | Volume do tanque de combustível da motorização (`M4U75` a `M4Y75`; vazio no BEV), usado na forma Separate da massa adicional |  |  |  |
| 27 | `SourceCells` | TEXT | — | N | Células da planilha que a regra reproduz |  |  |  |
| 28 | `NotesPS` | TEXT | — | N | Fórmula do caminho de eficiência e observações |  |  |  |

### P41_VehicleFuel

 · desde 0.14 · chave primária: **IDVF**

Sua chave é usada em: C24_UsePhaseEnergy, C25_UsePhaseGHG, C26_CradleToGrave, C27_CumulativeGHG, C30_CostCashFlow, C31_LifeCycleCost, C36_SensitivityPoint, P75_FuelFactorReference.

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDVF** | TEXT | PK | S | Código: ELEC, E100, ETHA, GASA, GASC, B100, DSLA, DSLB, CBM, CNG, VMB |  |  |  |
| 2 | `DsVF` | TEXT | — | S | Nome do energético |  |  |  |
| 3 | `SeqVF` | INTEGER | — | S | Ordem de apresentação |  |  |  |
| 4 | `Kind` (P68_ParamReviewNote) | TEXT | ref | S | Electricity, Liquid ou Gas |  | 'Electricity', 'Liquid', 'Gas' |  |
| 5 | `Role` | TEXT | — | S | Single (usado como está), Component (só entra em mistura) ou Blend (mistura) |  | 'Single', 'Component', 'Blend' |  |
| 6 | `UnitVF` | TEXT | — | S | Unidade de venda: kWh, L ou Nm3 |  | 'kWh', 'L', 'Nm3' |  |
| 7 | `MJIDCP` (P30_ControlParam) | TEXT | FK | N | Parâmetro com o conteúdo energético (MJ por unidade); vazio nas misturas |  |  |  |
| 8 | `GHGIDCP` (P30_ControlParam) | TEXT | FK | N | Parâmetro com o fator do poço à roda (g CO₂e/MJ); vazio nas misturas e quando o fator é razão de outro |  |  |  |
| 9 | `GHGRatioIDCP` (P30_ControlParam) | TEXT | FK | N | Parâmetro da razão sobre o fator de outro energético (`F100R` no anidro) |  |  |  |
| 10 | `GHGBaseIDVF` (P41_VehicleFuel) | TEXT | FK | N | Energético cujo fator a razão multiplica (E100 no anidro) |  |  |  |
| 11 | `FossilIDVF` (P41_VehicleFuel) | TEXT | FK | N | Componente fóssil da mistura |  |  |  |
| 12 | `BioIDVF` (P41_VehicleFuel) | TEXT | FK | N | Componente renovável da mistura |  |  |  |
| 13 | `ShareIDCP` (P30_ControlParam) | TEXT | FK | N | Parâmetro do teor do componente renovável, em volume |  |  |  |
| 14 | `EngineFamily` | TEXT | — | N | Família do motor a combustão nos cenários de uso: GE (flex) ou Diesel |  |  |  |
| 15 | `ScenarioLabel` | TEXT | — | N | Rótulo do cenário de combustível (o mesmo de `X19`, quando existe); vazio = não é cenário. Nas telas, o teor final do rótulo de uma mistura acompanha o parâmetro (`Gasoline E30` com `X20` = 0,27 aparece como `Gasoline E27`); a correspondência com `X19` ignora o teor |  |  |  |
| 16 | `SourceCells` | TEXT | — | N | Células da planilha que o registro reproduz |  |  |  |
| 17 | `NotesVF` | TEXT | — | N | Observações |  |  |  |

### P42_DailyDistanceCurve

 · desde 0.14 · chave primária: **IDProfile + Segment**

Sua chave é usada em: C23_UtilityFactor.

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDProfile** | TEXT | PK | S | Perfil: SAE_J2841_EPA_USA, NBR_16567, WLTC_EU (o mesmo texto de `X27`) |  |  |  |
| 2 | **Segment** | INTEGER | PK | S | Trecho 1, 2 ou 3 |  | 1 a 3 |  |
| 3 | `UpperKm` | REAL | — | N | Limite superior do trecho; vazio no último | km |  |  |
| 4 | `CoefA` | REAL | — | S | Coeficiente de d³ |  |  |  |
| 5 | `CoefB` | REAL | — | S | Coeficiente de d² |  |  |  |
| 6 | `CoefC` | REAL | — | S | Coeficiente de d |  |  |  |
| 7 | `CoefK` | REAL | — | S | Constante |  |  |  |
| 8 | `DsProfile` | TEXT | — | S | Nome do perfil |  |  |  |
| 9 | `Reference` | TEXT | — | N | Células e norma de origem |  |  |  |

### P44_LightweightMaterial

 · desde 0.15 · chave primária: **IDLM**

Sua chave é usada em: P76_LightweightMaterialMap.

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDLM** | TEXT | PK | S | Código LM01 a LM45, na ordem da planilha |  |  |  |
| 2 | `SeqLM` | INTEGER | — | S | Ordem |  |  |  |
| 3 | `MaterialType` | TEXT | — | S | Família (Steel, Aluminium, Magnesium, Composite, Polymer, Battery…) |  |  |  |
| 4 | `DsLM` | TEXT | — | S | Material / designação (único) |  |  |  |
| 5 | `MaterialClass` | TEXT | — | N | Classe do material |  |  |  |
| 6 | `Applications` | TEXT | — | N | Aplicações automotivas típicas |  |  |  |
| 7 | `YoungModulusGPa` | REAL | — | N | Módulo de elasticidade | GPa |  |  |
| 8 | `YieldStrengthMPa` | REAL | — | N | Limite de escoamento | MPa |  |  |
| 9 | `UTSMPa` | REAL | — | N | Limite de resistência | MPa |  |  |
| 10 | `DensityGcm3` | REAL | — | N | Densidade | g/cm³ |  |  |
| 11 | `MSRDesign` | REAL | — | N | MSR de projeto equivalente ao aço comum | kg/kg |  |  |
| 12 | `ReplacementPotential` | REAL | — | N | Potencial de substituição num veículo médio | fração |  |  |
| 13 | `AreaRatio` | REAL | — | N | Razão de área (base resistência) |  |  |  |
| 14 | `WeightRatio` | REAL | — | N | Razão de peso (base resistência) |  |  |  |
| 15 | `MSRStrength` | REAL | — | N | MSR pela resistência | kg/kg |  |  |
| 16 | `MSRChosen` | REAL | — | N | MSR escolhido na biblioteca | kg/kg |  |  |
| 17 | `RecycledContent` | TEXT | — | N | Conteúdo reciclado |  |  |  |
| 18 | `CO2ePrimary` | REAL | — | N | Pegada do material primário | kg CO₂e/kg |  |  |
| 19 | `CO2eRecycled` | REAL | — | N | Pegada do material reciclado | kg CO₂e/kg |  |  |
| 20 | `EnergyPrimaryMJkg` | REAL | — | N | Energia incorporada, primário | MJ/kg |  |  |
| 21 | `EnergyRecycledMJkg` | REAL | — | N | Energia incorporada, reciclado | MJ/kg |  |  |
| 22 | `CostUSDkg` | REAL | — | N | Custo indicativo | US$/kg |  |  |
| 23 | `PriceRange` | TEXT | — | N | Faixa de preço | US$/kg |  |  |
| 24 | `Composition` | TEXT | — | N | Composição química e, nas baterias, densidade de energia, ciclos, vantagens e limitações |  |  |  |
| 25 | `RefIDs` | TEXT | — | N | Identificadores das referências |  |  |  |
| 26 | `Authors` | TEXT | — | N | Autores |  |  |  |
| 27 | `Title` | TEXT | — | N | Título |  |  |  |
| 28 | `Source` (P74_AdoptedEdition) | TEXT | ref | N | Periódico ou fonte |  |  |  |
| 29 | `SourceYear` | TEXT | — | N | Ano |  |  |  |
| 30 | `DOI` | TEXT | — | N | DOI ou URL |  |  |  |
| 31 | `ReviewStatus` | TEXT | — | N | Situação da revisão (GREEN, YELLOW, RED) |  |  |  |
| 32 | `ValidationNotes` | TEXT | — | N | Notas da validação |  |  |  |
| 33 | `RecommendedUse` | TEXT | — | N | Uso recomendado |  |  |  |
| 34 | `SourceCells` | TEXT | — | N | Células da planilha |  |  |  |

### P45_CostGroup

 · desde 0.16 · chave primária: **IDCG**

Sua chave é usada em: C29_VehiclePrice.

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDCG** | TEXT | PK | S | Código do grupo de custo (BODY_CHASSIS, POWERTRAIN, ELECTRIC, BATTERY) |  |  |  |
| 2 | `SeqCG` | INTEGER | — | S | Ordem de exibição |  |  |  |
| 3 | `DsCG` | TEXT | — | S | Nome do grupo, como na planilha |  |  |  |
| 4 | `MassGroups` | TEXT | — | N | Grupos de massa do B1 somados no grupo, separados por vírgula (A,B; D,E; C,F,G); vazio na bateria |  |  |  |
| 5 | `Basis` | TEXT | — | S | Base do custo: `kg` (massa) ou `kWh` (energia da bateria de tração) |  | 'kg', 'kWh' |  |
| 6 | `CostIDCP` (P30_ControlParam) | TEXT | FK | N | Parâmetro do custo unitário (`X111` a `X113`); vazio na bateria, cujo preço por kWh vem de `P46.BatteryPriceIDCP` |  |  |  |
| 7 | `UsesLW` | INTEGER | — | S | 1 = com a redução de massa ligada, a massa inclui o Δ do M5 e o custo por kg passa a ser o do B5 (`C28`) |  | 0, 1 |  |
| 8 | `SourceCells` | TEXT | — | N | Células da planilha |  |  |  |
| 9 | `NotesCG` | TEXT | — | N | Observações |  |  |  |

### P46_CostRule

 · desde 0.16 · chave primária: **IDVPT**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDVPT** (P12_Powertrain) | TEXT | PK · FK | S | Motorização |  |  |  |
| 2 | `SeqCR` | INTEGER | — | S | Ordem, a dos blocos do M6 |  |  |  |
| 3 | `DepFirstIDCP` (P30_ControlParam) | TEXT | FK | S | Depreciação do 1º ano (`F193`, `F195`, `F197`, `F199`) |  |  |  |
| 4 | `DepRateIDCP` (P30_ControlParam) | TEXT | FK | S | Taxa anual de depreciação, geométrica (`F194`, `F196`, `F198`, `F200`) |  |  |  |
| 5 | `MaintRatioIDCP` (P30_ControlParam) | TEXT | FK | N | Razão da manutenção em relação ao ICEV (`F202` a `F204`); vazio = 1 (o ICEV) |  |  |  |
| 6 | `BatteryPriceIDCP` (P30_ControlParam) | TEXT | FK | N | Preço da bateria de tração por kWh (`X106`, `X108`, `X110`); vazio = sem bateria de tração |  |  |  |
| 7 | `ElecHomeIDCP` (P30_ControlParam) | TEXT | FK | N | Parcela da eletricidade carregada em casa (`F185`; `LCC_PHEV_HOME`); vazio = não usa eletricidade da rede |  |  |  |
| 8 | `ElecCompanyIDCP` (P30_ControlParam) | TEXT | FK | N | Parcela carregada em empresas; o eletroposto é o restante |  |  |  |
| 9 | `HomeChargerIDCP` (P30_ControlParam) | TEXT | FK | N | Parâmetro "yes/no" dos carregadores domésticos (`F188`); vazio = não |  |  |  |
| 10 | `PublicChargerIDCP` (P30_ControlParam) | TEXT | FK | N | Parâmetro "yes/no" dos carregadores públicos (`F189`); vazio = não |  |  |  |
| 11 | `SubsidyIDCP` (P30_ControlParam) | TEXT | FK | S | Subsídio do governo, % do preço (`LCC_SUBSIDY_*`, `F191`) |  |  |  |
| 12 | `ReplaceBattery` | INTEGER | — | S | 1 = troca de bateria de tração pela vida da bateria (`X75`) × vida do veículo (`X74`), como `J190` |  | 0, 1 |  |
| 13 | `SourceCells` | TEXT | — | N | Células da planilha |  |  |  |
| 14 | `NotesCR` | TEXT | — | N | Observações |  |  |  |

### P47_MarketSales

Licenciamentos por modelo e motorização (FENABRAVE) · desde 0.12 · chave primária: **IDMS**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDMS** | INTEGER | PK | S | Linha de licenciamento (modelo e motorização numa edição) |  |  |  |
| 2 | `IDMSE` (P48_MarketSalesEdition) | TEXT | FK | S | Edição de licenciamentos a que a linha pertence |  |  |  |
| 3 | `SalesClass` | TEXT | — | S | Classe no boletim: V (automóveis) ou CL (comerciais leves) |  | 'V', 'CL' |  |
| 4 | `Ranking` | INTEGER | — | N | Posição do modelo no boletim |  |  |  |
| 5 | `Brand` | TEXT | — | S | Marca |  |  |  |
| 6 | `Model` | TEXT | — | S | Modelo |  |  |  |
| 7 | `MatchKey` | TEXT | — | S | Chave padronizada de cruzamento: marca, espaço, modelo, em maiúsculas |  |  |  |
| 8 | `UnitsSource` | INTEGER | — | S | Unidades como estão no boletim |  | >= 0 |  |
| 9 | `UnitsAdopted` | INTEGER | — | S | Unidades usadas pelo modelo como ponderador |  | >= 0 |  |
| 10 | `IDMV` (P26_MarketVehicle) | INTEGER | FK | N | Veículo de mercado |  |  |  |
| 11 | `AdjustmentNote` | TEXT | — | N | Nota do ajuste feito pelo Master |  |  |  |
| 12 | `SheetRow` | INTEGER | — | N | Linha na planilha |  |  |  |
| 13 | `UnitsReported` | INTEGER | — | N | Unidades por motorização informadas pela fonte, quando houver |  |  |  |
| 14 | `UnitsPrevious` | INTEGER | — | N | Unidades por motorização da edição anterior |  |  |  |
| 15 | `UnitsPBEV` | INTEGER | — | N | Unidades repartidas pela presença no PBEV |  |  |  |
| 16 | `SplitMethod` | TEXT | — | N | Origem da divisão por motorização (Reported, Previous, PBEV, Master, Base) |  |  |  |
| 17 | `SplitBasis` | TEXT | — | N | Explicação da divisão (linha própria no boletim, total do modelo, digitado pelo Master) |  |  |  |

### P48_MarketSalesEdition

Edições (boletins) da FENABRAVE importadas · desde 0.12 · chave primária: **IDMSE**

Sua chave é usada em: P47_MarketSales.

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDMSE** | TEXT | PK | S | Edição de licenciamentos (por exemplo FEN2025) |  |  |  |
| 2 | `SourceName` | TEXT | — | S | Fonte dos dados |  | 'FENABRAVE' |  |
| 3 | `PeriodKind` | TEXT | — | S | Tipo de período: YTD (acumulado), Month ou Range |  | 'YTD', 'Month', 'Range' |  |
| 4 | `PeriodStart` | TEXT | — | N | Início do período |  |  |  |
| 5 | `PeriodEnd` | TEXT | — | S | Fim do período |  |  |  |
| 6 | `EditionRef` | TEXT | — | N | Referência do boletim (número da edição) |  |  |  |
| 7 | `SourceMSE` | TEXT | — | S | Fonte citada |  |  |  |
| 8 | `PublishedAt` | DATE | — | N | Data de publicação |  |  |  |
| 9 | `ImportedAt` | TEXT | — | N | Data e hora da importação |  |  |  |
| 10 | `RecordCount` | INTEGER | — | N | Registros da edição |  |  |  |
| 11 | `IsAdopted` | INTEGER | — | S | 1 = registro adotado pelo modelo; 0 = guardado só como histórico |  | 0, 1 |  |
| 12 | `NotesMSE` | TEXT | — | N | Observações (por exemplo, dados parciais do ano corrente) |  |  |  |
| 13 | `BulletinUnitsV` | INTEGER | — | N | Semitotal de automóveis lido no boletim |  |  |  |
| 14 | `BulletinUnitsCL` | INTEGER | — | N | Semitotal de comerciais leves lido no boletim |  |  |  |

### P49_DefaultRuleVersion

Versões das regras de valor padrão · desde 0.10 · chave primária: **IDDRV**

Sua chave é usada em: P35_VehicleParamDefaultRule.

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDDRV** | TEXT | PK | S | Versão: `TAB` (regra como tabulada em M257:AW299) ou `FML` (regra como as fórmulas da planilha a aplicam) |  |  |  |
| 2 | `DsDRV` | TEXT | — | S | Descrição |  |  |  |
| 3 | `IsDefault` | INTEGER | — | S | 1 para a versão que o aplicativo usa |  | 0, 1 |  |
| 4 | `NotesDRV` | TEXT | — | N | Observações |  |  |  |

### P50_MarketVehiclePBEV

Vínculo veículo de mercado × registro do PBEV, por edição · desde 0.10 · chave primária: **IDMV + IDPBR**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDMV** (P26_MarketVehicle) | INTEGER | PK · FK | S | Veículo |  |  |  |
| 2 | **IDPBR** (P28_PBEVRecord) | INTEGER | PK · FK | S | Registro |  |  |  |
| 3 | `IDPBE` (P36_PBEVEdition) | TEXT | FK | S | Edição do registro |  |  |  |
| 4 | `IsFirstMatch` | INTEGER | — | S | 1 para o registro que a busca da planilha devolve (a primeira versão) |  | 0, 1 |  |

### P51_OutputIndicator

Indicadores da tabela de saídas do Control Panel · desde 0.10 · chave primária: **IDInd**

Sua chave é usada em: P52_ExcelReferenceValue, R45_PowertrainSummary.

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDInd** | TEXT | PK | S | Indicador: `O` mais a linha no Control Panel, como `O20` |  |  |  |
| 2 | `DsInd` | TEXT | — | S | Nome |  |  |  |
| 3 | `utInd` | TEXT | — | N | Unidade |  |  |  |
| 4 | `SourceModule` | TEXT | — | N | Módulo de origem na planilha |  |  |  |
| 5 | `PanelRow` | INTEGER | — | N | Linha no Control Panel |  |  |  |
| 6 | `IsHeader` | INTEGER | — | S | 1 para título de bloco |  | 0, 1 |  |
| 7 | `ValueKind` | TEXT | — | S | `Num` ou `Text` |  | 'Num', 'Text' |  |
| 8 | `FuelScenario` | TEXT | — | N | Combustível a que a linha se refere, quando é específica de um |  |  |  |
| 9 | `CalcStatus` | TEXT | — | S | `Calculated` quando o núcleo já calcula o indicador; `ExcelReference` enquanto o valor só existe na planilha |  | 'Calculated', 'ExcelReference' |  |

### P52_ExcelReferenceValue

Valores gravados na planilha, com a célula de origem · desde 0.10 · chave primária: **IDXR**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDXR** | INTEGER | PK | S | Valor de referência |  |  |  |
| 2 | `RefSet` (P75_FuelFactorReference) | TEXT | ref | S | Conjunto: `CP_OUT_EC` (saídas da rodada equalizada gravada), `CP_OUT_FC` (saídas da livre escolha), `MV_AUX` (bloco auxiliar da Market Vehicles, B164:DC204) ou `M2_IN` (entradas que o M2, colunas ET:EY, usa nas seis configurações da rodada gravada) |  | 'CP_OUT_EC', 'CP_OUT_FC', 'MV_AUX', 'M2_IN' |  |
| 3 | `CaseKey` | TEXT | — | S | Caso, como `A01` ou `SV3` |  |  |  |
| 4 | `IDInd` (P51_OutputIndicator) | TEXT | FK | N | Indicador, nos conjuntos `CP_OUT_*` |  |  |  |
| 5 | `IDMP` (P54_MarketParam) | INTEGER | FK | N | Parâmetro, nos conjuntos `MV_AUX` e `M2_IN` |  |  |  |
| 6 | `Value` | REAL | — | N | Valor numérico |  |  |  |
| 7 | `ValueText` | TEXT | — | N | Valor textual |  |  |  |
| 8 | `Workbook` | TEXT | — | S | Arquivo, como `LCA_LV_i3ET_20261101.xlsx` |  |  |  |
| 9 | `Sheet` | TEXT | — | S | Guia |  |  |  |
| 10 | `Cell` | TEXT | — | S | Célula |  |  |  |

### P53_CombinedPowerRule

Fatores de uso combinado padrão por motorização · desde 0.10 · chave primária: **IDVPT**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDVPT** (P12_Powertrain) | TEXT | PK · FK | S | Motorização |  |  |  |
| 2 | `FactorICE` | REAL | — | S | Fator de uso combinado do motor a combustão, de 0 a 1 |  | 0 a 1 |  |
| 3 | `FactorEE` | REAL | — | S | Fator de uso combinado do motor elétrico, de 0 a 1 |  | 0 a 1 |  |
| 4 | `IsProvisional` | INTEGER | — | S | 1 enquanto o valor for arbitrado até o fim da validação contra o Excel |  | 0, 1 |  |
| 5 | `NotesCPR` | TEXT | — | N | Observação |  |  |  |

### P54_MarketParam

Catálogo dos 58 parâmetros da guia Market Vehicles · desde 0.10 · chave primária: **IDMP**

Sua chave é usada em: P02_VehicleSubgroup, P27_MarketVehicleParam, P35_VehicleParamDefaultRule, P52_ExcelReferenceValue.

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDMP** | INTEGER | PK | S | Número do parâmetro na linha 4 da planilha, de 1 a 58 |  | 1 a 99 |  |
| 2 | `DsMP` | TEXT | — | S | Nome, da linha 5 |  |  |  |
| 3 | `utMP` | TEXT | — | N | Unidade, da linha 6 |  |  |  |
| 4 | `SheetColumn` | TEXT | — | S | Coluna na planilha (`N` a `BS`) |  |  |  |
| 5 | `IDVP` (P07_VehicleParam) | INTEGER | FK | N | Parâmetro correspondente do núcleo, quando existe |  |  |  |
| 6 | `ValueKind` | TEXT | — | S | `Num` ou `Text` |  | 'Num', 'Text' |  |

### P55_PBEVRecordValue

Campos de cada registro do PBEV (formato longo) · desde 0.10 · chave primária: **IDPBR + FieldName**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDPBR** (P28_PBEVRecord) | INTEGER | PK · FK | S | Registro |  |  |  |
| 2 | **FieldName** | TEXT | PK | S | Nome do campo, como no cabeçalho da edição |  |  |  |
| 3 | `Value` | REAL | — | N | Valor numérico |  |  |  |
| 4 | `ValueText` | TEXT | — | N | Valor textual, incluindo `ND` e `N.A.` |  |  |  |

### P56_CombinedPowerFit

Fatores de uso combinado arbitrados para igualar a planilha · desde 0.10 · chave primária: **CaseKey**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **CaseKey** | TEXT | PK | S | Configuração: `A01`…`A56` ou `SV1`…`SV4` |  |  |  |
| 2 | `IDVPT` (P12_Powertrain) | TEXT | FK | S | Motorização |  |  |  |
| 3 | `RefSet` (P75_FuelFactorReference) | TEXT | ref | S | Conjunto de `P52` de onde vieram as potências (`CP_OUT_*` quando a configuração está na rodada gravada; senão `MV_AUX`) |  |  |  |
| 4 | `PowerICE` | REAL | — | S | Potência do motor a combustão gravada, kW |  |  |  |
| 5 | `PowerEE` | REAL | — | S | Potência do motor elétrico gravada, kW |  |  |  |
| 6 | `PowerCombined` | REAL | — | S | Potência combinada gravada, kW |  |  |  |
| 7 | `FactorICE` | REAL | — | S | Fator arbitrado, de 0 a 1 |  | 0 a 1 |  |
| 8 | `FactorEE` | REAL | — | S | Fator arbitrado, de 0 a 1 |  | 0 a 1 |  |
| 9 | `FitKind` | TEXT | — | S | `Fixed` (ICEV, BEV, SHEV, SPHEV), `Sum` (1; 1), `ICE` (1; 0), `EE` (0; 1), `Tie` (motores iguais e combinada igual a eles: (1; 0), ambíguo) ou `NoFit` |  | 'Fixed', 'Sum', 'ICE', 'EE', 'Tie', 'NoFit' |  |
| 10 | `IsProvisional` | INTEGER | — | S | 0 para `Fixed`; 1 para os demais |  | 0, 1 |  |
| 11 | `NotesCPF` | TEXT | — | N | Observação, como a diferença entre `CP_OUT_*` e `MV_AUX` |  |  |  |

### P57_MaterialEquivalence

Equivalência de materiais entre versões do GREET (alumínio) · desde 0.10 · chave primária: **IDMParent + IDMChild**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDMParent** (P09_Material) | TEXT | PK · FK | S | Material que as versões antigas tratam como um só (alumínio forjado, IDM 4) |  |  |  |
| 2 | **IDMChild** (P09_Material) | TEXT | PK · FK | S | Material em que as versões novas o dividem (4a chapa, 4b extrudado) |  |  |  |
| 3 | `Weight` | REAL | — | S | Peso do filho na média ponderada, maior que 0 e até 1. Os pesos de um pai somam 1 |  |  |  |
| 4 | `WeightSource` | TEXT | — | S | De onde veio o peso |  |  |  |
| 5 | `NotesME` | TEXT | — | N | Observação |  |  |  |

### P58_GenericBatteryModel

Modelos genéricos de bateria de tração · desde 0.10 · chave primária: **IDBMd**

Sua chave é usada em: C06_BatteryMassByMaterial, C07_BatteryGHGByMaterial.

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDBMd** | TEXT | PK | S | Identificador do modelo no i3ET (`PB-HEV-indefinido`, `PB-PHEV-indefinido`, `PB-BEV-indefinido`) |  |  |  |
| 2 | `IDVPT` (P12_Powertrain) | TEXT | FK | S | Motorização do modelo |  |  |  |
| 3 | `SizingBasis` | TEXT | — | S | `Power` (massa por kW da potência elétrica) ou `Energy` (massa por kWh da energia da bateria) |  | 'Power', 'Energy' |  |
| 4 | `IDCPMass` (P30_ControlParam) | TEXT | FK | S | Parâmetro de controle com a massa por unidade (X72, X70, X67) |  |  |  |
| 5 | `IDCPCarbon` (P30_ControlParam) | TEXT | FK | S | Parâmetro de controle com a intensidade de carbono em kg CO2e/kg (X88, X86, X83) |  |  |  |
| 6 | `SourceGBM` | TEXT | — | S | Origem na planilha |  |  |  |
| 7 | `NotesGBM` | TEXT | — | N | Observação |  |  |  |

### P59_EquationConstant

Constantes de equação tratadas como parâmetros · desde 0.10 · chave primária: **IDEC**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDEC** | TEXT | PK | S | Nome da constante (`STARTER_PER_KW`, `HP_PER_KW`) |  |  |  |
| 2 | `ValueEC` | REAL | — | S | Valor |  |  |  |
| 3 | `UnitEC` | TEXT | — | N | Unidade |  |  |  |
| 4 | `SourceEC` | TEXT | — | S | Origem na planilha |  |  |  |
| 5 | `NotesEC` | TEXT | — | N | Observação |  |  |  |
| 6 | `IsProvisional` | INTEGER | — | S | 1 se o valor ainda depende de validação |  | 0, 1 |  |

### P60_FleetLicensingTotal

Totais de licenciamento por ano (ANFAVEA) · desde 0.12 · chave primária: **IDFL**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDFL** | INTEGER | PK | S | Registro de licenciamento total |  |  |  |
| 2 | `SourceName` | TEXT | — | S | Fonte dos dados |  | 'ANFAVEA', 'FENABRAVE' |  |
| 3 | `SourceEdition` | TEXT | — | S | Edição do documento de origem |  |  |  |
| 4 | `RefYear` | INTEGER | — | S | Ano de referência |  |  |  |
| 5 | `VehicleClass` | TEXT | — | S | Classe de veículo |  | 'LightVehicles', 'Automobiles', 'LightCommercials', 'Trucks', 'Buses', 'Total' |  |
| 6 | `Units` | INTEGER | — | S | Unidades (veículos) |  | >= 0 |  |
| 7 | `IsAdopted` | INTEGER | — | S | 1 = registro adotado pelo modelo; 0 = guardado só como histórico |  | 0, 1 |  |
| 8 | `SourceFL` | TEXT | — | S | Fonte citada (tabela do Anuário ou boletim) |  |  |  |
| 9 | `NotesFL` | TEXT | — | N | Observações |  |  |  |

### P61_BRRouteFactor

Fatores de emissão por rota da lista BR23 · desde 0.11 · chave primária: **IDM + Route**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDM** (P09_Material) | TEXT | PK · FK | S | Material (1, 3, 4a, 4b) |  |  |  |
| 2 | **Route** | TEXT | PK | S | `RECYCLED` (M), `VIRGIN_MAIN` (N), `VIRGIN_ALT` (O), `GREEN` (P) |  | 'RECYCLED', 'VIRGIN_MAIN', 'VIRGIN_ALT', 'GREEN' |  |
| 3 | `EFRoute` | REAL | — | N | kg CO₂e/kg da rota (blocos `AS:BD`) |  |  |  |
| 4 | `EFGlobal` | REAL | — | N | FE 100% global (coluna L); repetido nas quatro rotas |  |  |  |
| 5 | `LossGlobalAdjusted` | REAL | — | N | Perdas ajustadas no FE global (G) |  |  |  |
| 6 | `LossGlobalAdopted` | REAL | — | N | Perdas adotadas no FE global (H) |  |  |  |
| 7 | `LossNationalAdjusted` | REAL | — | N | Perdas ajustadas no FE nacional (I), quando constante |  |  |  |
| 8 | `LossNationalAdjIDCP` (P30_ControlParam) | TEXT | FK | N | Parâmetro do painel que dá `I` (aço `X91`; alumínio `X97`) |  |  |  |
| 9 | `LossNationalAdopted` | REAL | — | N | Perdas adotadas no FE nacional (J) |  |  |  |
| 10 | `Origin` | TEXT | — | S | `Typed` (decisão 3) |  |  |  |
| 11 | `SourceRF` | TEXT | — | N | Célula/guia de origem |  |  |  |

### P62_BRRouteShare

Participações das rotas e da fração importada (BR23) · desde 0.11 · chave primária: **IDM + Route**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDM** (P09_Material) | TEXT | PK · FK | S | Material |  |  |  |
| 2 | **Route** | TEXT | PK | S | Rota ou fração importada |  | 'RECYCLED', 'VIRGIN_MAIN', 'VIRGIN_ALT', 'GREEN', 'IMP_ICEV', 'IMP_ICEV_SUV', 'IMP_HEV', 'IMP_PHEV', 'IMP_BEV' |  |
| 3 | `ShareRule` | TEXT | — | S | `CONSTANT`, `PARAM` ou `FORMULA` |  | 'CONSTANT', 'PARAM', 'FORMULA' |  |
| 4 | `IDCP` (P30_ControlParam) | TEXT | FK | N | Parâmetro `X91`…`X101`, quando `PARAM` |  |  |  |
| 5 | `ShareValue` | REAL | — | N | Valor, quando `CONSTANT` |  |  |  |
| 6 | `RuleExpr` | TEXT | — | N | Quando `FORMULA`: aritmética com números, `X92`…`X101` e `[IDM:ROTA]` (ex.: `(X92-0.1)/0.9`) |  |  |  |
| 7 | `SourceRS` | TEXT | — | N | Células de origem |  |  |  |

### P63_RecipeBodyChassisMass

Massas de referência de carroceria e chassi por receita · desde 0.11 · chave primária: **IDVMR**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDVMR** (P15_VehicleMaterialRecipe) | TEXT | PK · FK | S | PK, FK→P15 |  |  |  |
| 2 | `ColumnM2` | TEXT | — | S | Coluna da guia M2 de onde vêm as massas |  |  |  |
| 3 | `BodyMassRefKg` | REAL | — | S | linha 54 |  | > 0 |  |
| 4 | `ChassisMassRefKg` | REAL | — | S | linha 55 |  | > 0 |  |
| 5 | `ChassisBodyRatio` | REAL | — | S | `k`, linha 627 "Parameter Chassi/Body weight", ID 620; = B/A |  | > 0 |  |
| 6 | `BodyShareOfMassAdj` | REAL | — | S | Parcela da carroceria no ajuste de massa (0 a 1) |  | 0 a 1 |  |
| 7 | `SourceNote` | TEXT | — | N | Origem dos valores |  |  |  |

### P64_ParamRevision

Revisões periódicas dos parâmetros (Painel de parâmetros) · desde 0.11 · chave primária: **IDRV**

Sua chave é usada em: P65_ParamRevisionSource, P69_ParamRangeAccept.

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDRV** | INTEGER | PK | S | PK, FK→P64 |  |  |  |
| 2 | `IDCP` (P30_ControlParam) | TEXT | FK | S | FK→P30 |  |  |  |
| 3 | `ReviewDate` | TEXT | — | S | AAAA-MM-DD; primeira segunda-feira do mês |  |  |  |
| 4 | `PanelNo` | INTEGER | — | S | nº do parâmetro no painel, a coluna # |  |  |  |
| 5 | `Action` | TEXT | — | S | `keep`, `adjust` ou `verify` |  | 'keep', 'adjust', 'verify' |  |
| 6 | `Field` | TEXT | — | N | `min`, `mf` ou `max`, nulo quando não há sugestão |  |  |  |
| 7 | `SuggestedValue` | REAL | — | N | valor sugerido; sem efeito no cálculo |  |  |  |
| 8 | `FromValue` | REAL | — | N | valor da planilha na data da revisão |  |  |  |
| 9 | `LinkedAlerts` | INTEGER | — | N | nº de alertas de novos desenvolvimentos ligados |  |  |  |
| 10 | `Rationale` | TEXT | — | S | Justificativa da recomendação |  |  |  |
| 11 | `Caveat` | TEXT | — | N | Ressalva |  |  |  |
| 12 | `Alert` | TEXT | — | N | alerta de consistência da fonte; o painel o recalcula do `P30` |  |  |  |
| 13 | `Tag` | TEXT | — | N | `bat` bateria, `ice` motor a combustão |  |  |  |
| 14 | `Spotlight` | INTEGER | — | S | 0/1 |  | 0, 1 |  |
| 15 | `Accepted` | INTEGER | — | S | 0/1: sugestão já incorporada à planilha |  | 0, 1 |  |
| 16 | `AcceptedDate` | TEXT | — | N | Data em que a régua sugerida foi aceita |  |  |  |
| 17 | `BaselineDate` | TEXT | — | N | data-base dos valores abaixo |  |  |  |
| 18 | `BaselineMin` | REAL | — | N | Mínimo da régua antes da revisão |  |  |  |
| 19 | `BaselineMf` | REAL | — | N | Mais frequente antes da revisão |  |  |  |
| 20 | `BaselineMax` | REAL | — | N | Máximo antes da revisão |  |  |  |
| 21 | `BaselineValue` | REAL | — | N | Valor adotado antes da revisão |  |  |  |
| 22 | `BaselineText` | TEXT | — | N | valores da planilha na data-base; o painel os mostra riscados quando o atual é diferente |  |  |  |

### P65_ParamRevisionSource

Fontes citadas em cada revisão · desde 0.11 · chave primária: **IDRV + Seq**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDRV** (P64_ParamRevision) | INTEGER | PK · FK | S | PK, FK→P64 |  |  |  |
| 2 | **Seq** | INTEGER | PK | S | Ordem da fonte na revisão |  |  |  |
| 3 | `Reference` | TEXT | — | S | Fonte do parâmetro |  |  |  |
| 4 | `Year` | TEXT | — | N | Ano da fonte |  |  |  |

### P66_ParamAlert

Alertas da revisão de parâmetros · desde 0.11 · chave primária: **IDAL**

Sua chave é usada em: P67_ParamAlertParam.

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDAL** | INTEGER | PK | S | Alerta da revisão periódica |  |  |  |
| 2 | `ReviewDate` | TEXT | — | S | AAAA-MM-DD; primeira segunda-feira do mês |  |  |  |
| 3 | `Severity` | TEXT | — | S | Gravidade: high, medium ou low |  | 'high', 'medium', 'low' |  |
| 4 | `Title` | TEXT | — | S | Título do alerta |  |  |  |
| 5 | `Context` | TEXT | — | N | Contexto |  |  |  |
| 6 | `Reported` | TEXT | — | N | Valor relatado pela fonte |  |  |  |
| 7 | `Adopted` | TEXT | — | N | Valor adotado no modelo |  |  |  |
| 8 | `Body` | TEXT | — | N | Texto do alerta |  |  |  |
| 9 | `Url` | TEXT | — | N | Endereço da fonte |  |  |  |

### P67_ParamAlertParam

Parâmetros ligados a cada alerta · desde 0.11 · chave primária: **IDAL + IDCP**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDAL** (P66_ParamAlert) | INTEGER | PK · FK | S | Alerta |  |  |  |
| 2 | **IDCP** (P30_ControlParam) | TEXT | PK · FK | S | Código do parâmetro, como `X23` |  |  |  |

### P68_ParamReviewNote

Notas da revisão por parâmetro · desde 0.11 · chave primária: **ReviewDate + Kind + Seq**

Sua chave é usada em: P37_TestCycle, P41_VehicleFuel.

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **ReviewDate** | TEXT | PK | S | AAAA-MM-DD; primeira segunda-feira do mês |  |  |  |
| 2 | **Kind** | TEXT | PK | S | note (nota de leitura) ou history (histórico) |  | 'note', 'history' |  |
| 3 | **Seq** | INTEGER | PK | S | Ordem da nota |  |  |  |
| 4 | `Body` | TEXT | — | S | Texto da nota |  |  |  |

### P69_ParamRangeAccept

Ajustes de faixa aceitos pelo Master · desde 0.11 · chave primária: **IDRV**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDRV** (P64_ParamRevision) | INTEGER | PK · FK | S | PK, FK→P64 |  |  |  |
| 2 | `IDCP` (P30_ControlParam) | TEXT | FK | S | Código do parâmetro, como `X23` |  |  |  |
| 3 | `Field` | TEXT | — | S | `min`, `mf` ou `max`, nulo quando não há sugestão |  | 'min', 'mf', 'max' |  |
| 4 | `Value` | REAL | — | S | Valor numérico |  |  |  |
| 5 | `AcceptedAt` | TEXT | — | S | Data e hora do aceite (ISO 8601) |  |  |  |
| 6 | `AcceptedBy` | TEXT | — | S | Quem aceitou (conta Master) |  |  |  |

### P70_ReferenceSegment

Segmentos que compõem cada veículo de referência · desde 0.12 · chave primária: **IDRS**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDRS** | INTEGER | PK | S | Segmento de referência |  |  |  |
| 2 | `IDVC` (P29_VehicleCategory) | TEXT | FK | N | Categoria, de `A0` a `A5` |  |  |  |
| 3 | `IDVDT` (P13_DesignType) | TEXT | ref | S | Carroceria típica |  |  |  |
| 4 | `IDVS` (P14_VehicleSize) | TEXT | ref | S | Porte típico |  |  |  |
| 5 | `FuelGroup` | TEXT | — | S | Grupo de combustível: EG (etanol/gasolina), D (diesel) ou X (todos) |  | 'EG', 'D', 'X' |  |
| 6 | `IDVPT` (P12_Powertrain) | TEXT | ref | S | Trem de força típico da receita |  |  |  |
| 7 | `SheetRow` | INTEGER | — | N | Linha na planilha |  |  |  |
| 8 | `NotesRS` | TEXT | — | N | Observações |  |  |  |
| 9 | `Origin` | TEXT | — | S | `Typed` (decisão 3) |  | 'Workbook', 'Master' |  |

### P71_FleetEstimate

Frota estimada (ANFAVEA) · desde 0.12 · chave primária: **IDFE**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDFE** | INTEGER | PK | S | Registro de frota estimada |  |  |  |
| 2 | `SourceName` | TEXT | — | S | Fonte dos dados |  | 'ANFAVEA' |  |
| 3 | `SourceEdition` | TEXT | — | S | Edição do documento de origem |  |  |  |
| 4 | `RefYear` | INTEGER | — | S | Ano de referência |  |  |  |
| 5 | `VehicleClass` | TEXT | — | S | Classe de veículo |  | 'Automobiles', 'LightCommercials', 'Trucks', 'Buses', 'Total' |  |
| 6 | `Units` | INTEGER | — | S | Unidades (veículos) |  | >= 0 |  |
| 7 | `IsAdopted` | INTEGER | — | S | 1 = registro adotado pelo modelo; 0 = guardado só como histórico |  | 0, 1 |  |
| 8 | `SourceFE` | TEXT | — | S | Fonte citada (tabela do Anuário) |  |  |  |
| 9 | `NotesFE` | TEXT | — | N | Observações |  |  |  |

### P72_FleetLicensingByPowertrain

Emplacamento por combustível, tecnologia e cilindrada (ANFAVEA e i3EF) · desde 0.12 · chave primária: **IDFP**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDFP** | INTEGER | PK | S | Registro de emplacamento por dimensão |  |  |  |
| 2 | `SourceName` | TEXT | — | S | Fonte dos dados |  | 'ANFAVEA', 'i3EF' |  |
| 3 | `SourceEdition` | TEXT | — | S | Edição do documento de origem |  |  |  |
| 4 | `SourceTable` | TEXT | — | S | Tabela de origem (por exemplo 2.2.8 do Anuário 2026) |  |  |  |
| 5 | `RefYear` | INTEGER | — | S | Ano de referência |  |  |  |
| 6 | `VehicleClass` | TEXT | — | S | Classe de veículo |  | 'Automobiles', 'LightCommercials', 'Trucks', 'Buses' |  |
| 7 | `Dimension` | TEXT | — | S | Fuel (combustível), Electrified (tecnologia) ou Displacement (cilindrada) |  | 'Fuel', 'Electrified', 'Displacement' |  |
| 8 | `Category` | TEXT | — | S | Categoria dentro da dimensão |  |  |  |
| 9 | `Units` | INTEGER | — | S | Unidades (veículos) |  | >= 0 |  |
| 10 | `IsAdopted` | INTEGER | — | S | 1 = registro adotado pelo modelo; 0 = guardado só como histórico |  | 0, 1 |  |
| 11 | `NotesFP` | TEXT | — | N | Observações |  |  |  |

### P73_PBEVAssociation

Associação de cada veículo de mercado a um registro de cada edição do PBEV: sugerida pela importação, ajustada pelo master na T39 · desde 0.12 · chave primária: **IDMV + IDPBE**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDMV** (P26_MarketVehicle) | INTEGER | PK · FK | S | Veículo de mercado |  |  |  |
| 2 | **IDPBE** (P36_PBEVEdition) | TEXT | PK · FK | S | Edição, como `PBEV2026` |  |  |  |
| 3 | `IDPBR` (P28_PBEVRecord) | INTEGER | FK | N | Registro |  |  |  |
| 4 | `LinkOrigin` | TEXT | — | S | Origem da associação: Workbook (a da planilha), Suggested (sugerida pela importação) ou Master (escolhida pelo master) |  | 'Workbook', 'Previous', 'Suggested', 'Master' |  |
| 5 | `Similarity` | REAL | — | N | Semelhança de marca e modelo (0 a 1) usada na sugestão; vazio nas associações da planilha e nas do master sem sugestão |  |  |  |
| 6 | `LinkedAt` | TEXT | — | N | Data e hora em que a associação foi gravada |  |  |  |
| 7 | `NotesLink` | TEXT | — | N | Observação do master sobre a associação |  |  |  |
| 8 | `AlertLink` | TEXT | — | N | Alerta da recomendação vinda da edição anterior: versão ou modelo que não está na edição nova, propulsão que não serve à motorização |  |  |  |

### P74_AdoptedEdition

Tabela adotada no aplicativo de cada biblioteca (FENABRAVE e PBEV INMETRO), escolhida pelo master na T40 e na T39 (decisão de 06/12/2026) · desde 0.12 · chave primária: **Source**

Sua chave é usada em: P44_LightweightMaterial.

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **Source** | TEXT | PK | S | Biblioteca: FENABRAVE ou PBEV (PBEV INMETRO) |  | 'FENABRAVE', 'PBEV' |  |
| 2 | `IDEdition` | TEXT | — | S | Tabela adotada no aplicativo: IDMSE (P48) na FENABRAVE, IDPBE (P36) no PBEV INMETRO |  |  |  |
| 3 | `AdoptedAt` | TEXT | — | N | Data e hora em que o master adotou a tabela |  |  |  |
| 4 | `NotesAdopted` | TEXT | — | N | Observação sobre a adoção (a da planilha: "tabela do modelo i3ET em Excel") |  |  |  |

### P75_FuelFactorReference

 · desde 0.14 · chave primária: **IDVF + RefSet**

Sua chave é usada em: P52_ExcelReferenceValue, P56_CombinedPowerFit.

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDVF** (P41_VehicleFuel) | TEXT | PK · FK | S | Energético |  |  |  |
| 2 | **RefSet** | TEXT | PK | S | Série (FE_FUELS = guia 'FE Fuels' da planilha) |  |  |  |
| 3 | `MJPerUnit` | REAL | — | N | Conteúdo energético da série | MJ/u |  |  |
| 4 | `GHGPerMJ` | REAL | — | N | Fator do poço à roda da série | g CO₂e/MJ |  |  |
| 5 | `SourceRef` | TEXT | — | N | Células de origem |  |  |  |

### P76_LightweightMaterialMap

 · desde 0.15 · chave primária: **IDM**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDM** (P09_Material) | TEXT | PK · ref | S | Material da lista de fatores (P09); `HSLA` não está na lista |  |  |  |
| 2 | `SeqLMM` | INTEGER | — | S | Ordem (a da aba M5) |  |  |  |
| 3 | `IDLM` (P44_LightweightMaterial) | TEXT | FK | S | Material da biblioteca associado |  |  |  |
| 4 | `Role` | TEXT | — | S | Replaced (o aço comum), Substitute (um dos seis) ou Unchanged |  | 'Replaced', 'Substitute', 'Unchanged' |  |
| 5 | `ShareIDCP` (P30_ControlParam) | TEXT | FK | N | Parâmetro do teor de aço substituído (só Substitute) |  |  |  |
| 6 | `MSRIDCP` (P30_ControlParam) | TEXT | FK | N | Parâmetro da razão de substituição (só Substitute) |  |  |  |
| 7 | `CostIDCP` (P30_ControlParam) | TEXT | FK | N | Parâmetro do custo; vazio = custo da biblioteca (`P44.CostUSDkg`) |  |  |  |
| 8 | `EFBaseIDM` | TEXT | — | N | Material cujo fator é a base (1 no HSLA) |  |  |  |
| 9 | `EFRatioIDCP` (P30_ControlParam) | TEXT | FK | N | Parâmetro da razão sobre o fator da base (`LW_HSLA_EFR`) |  |  |  |
| 10 | `SourceCells` | TEXT | — | N | Células da planilha |  |  |  |
| 11 | `NotesLMM` | TEXT | — | N | Observações |  |  |  |

### P77_SensitivityScenario

 · desde 0.17 · chave primária: **IDSS**

Sua chave é usada em: P78_SensitivityScenarioValue.

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDSS** | TEXT | PK | S | Código do cenário (NL, FCUE, FCNE, NCUE, UCFE, NCFE, UCNE, NL_UF75, NL_UF50, NL_UF25) |  |  |  |
| 2 | `SeqSS` | INTEGER | — | S | Ordem de exibição |  |  |  |
| 3 | `DsSS` | TEXT | — | S | Nome do cenário (F favorável, N nominal, U desfavorável; C combustão, E elétrico) |  |  |  |
| 4 | `SourceCells` | TEXT | — | N | Células da planilha (Monte Carlo Model e R12) |  |  |  |
| 5 | `NotesSS` | TEXT | — | N | Observações |  |  |  |

### P78_SensitivityScenarioValue

 · desde 0.17 · chave primária: **IDSS + IDCP**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDSS** (P77_SensitivityScenario) | TEXT | PK · FK | S | Cenário |  |  |  |
| 2 | **IDCP** (P30_ControlParam) | TEXT | PK · FK | S | Parâmetro variado |  |  |  |
| 3 | `Value` | REAL | — | S | Valor: razão ao nominal da planilha (Mode = Ratio) ou valor absoluto (Mode = Absolute) |  |  |  |
| 4 | `Mode` | TEXT | — | S | `Ratio` = multiplica o valor da rodada base; `Absolute` = substitui (só o fator de utilização) |  | 'Ratio', 'Absolute' |  |
| 5 | `SourceCells` | TEXT | — | N | Células do Monte Carlo Model de onde vem o valor |  |  |  |

### P79_SensitivityDefault

 · desde 0.17 · chave primária: **IDCP**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDCP** (P30_ControlParam) | TEXT | PK · ref | S | Parâmetro da P30, ou `VEHICLE_MASS` (massa de todos os casos) |  |  |  |
| 2 | `SeqSD` | INTEGER | — | S | Ordem na tela |  |  |  |
| 3 | `Topic` | TEXT | — | S | `GHG` (muda o GEE) ou `Cost` (muda só o custo) |  | 'GHG', 'Cost' |  |
| 4 | `Handling` | TEXT | — | S | `Value` = valor no instantâneo; `UF` = fator de utilização pelo valor informado; `Mass` = ajuste manual de massa |  | 'Value', 'UF', 'Mass' |  |
| 5 | `NotesSD` | TEXT | — | N | Origem na R10 e observações |  |  |  |

## Tabelas do usuário (D) — arquivo de projeto

### D01_Vehicle

Veículos do projeto · desde 0.9 · chave primária: **IDV**

Sua chave é usada em: C01_MassBySubgroup, C02_MassByGroup, C03_MassByMaterialGroup, C04_GHGByMaterialGroup, C05_GHGByGroup, C06_BatteryMassByMaterial, C07_BatteryGHGByMaterial, C10_MassGHGByGroup, C11_MassGHGByMaterial, C12_MassGHGByVehicle, C13_AssemblyGHG, C14_CradleToGate, C34_MassValidation, C35_VehicleLifeStage, D02_EvaluationAlternative, D03_VehicleParamValue.

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDV** | INTEGER | PK | S | Veículo |  |  |  |
| 2 | `DsV` | TEXT | — | S | Nome (`BP01`…`BP12` na base de referência) |  |  |  |
| 3 | `IDVPT` (P12_Powertrain) | TEXT | FK | S | Trem de força |  |  |  |
| 4 | `IDVDT` (P13_DesignType) | TEXT | FK | S | Carroceria |  |  |  |
| 5 | `IDVS` (P14_VehicleSize) | TEXT | FK | S | Porte |  |  |  |
| 6 | `IDLR` | TEXT | — | S | `Regular` ou `Luxury` |  | 'Regular', 'Luxury' |  |
| 7 | `IsUserDefined` | INTEGER | — | S | 1 quando criado pelo usuário |  | 0, 1 |  |
| 8 | `NotesIDV` | TEXT | — | N | Observações |  |  |  |

### D02_EvaluationAlternative

Alternativas de avaliação do veículo (versões de massa, receita, fatores, montagem) · desde 0.9 · chave primária: **IDV + IDEA**

Sua chave é usada em: C01_MassBySubgroup, C02_MassByGroup, C03_MassByMaterialGroup, C04_GHGByMaterialGroup, C05_GHGByGroup, C06_BatteryMassByMaterial, C07_BatteryGHGByMaterial, C10_MassGHGByGroup, C11_MassGHGByMaterial, C12_MassGHGByVehicle, C13_AssemblyGHG, C14_CradleToGate, C34_MassValidation, D07_AnalysisVehicle.

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDV** (D01_Vehicle) | INTEGER | PK · FK | S | Veículo |  |  |  |
| 2 | **IDEA** | INTEGER | PK | S | Alternativa de avaliação |  |  |  |
| 3 | `IDMPV` (P05_MassParamVersion) | INTEGER | ref | S | Versão dos parâmetros de massa |  |  |  |
| 4 | `IDVMR` (P15_VehicleMaterialRecipe) | TEXT | FK | S | Receita de materiais **(prevalece sobre `P15`)** |  |  |  |
| 5 | `IDEFV` (P10_EFVersion ou D04_UserEFVersion) | TEXT | ref | S | Versão dos fatores de emissão |  |  |  |
| 6 | `IDAPV` (P23_AssemblyParamVersion) | TEXT | ref | S | Versão dos parâmetros de montagem |  |  |  |
| 7 | `Boundary` | TEXT | — | S | Fronteira: `MAT` (só materiais) ou `MAT_ASM` (materiais + montagem, padrão) |  | 'MAT', 'MAT_ASM' |  |
| 8 | `NotesIDEA` | TEXT | — | N | Observações |  |  |  |

### D03_VehicleParamValue

Valores dos parâmetros de cada veículo do projeto · desde 0.9 · chave primária: **IDV + IDVP**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDV** (D01_Vehicle) | INTEGER | PK · FK | S | Veículo |  |  |  |
| 2 | **IDVP** (P07_VehicleParam) | INTEGER | PK · FK | S | Parâmetro |  |  |  |
| 3 | `GC` | REAL | — | S | Valor do parâmetro | conf. `P07.utVP` |  |  |
| 4 | `GCText` | TEXT | — | N | Valor textual, usado apenas por `IDVP 32` (`IDBMd`) |  |  |  |
| 5 | `IsCalculated` | INTEGER | — | S | 1 quando `P07.ParamClass ≠ Exo`; o valor é recalculado a cada execução |  | 0, 1 |  |

### D04_UserEFVersion

Versões de fatores de emissão criadas pelo usuário · desde 0.9 · chave primária: **IDEFV**

Sua chave é usada em: D02_EvaluationAlternative, D05_UserEmissionFactor, D06_Analysis, D19_EFChangeLog.

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDEFV** | TEXT | PK | S | Identificador da versão; **não pode colidir com `P10.IDEFV`** |  |  |  |
| 2 | `DsEFV` | TEXT | — | S | Nome dado pelo usuário |  |  |  |
| 3 | `DateIDEFV` | DATE | — | S | Data de referência |  |  |  |
| 4 | `GWPSet` | TEXT | — | S | Conjunto de GWP declarado |  |  |  |
| 5 | `SourceEFV` | TEXT | — | S | **Obrigatório**: origem dos valores. Sem procedência declarada, a versão não é aceita |  |  |  |
| 6 | `LicenseEFV` | TEXT | — | N | Condições de uso declaradas pelo usuário |  |  |  |
| 7 | `BasedOnIDEFV` (P10_EFVersion) | TEXT | FK | N | Versão da base cujos fatores são herdados para os materiais não informados em `D05` |  |  |  |
| 8 | `Origin` | TEXT | — | S | Typed (digitada), Published (publicada) ou Own (do usuário) |  | 'Typed', 'Published', 'Own' | +0.11 |
| 9 | `SourceDocTitle` | TEXT | — | N | Título do documento de origem da lista |  |  | +0.11 |
| 10 | `SourceInstitution` | TEXT | — | N | Instituição que publica a lista |  |  | +0.11 |
| 11 | `SourceEdition` | TEXT | — | N | Edição do documento de origem |  |  | +0.11 |
| 12 | `SourceURL` | TEXT | — | N | Endereço do documento de origem |  |  | +0.11 |
| 13 | `SourceAccessDate` | TEXT | — | N | Data de acesso ao documento de origem |  |  | +0.11 |
| 14 | `ImportFile` | TEXT | — | N | Arquivo importado |  |  | +0.11 |
| 15 | `ImportHash` | TEXT | — | N | Hash SHA-256 do arquivo importado |  |  | +0.11 |
| 16 | `ImportedBy` | TEXT | — | N | Quem importou |  |  | +0.11 |
| 17 | `ImportedAt` | TEXT | — | N | Data e hora da importação |  |  | +0.11 |

### D05_UserEmissionFactor

Fatores de emissão do usuário · desde 0.9 · chave primária: **IDM + IDEFV**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDM** (P09_Material) | TEXT | PK · FK | S | Material |  |  |  |
| 2 | **IDEFV** (P10_EFVersion ou D04_UserEFVersion) | TEXT | PK · ref | S | Versão do usuário |  |  |  |
| 3 | `EF` | REAL | — | S | Fator informado | conf. `P09.EFBasis` | >= 0 |  |
| 4 | `EFnotes` | TEXT | — | N | Origem do valor |  |  |  |
| 5 | `Author` | TEXT | — | N | Autor do registro ou da alteração (nome informado na tela) |  |  | +0.11 |
| 6 | `ChangedAt` | TEXT | — | N | Data e hora da alteração (ISO 8601) |  |  | +0.11 |
| 7 | `Reason` | TEXT | — | N | Motivo e procedência informados para a alteração |  |  | +0.11 |

### D06_Analysis

Configuração da análise (modo EC ou FC, categoria, combustível, versões) · desde 0.10 · chave primária: **IDA**

Sua chave é usada em: C23_UtilityFactor, C24_UsePhaseEnergy, C25_UsePhaseGHG, C26_CradleToGrave, C27_CumulativeGHG, C28_LightweightingEffect, C29_VehiclePrice, C30_CostCashFlow, C31_LifeCycleCost, C36_SensitivityPoint, D07_AnalysisVehicle, D08_ControlParamValue, D09_Run, D10_MaintenanceScenario, D23_UserScenario.

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDA** | INTEGER | PK | S | Análise |  |  |  |
| 2 | `DsA` | TEXT | — | S | Nome |  |  |  |
| 3 | `Mode` | TEXT | — | S | `EC` (comparação equalizada) ou `FC` (comparação livre) |  | 'EC', 'FC' |  |
| 4 | `AnalysisType` | TEXT | — | S | `GHG_LCA_LCC` (padrão), `SENSITIVITY`, `MONTE_CARLO` ou `LIGHTWEIGHTING` |  | 'GHG_LCA_LCC', 'SENSITIVITY', 'MONTE_CARLO', 'LIGHTWEIGHTING' |  |
| 5 | `IDVC` (P29_VehicleCategory) | TEXT | FK | N | Categoria |  |  |  |
| 6 | `IDMVRef` (P26_MarketVehicle) | INTEGER | FK | N | ICEV de referência |  |  |  |
| 7 | `FuelScenario` | TEXT | — | S | Combustível da rodada |  |  |  |
| 8 | `TestNorm` | TEXT | — | S | `NBR`, `EPA`, `NEDC` ou `WLTC` |  | 'NBR', 'EPA', 'NEDC', 'WLTC' |  |
| 9 | `DistanceCurve` | TEXT | — | S | Curva de distância diária |  |  |  |
| 10 | `IDEFV` (P10_EFVersion ou D04_UserEFVersion) | TEXT | ref | S | Versão dos fatores de emissão (`P10` ou `D04`; sem chave estrangeira, como em `D02`) |  |  |  |
| 11 | `IDMPV` (P05_MassParamVersion) | INTEGER | ref | S | Versão dos parâmetros de massa |  |  |  |
| 12 | `IDAPV` (P23_AssemblyParamVersion) | TEXT | ref | S | Versão dos parâmetros de montagem |  |  |  |
| 13 | `Boundary` | TEXT | — | S | `MAT` ou `MAT_ASM` (padrão) |  | 'MAT', 'MAT_ASM' |  |
| 14 | `SPHEVEco` | INTEGER | — | S | 0 (padrão) ou 1 |  | 0, 1 |  |
| 15 | `LightweightingOn` | INTEGER | — | S | 0 (padrão) ou 1 |  | 0, 1 |  |
| 16 | `ParamProfile` | TEXT | — | S | `Basic`, `Expert` (padrão) ou `Expanded` |  | 'Basic', 'Expert', 'Expanded' |  |
| 17 | `CombinedPowerRule` | TEXT | — | S | `Default` (padrão: fatores de `P53`) ou `ExcelParity` (fatores de `P56` onde existirem) |  | 'Default', 'ExcelParity' |  |
| 18 | `NotesIDA` | TEXT | — | N | Observações |  |  |  |
| 19 | `EoLMethod` | TEXT | — | S | Método de fim de vida (B1, T17): `GLIDER_BATTERY` (padrão), `AGGREGATE_VEHICLE` ou `EXCLUDED`. Coluna acrescentada na 0.11 |  | 'GLIDER_BATTERY', 'AGGREGATE_VEHICLE', 'EXCLUDED' | +0.11 |

### D07_AnalysisVehicle

Casos da análise (um por motorização ou veículo escolhido) · desde 0.10 · chave primária: **IDA + IDCase**

Sua chave é usada em: C15_Replacement, C16_EndOfLife, C17_CycleStatistics, C18_TractiveEnergy, C19_EnergyIntensity, C20_PowerSizing, C21_BatterySizing, C22_EqualizationLog, C24_UsePhaseEnergy, C25_UsePhaseGHG, C26_CradleToGrave, C27_CumulativeGHG, C28_LightweightingEffect, C29_VehiclePrice, C30_CostCashFlow, C31_LifeCycleCost, C34_MassValidation, C35_VehicleLifeStage, C36_SensitivityPoint, D12_CombinedPowerOverride.

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDA** (D06_Analysis) | INTEGER | PK · FK | S | Análise |  |  |  |
| 2 | **IDCase** | INTEGER | PK | S | Ordem do caso, de 1 a 7 |  | 1 a 7 |  |
| 3 | `CaseKey` | TEXT | — | S | Rótulo estável: `A01`…`A56` em EC, `SV1`…`SV7` em FC |  |  |  |
| 4 | `CaseRole` | TEXT | — | S | `REF`, `EQ` ou `FC` |  | 'REF', 'EQ', 'FC' |  |
| 5 | `IDVPT` (P12_Powertrain) | TEXT | FK | S | Motorização |  |  |  |
| 6 | `IDMV` (P26_MarketVehicle) | INTEGER | FK | N | Veículo de mercado de origem |  |  |  |
| 7 | `IDV` (D02_EvaluationAlternative) | INTEGER | FK | S | Veículo do projeto |  |  |  |
| 8 | `IDEA` (D02_EvaluationAlternative) | INTEGER | FK | S | Alternativa de avaliação do veículo |  |  |  |
| 9 | `FuelBlend` | TEXT | — | N | Combustível ou mistura do caso. Nulo herda `D06.FuelScenario` |  |  |  |
| 10 | `IDPBE` (P36_PBEVEdition) | TEXT | FK | N | Edição do PBEV usada |  |  |  |
| 11 | `SizingOrigin` | TEXT | — | S | `Manufacturer`, `ExcelReference`, `Calculated` ou `Pending` |  | 'Manufacturer', 'ExcelReference', 'Calculated', 'Pending' |  |
| 12 | `DeclaredMassKg` | REAL | — | N | Massa declarada do caso, kg (B1, T38). Nulo: sem declarada. Coluna da 0.11 |  |  | +0.11 |
| 13 | `MassAdjustmentKg` | REAL | — | S | Diferença de massa alocada a carroceria e chassi, kg com sinal; padrão 0. Coluna da 0.11 |  |  | +0.11 |
| 14 | `MassBodyShare` | REAL | — | N | Parcela `s` da diferença para a carroceria, 0 a 1. Nulo: `P63` da receita. Coluna da 0.11 |  |  | +0.11 |
| 15 | `DeclaredSource` | TEXT | — | N | Origem da massa declarada. Coluna da 0.11 |  |  | +0.11 |
| 16 | `MassCalibrationMode` | TEXT | — | N | Calibração automática da massa: nulo = regra padrão (automática só para `SizingOrigin = Manufacturer`), `ON` liga, `OFF` desliga. Coluna da 0.11 (20/11/2026) |  |  | +0.11 |

### D08_ControlParamValue

Parâmetros do Control Panel alterados pelo usuário · desde 0.10 · chave primária: **IDA + IDCP + Profile**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDA** (D06_Analysis) | INTEGER | PK · FK | S | Análise |  |  |  |
| 2 | **IDCP** (P30_ControlParam) | TEXT | PK · FK | S | Parâmetro |  |  |  |
| 3 | **Profile** | TEXT | PK | S | Perfil a que a alteração pertence: `Basic`, `Expert` ou `Expanded` |  | 'Basic', 'Expert', 'Expanded' |  |
| 4 | `Value` | REAL | — | N | Valor numérico |  |  |  |
| 5 | `ValueText` | TEXT | — | N | Valor textual |  |  |  |
| 6 | `ValueSource` | TEXT | — | S | Origem do valor. Não pode ser vazia |  |  |  |
| 7 | `UpdatedAt` | TEXT | — | S | Data e hora da alteração |  |  |  |

### D09_Run

Rodada congelada (entradas, hash e estado) · desde 0.10 · chave primária: **RunID**

Sua chave é usada em: C15_Replacement, C16_EndOfLife, C17_CycleStatistics, C18_TractiveEnergy, C19_EnergyIntensity, C20_PowerSizing, C21_BatterySizing, C22_EqualizationLog, C23_UtilityFactor, C24_UsePhaseEnergy, C25_UsePhaseGHG, C26_CradleToGrave, C27_CumulativeGHG, C28_LightweightingEffect, C29_VehiclePrice, C30_CostCashFlow, C31_LifeCycleCost, C34_MassValidation, C35_VehicleLifeStage, C36_SensitivityPoint, R45_PowertrainSummary.

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **RunID** (M01_RunMetadata) | TEXT | PK · FK | S | Execução |  |  |  |
| 2 | `IDA` (D06_Analysis) | INTEGER | FK | S | Análise |  |  |  |
| 3 | `RunSeq` | INTEGER | — | S | Número de ordem, a partir de 1 (`S1`, `S2`, …) |  | >= 1 |  |
| 4 | `FrozenAt` | TEXT | — | S | Data e hora do congelamento |  |  |  |
| 5 | `InputSnapshot` | TEXT | — | S | JSON canônico de tudo o que entrou no cálculo |  |  |  |
| 6 | `InputHash` | TEXT | — | S | SHA-256 de `InputSnapshot`, em 64 caracteres hexadecimais |  |  |  |
| 7 | `ParamBaseHash` | TEXT | — | S | Impressão digital da base |  |  |  |
| 8 | `ReferenceWorkbook` | TEXT | — | S | Arquivo de validação |  |  |  |
| 9 | `CalculatorVersion` | TEXT | — | S | Versão do programa |  |  |  |
| 10 | `Status` | TEXT | — | S | `Frozen` (padrão), `Calculated` ou `Failed` |  | 'Frozen', 'Calculated', 'Failed' |  |
| 11 | `NotesRun` | TEXT | — | N | Observações |  |  |  |
| 12 | `RunName` | TEXT | — | N | Nome da rodada dado pelo usuário (até 60 caracteres, único na análise); não entra no InputHash (0.17, docs/23 seção 10) |  |  | +0.17 |

### D10_Item

Itens do cenário de manutenção do usuário · desde 0.11 · chave primária: **IDMS + IDMI**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDMS** (D10_MaintenanceScenario) | INTEGER | PK · FK | S | Cenário de manutenção a que o item pertence |  |  |  |
| 2 | **IDMI** (P31_MaintenanceItem) | TEXT | PK · FK | S | `TIRE`, `BATT_AUX`, `BATT_TRAC`, `FLD_77` a `FLD_83` |  |  |  |
| 3 | `IntervalKm` | REAL | — | N | Intervalo de reposição, km; nulo = item inativo |  |  |  |
| 4 | `Active` | INTEGER | — | S | 1 = item reposto; 0 = desligado pelo usuário |  | 0, 1 |  |

### D10_MaintenanceScenario

Cenário de manutenção e vida útil da análise · desde 0.11 · chave primária: **IDMS**

Sua chave é usada em: D10_Item.

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDMS** | INTEGER | PK | S | Cenário de manutenção (um por análise) |  |  |  |
| 2 | `IDA` (D06_Analysis) | INTEGER | FK | S | FK→D06, uma linha por análise |  |  |  |
| 3 | `MaintenanceMode` | TEXT | — | S | `Sim`, `Sim Bat`, `Não`; padrão `Sim` |  | 'Sim', 'Sim Bat', 'Não' |  |
| 4 | `Scenario` | TEXT | — | S | `REFERENCE` ou `USER` |  | 'REFERENCE', 'USER' |  |
| 5 | `VehicleLifeKm` | REAL | — | N | Vida do veículo; vazio usa o valor do painel (km) |  |  |  |
| 6 | `BatteryLifeKm` | REAL | — | N | opcionais; padrão `X74` e `X75` do painel |  |  |  |
| 7 | `Author` | TEXT | — | N | Autor do registro ou da alteração (nome informado na tela) |  |  |  |
| 8 | `ChangedAt` | TEXT | — | N | Data e hora da alteração (ISO 8601) |  |  |  |

### D12_CombinedPowerOverride

Ajuste do usuário dos fatores de uso combinado por caso · desde 0.10 · chave primária: **IDA + IDCase**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDA** (D07_AnalysisVehicle) | INTEGER | PK · FK | S | Análise |  |  |  |
| 2 | **IDCase** (D07_AnalysisVehicle) | INTEGER | PK · FK | S | Caso |  |  |  |
| 3 | `FactorICE` | REAL | — | S | Fator de uso combinado do motor a combustão, de 0 a 1 |  | 0 a 1 |  |
| 4 | `FactorEE` | REAL | — | S | Fator de uso combinado do motor elétrico, de 0 a 1 |  | 0 a 1 |  |
| 5 | `NotesCPO` | TEXT | — | N | Justificativa |  |  |  |

### D13_UserRecipe

Receita de materiais do usuário (cabeçalho) · desde 0.11 · chave primária: **IDVMRU**

Sua chave é usada em: D14_UserMaterialShare.

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDVMRU** | TEXT | PK | S | FK→D13 |  |  |  |
| 2 | `DsVMRU` | TEXT | — | S | Nome da receita do usuário |  |  |  |
| 3 | `IDVMRBase` (P15_VehicleMaterialRecipe) | TEXT | FK | S | S, FK→P15 |  |  |  |
| 4 | `IDVPT` (P12_Powertrain) | TEXT | FK | S | S, FK→P12 |  |  |  |
| 5 | `IDVDT` (P13_DesignType) | TEXT | ref | S | Carroceria típica |  |  |  |
| 6 | `IDVS` (P14_VehicleSize) | TEXT | ref | S | Porte típico |  |  |  |
| 7 | `Author` | TEXT | — | N | Autor do registro ou da alteração (nome informado na tela) |  |  |  |
| 8 | `CreatedAt` | TEXT | — | N | Data e hora ISO 8601 |  |  |  |
| 9 | `UpdatedAt` | TEXT | — | S | Data e hora da alteração |  |  |  |
| 10 | `NotesU` | TEXT | — | N | Observações |  |  |  |

### D14_UserMaterialShare

Linhas da receita do usuário · desde 0.11 · chave primária: **IDVMRU + IDGG + IDM**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDVMRU** (D13_UserRecipe) | TEXT | PK · FK | S | FK→D13 |  |  |  |
| 2 | **IDGG** (P04_GreetGroup) | TEXT | PK · FK | S | FK→P04 |  |  |  |
| 3 | **IDM** (P09_Material) | TEXT | PK · FK | S | FK→P09 |  |  |  |
| 4 | `MshareGG` | REAL | — | S | REAL, ≥ 0 |  | >= 0 |  |
| 5 | `SourceU` | TEXT | — | N | obrigatório quando difere da receita-base |  |  |  |
| 6 | `ChangedBy` | TEXT | — | N | Autor da alteração |  |  |  |
| 7 | `ChangedAt` | TEXT | — | N | Data e hora da alteração (ISO 8601) |  |  |  |

### D15_UserBatteryModel

Modelo de bateria do usuário · desde 0.11 · chave primária: **IDBMdU**

Sua chave é usada em: D16_UserBatteryShare.

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDBMdU** | TEXT | PK | S | Modelo de bateria do usuário (prefixo UB-) |  |  |  |
| 2 | `DsBMdU` | TEXT | — | S | Nome do modelo de bateria do usuário |  |  |  |
| 3 | `IDBMdBase` (P19_BatteryModel) | TEXT | FK | S | FK→P19 |  |  |  |
| 4 | `IDVPT` (P12_Powertrain) | TEXT | FK | N | Trem de força típico da receita |  |  |  |
| 5 | `IDBTe` (P18_BatteryTechnology) | TEXT | FK | N | Tecnologia |  |  |  |
| 6 | `RefEnergy` | REAL | — | N | Capacidade de referência | kWh |  |  |
| 7 | `RefPower` | REAL | — | N | Potência de referência | kW |  |  |
| 8 | `RefWeight` | REAL | — | N | `HEV`: `RefPower × PowerDensity`; demais: `RefEnergy × EnergyDensity` | kg |  |  |
| 9 | `Origin` | TEXT | — | S | `Typed` (decisão 3) |  |  |  |
| 10 | `Author` | TEXT | — | N | Autor do registro ou da alteração (nome informado na tela) |  |  |  |
| 11 | `CreatedAt` | TEXT | — | N | Data e hora ISO 8601 |  |  |  |
| 12 | `UpdatedAt` | TEXT | — | N | Data e hora da alteração |  |  |  |

### D16_UserBatteryShare

Composição do modelo de bateria do usuário · desde 0.11 · chave primária: **IDBMdU + IDGG + IDM**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDBMdU** (D15_UserBatteryModel) | TEXT | PK · FK | S | Modelo de bateria do usuário |  |  |  |
| 2 | **IDGG** (P04_GreetGroup) | TEXT | PK · FK | S | Grupo GREET: `A`, `B`, `C`, `D`, `E`, `F`, `G`, `H`, `Iaux`, `Iprinc`, `J`, `K` |  |  |  |
| 3 | **IDM** (P09_Material) | TEXT | PK · FK | S | Material. **É texto**: além de códigos numéricos, a base usa `4a`, `4b`, `46a` e `46b` |  |  |  |
| 4 | `BMshareGG` | REAL | — | S | Participação mássica; renomeada de `BMshare` (divergência 1) | fração | >= 0 |  |

### D17_UserAssemblyVersion

Versão de montagem do usuário · desde 0.11 · chave primária: **IDAPVU**

Sua chave é usada em: D18_UserAssemblyEnergy.

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDAPVU** | TEXT | PK | S | Versão de montagem do usuário (prefixo UA-) |  |  |  |
| 2 | `DsAPVU` | TEXT | — | S | Nome da versão de montagem do usuário |  |  |  |
| 3 | `Method` | TEXT | — | S | `fixed`, `from_EF`, `process` |  | 'fixed', 'from_EF', 'process' |  |
| 4 | `FixedGHGPerVehicle` | REAL | — | N | Valor agregado, quando `Method = fixed` | kg CO₂e/veículo |  |  |
| 5 | `Origin` | TEXT | — | S | `Typed` (decisão 3) |  |  |  |
| 6 | `Author` | TEXT | — | N | Autor do registro ou da alteração (nome informado na tela) |  |  |  |
| 7 | `CreatedAt` | TEXT | — | N | Data e hora ISO 8601 |  |  |  |
| 8 | `UpdatedAt` | TEXT | — | N | Data e hora da alteração |  |  |  |

### D18_UserAssemblyEnergy

Energia de montagem da versão do usuário · desde 0.11 · chave primária: **IDAPVU + IDAP + IDFuel**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDAPVU** (D17_UserAssemblyVersion) | TEXT | PK · FK | S | Versão de montagem do usuário |  |  |  |
| 2 | **IDAP** (P21_AssemblyProcess) | INTEGER | PK · FK | S | Processo de montagem |  |  |  |
| 3 | **IDFuel** (P24_EnergyCarrier) | TEXT | PK · FK | S | Portador de energia |  |  |  |
| 4 | `EnergyPerVehicle` | REAL | — | S | Energia do processo por veículo | MJ/veículo | >= 0 |  |
| 5 | `FuelShare` | REAL | — | S | Participação do portador no processo | fração | 0 a 1 |  |

### D19_EFChangeLog

Histórico de alterações dos fatores de emissão · desde 0.11 · chave primária: **IDLog**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDLog** | INTEGER | PK | S | Número da alteração no histórico |  |  |  |
| 2 | `IDEFV` (P10_EFVersion ou D04_UserEFVersion) | TEXT | ref | S | Versão dos fatores: `G22`, `G23`, `G24`, `BR25BR`, `BR25m`, `BR25GLO`, … |  |  |  |
| 3 | `IDM` (P09_Material) | TEXT | ref | S | Material. **É texto**: além de códigos numéricos, a base usa `4a`, `4b`, `46a` e `46b` |  |  |  |
| 4 | `Action` | TEXT | — | S | `edit`, `override`, `restore`, `remove`, `import` |  | 'edit', 'override', 'restore', 'remove', 'import' |  |
| 5 | `OldEF` | REAL | — | N | Fator anterior (kg CO₂e por unidade) |  |  |  |
| 6 | `NewEF` | REAL | — | N | Fator novo (kg CO₂e por unidade) |  |  |  |
| 7 | `Author` | TEXT | — | N | Autor do registro ou da alteração (nome informado na tela) |  |  |  |
| 8 | `ChangedAt` | TEXT | — | S | Data e hora da alteração (ISO 8601) |  |  |  |
| 9 | `Reason` | TEXT | — | N | Motivo e procedência informados para a alteração |  |  |  |

### D20_UserMassParamVersion

Conjunto de parâmetros de massa do usuário · desde 0.11 · chave primária: **IDMPVU**

Sua chave é usada em: D21_UserMassParam.

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDMPVU** | TEXT | PK | S | Conjunto de parâmetros de massa do usuário (prefixo UM-) |  |  |  |
| 2 | `DsMPVU` | TEXT | — | S | Nome do conjunto |  |  |  |
| 3 | `IDMPVBase` (P05_MassParamVersion) | INTEGER | FK | S | FK→P05 |  |  |  |
| 4 | `Origin` | TEXT | — | S | `Own` |  |  |  |
| 5 | `Author` | TEXT | — | N | Autor do registro ou da alteração (nome informado na tela) |  |  |  |
| 6 | `CreatedAt` | TEXT | — | N | Data e hora ISO 8601 |  |  |  |
| 7 | `NotesMPV` | TEXT | — | N | Observações |  |  |  |

### D21_UserMassParam

Valores do conjunto de parâmetros de massa do usuário · desde 0.11 · chave primária: **IDMPVU + IDSG**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDMPVU** (D20_UserMassParamVersion) | TEXT | PK · FK | S | Conjunto de parâmetros de massa do usuário |  |  |  |
| 2 | **IDSG** (P02_VehicleSubgroup) | INTEGER | PK · FK | S | Subgrupo do veículo (1 a 43) |  |  |  |
| 3 | `Beta` | REAL | — | N | Expoente da lei de escala; `Beta ≥ 0` |  |  |  |
| 4 | `GCR` | REAL | — | N | Valor de referência do parâmetro; `GCR > 0` | conf. `utGCR` |  |  |
| 5 | `utGCR` | TEXT | — | N | Unidade de `GCR` |  |  |  |
| 6 | `MR` | REAL | — | N | Massa de referência; `MR ≥ 0` | kg |  |  |
| 7 | `fLM` | REAL | — | N | Fator de leveza; padrão `1,0`; ver §15.3 do Documento 1 |  |  |  |
| 8 | `Reference` | TEXT | — | N | Fonte do parâmetro |  |  |  |
| 9 | `ChangedBy` | TEXT | — | N | Autor da alteração |  |  |  |
| 10 | `ChangedAt` | TEXT | — | N | Data e hora da alteração (ISO 8601) |  |  |  |

### D22_FormatSetting

Formato de exibição dos números (T47) · desde 0.11 · chave primária: **SettingKey**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **SettingKey** | TEXT | PK | S | PK; hoje só `format` |  |  |  |
| 2 | `SettingValue` | TEXT | — | S | Valor da configuração de formato (casas, unidade, separador) |  |  |  |

### D23_UserScenario

 · desde 0.17 · chave primária: **IDUS**

Sua chave é usada em: D24_UserScenarioValue.

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDUS** | TEXT | PK | S | Código do cenário do usuário (US-n) |  |  |  |
| 2 | `IDA` (D06_Analysis) | INTEGER | FK | S | Análise a que o cenário pertence |  |  |  |
| 3 | `DsUS` | TEXT | — | S | Nome dado pelo usuário |  |  |  |
| 4 | `CreatedAt` | TEXT | — | N | Data e hora da criação (ISO 8601) |  |  |  |
| 5 | `NotesUS` | TEXT | — | N | Observações do usuário |  |  |  |

### D24_UserScenarioValue

 · desde 0.17 · chave primária: **IDUS + IDCP**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDUS** (D23_UserScenario) | TEXT | PK · FK | S | Cenário do usuário |  |  |  |
| 2 | **IDCP** (P30_ControlParam) | TEXT | PK · ref | S | Parâmetro da P30 ou `VEHICLE_MASS` |  |  |  |
| 3 | `Value` | REAL | — | S | Razão ou valor absoluto, conforme `Mode` |  |  |  |
| 4 | `Mode` | TEXT | — | S | `Ratio` (multiplica a base) ou `Absolute` (substitui) |  | 'Ratio', 'Absolute' |  |

## Tabelas de cálculo (C) — derivadas, recalculáveis

### C01_MassBySubgroup

Massa por subgrupo · desde 0.9 · chave primária: **IDV + IDEA + IDSG**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDV** (D01_Vehicle) | INTEGER | PK · ref | S | Veículo |  |  |  |
| 2 | **IDEA** (D02_EvaluationAlternative) | INTEGER | PK · ref | S | Alternativa de avaliação |  |  |  |
| 3 | **IDSG** (P02_VehicleSubgroup) | INTEGER | PK · ref | S | Subgrupo do veículo (1 a 43) |  |  |  |
| 4 | `IDGG` (P04_GreetGroup) | TEXT | ref | S | Grupo GREET: `A`, `B`, `C`, `D`, `E`, `F`, `G`, `H`, `Iaux`, `Iprinc`, `J`, `K` |  |  |  |
| 5 | `IDVP` (P07_VehicleParam) | INTEGER | ref | S | Parâmetro do veículo (2 a 42) |  |  |  |
| 6 | `GC` | REAL | — | S | Valor do parâmetro | conf. `P07.utVP` |  |  |
| 7 | `Beta` | REAL | — | S | Expoente da lei de escala; `Beta ≥ 0` |  |  |  |
| 8 | `GCR` | REAL | — | S | Valor de referência do parâmetro; `GCR > 0` | conf. `utGCR` |  |  |
| 9 | `MR` | REAL | — | S | Massa de referência; `MR ≥ 0` | kg |  |  |
| 10 | `fLM` | REAL | — | S | Fator de leveza; padrão `1,0`; ver §15.3 do Documento 1 |  |  |  |
| 11 | `ME` | REAL | — | S | Massa estimada do subgrupo, ME = MR·(GC/GCR)^β·fLM (kg) |  |  |  |

### C02_MassByGroup

Massa por grupo GREET, com a calibração · desde 0.9 · chave primária: **IDV + IDEA + IDGG**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDV** (D01_Vehicle) | INTEGER | PK · ref | S | Veículo |  |  |  |
| 2 | **IDEA** (D02_EvaluationAlternative) | INTEGER | PK · ref | S | Alternativa de avaliação |  |  |  |
| 3 | **IDGG** (P04_GreetGroup) | TEXT | PK · ref | S | Grupo GREET: `A`, `B`, `C`, `D`, `E`, `F`, `G`, `H`, `Iaux`, `Iprinc`, `J`, `K` |  |  |  |
| 4 | `MassIDGG` | REAL | — | S | Massa do grupo GREET usada no cálculo (kg) |  |  |  |
| 5 | `EstimatedMassKg` | REAL | — | N | Massa estimada do grupo antes da calibração (kg) |  |  | +0.11 |
| 6 | `CalibrationKg` | REAL | — | S | Parcela da calibração de massa atribuída ao grupo (só carroceria e chassi; kg) |  |  | +0.11 |
| 7 | `FinalMassKg` | REAL | — | N | Massa final do grupo após a calibração (kg) |  |  | +0.11 |

### C03_MassByMaterialGroup

Massa por material e grupo · desde 0.9 · chave primária: **IDV + IDEA + IDGG + IDM**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDV** (D01_Vehicle) | INTEGER | PK · ref | S | Veículo |  |  |  |
| 2 | **IDEA** (D02_EvaluationAlternative) | INTEGER | PK · ref | S | Alternativa de avaliação |  |  |  |
| 3 | **IDGG** (P04_GreetGroup) | TEXT | PK · ref | S | Grupo GREET: `A`, `B`, `C`, `D`, `E`, `F`, `G`, `H`, `Iaux`, `Iprinc`, `J`, `K` |  |  |  |
| 4 | **IDM** (P09_Material) | TEXT | PK · ref | S | Material. **É texto**: além de códigos numéricos, a base usa `4a`, `4b`, `46a` e `46b` |  |  |  |
| 5 | `MshareGG` | REAL | — | S | Participação mássica; `0 ≤ MshareGG ≤ 1` | fração |  |  |
| 6 | `MassIDMpGG` | REAL | — | S | Massa do material no grupo GREET (kg) |  |  |  |

### C04_GHGByMaterialGroup

GEE por material e grupo · desde 0.9 · chave primária: **IDV + IDEA + IDGG + IDM**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDV** (D01_Vehicle) | INTEGER | PK · ref | S | Veículo |  |  |  |
| 2 | **IDEA** (D02_EvaluationAlternative) | INTEGER | PK · ref | S | Alternativa de avaliação |  |  |  |
| 3 | **IDGG** (P04_GreetGroup) | TEXT | PK · ref | S | Grupo GREET: `A`, `B`, `C`, `D`, `E`, `F`, `G`, `H`, `Iaux`, `Iprinc`, `J`, `K` |  |  |  |
| 4 | **IDM** (P09_Material) | TEXT | PK · ref | S | Material. **É texto**: além de códigos numéricos, a base usa `4a`, `4b`, `46a` e `46b` |  |  |  |
| 5 | `EF` | REAL | — | N | Fator de emissão; `EF ≥ 0` | conf. `P09.EFBasis` |  |  |
| 6 | `GHGIDMpGG` | REAL | — | S | Emissão do material no grupo (kg CO₂e) |  |  |  |
| 7 | `HasFactor` | INTEGER | — | S | 1 se o material tem fator de emissão na versão escolhida |  |  |  |

### C05_GHGByGroup

GEE por grupo · desde 0.9 · chave primária: **IDV + IDEA + IDGG**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDV** (D01_Vehicle) | INTEGER | PK · ref | S | Veículo |  |  |  |
| 2 | **IDEA** (D02_EvaluationAlternative) | INTEGER | PK · ref | S | Alternativa de avaliação |  |  |  |
| 3 | **IDGG** (P04_GreetGroup) | TEXT | PK · ref | S | Grupo GREET: `A`, `B`, `C`, `D`, `E`, `F`, `G`, `H`, `Iaux`, `Iprinc`, `J`, `K` |  |  |  |
| 4 | `GHGIDGG` | REAL | — | S | Emissão do grupo GREET (kg CO₂e) |  |  |  |

### C06_BatteryMassByMaterial

Massa da bateria por material · desde 0.9 · chave primária: **IDV + IDEA + IDBMd + IDGG + IDM**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDV** (D01_Vehicle) | INTEGER | PK · ref | S | Veículo |  |  |  |
| 2 | **IDEA** (D02_EvaluationAlternative) | INTEGER | PK · ref | S | Alternativa de avaliação |  |  |  |
| 3 | **IDBMd** (P19_BatteryModel ou P58_GenericBatteryModel) | TEXT | PK · ref | S | Modelo de bateria; `'NA'` = veículo sem bateria de tração |  |  |  |
| 4 | **IDGG** (P04_GreetGroup) | TEXT | PK · ref | S | Grupo GREET: `A`, `B`, `C`, `D`, `E`, `F`, `G`, `H`, `Iaux`, `Iprinc`, `J`, `K` |  |  |  |
| 5 | **IDM** (P09_Material) | TEXT | PK · ref | S | Material. **É texto**: além de códigos numéricos, a base usa `4a`, `4b`, `46a` e `46b` |  |  |  |
| 6 | `BMshareGG` | REAL | — | S | Participação mássica; renomeada de `BMshare` (divergência 1) | fração |  |  |
| 7 | `MassIDMpGGB` | REAL | — | S | Massa do material na bateria (kg) |  |  |  |

### C07_BatteryGHGByMaterial

GEE da bateria por material · desde 0.9 · chave primária: **IDV + IDEA + IDBMd + IDGG + IDM**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDV** (D01_Vehicle) | INTEGER | PK · ref | S | Veículo |  |  |  |
| 2 | **IDEA** (D02_EvaluationAlternative) | INTEGER | PK · ref | S | Alternativa de avaliação |  |  |  |
| 3 | **IDBMd** (P19_BatteryModel ou P58_GenericBatteryModel) | TEXT | PK · ref | S | Modelo de bateria; `'NA'` = veículo sem bateria de tração |  |  |  |
| 4 | **IDGG** (P04_GreetGroup) | TEXT | PK · ref | S | Grupo GREET: `A`, `B`, `C`, `D`, `E`, `F`, `G`, `H`, `Iaux`, `Iprinc`, `J`, `K` |  |  |  |
| 5 | **IDM** (P09_Material) | TEXT | PK · ref | S | Material. **É texto**: além de códigos numéricos, a base usa `4a`, `4b`, `46a` e `46b` |  |  |  |
| 6 | `EF` | REAL | — | N | Fator de emissão; `EF ≥ 0` | conf. `P09.EFBasis` |  |  |
| 7 | `GHGIDMpGGB` | REAL | — | S | Emissão do material na bateria (kg CO₂e) |  |  |  |
| 8 | `HasFactor` | INTEGER | — | S | 1 se o material tem fator de emissão na versão escolhida |  |  |  |

### C10_MassGHGByGroup

Massa e GEE por grupo · desde 0.9 · chave primária: **IDV + IDEA + IDGG**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDV** (D01_Vehicle) | INTEGER | PK · ref | S | Veículo |  |  |  |
| 2 | **IDEA** (D02_EvaluationAlternative) | INTEGER | PK · ref | S | Alternativa de avaliação |  |  |  |
| 3 | **IDGG** (P04_GreetGroup) | TEXT | PK · ref | S | Grupo GREET: `A`, `B`, `C`, `D`, `E`, `F`, `G`, `H`, `Iaux`, `Iprinc`, `J`, `K` |  |  |  |
| 4 | `MassIDGG` | REAL | — | S | Massa do grupo GREET, veículo e bateria (kg) |  |  |  |
| 5 | `GHGIDGG` | REAL | — | S | Emissão do grupo GREET (kg CO₂e) |  |  |  |

### C11_MassGHGByMaterial

Massa e GEE por material · desde 0.9 · chave primária: **IDV + IDEA + IDM**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDV** (D01_Vehicle) | INTEGER | PK · ref | S | Veículo |  |  |  |
| 2 | **IDEA** (D02_EvaluationAlternative) | INTEGER | PK · ref | S | Alternativa de avaliação |  |  |  |
| 3 | **IDM** (P09_Material) | TEXT | PK · ref | S | Material. **É texto**: além de códigos numéricos, a base usa `4a`, `4b`, `46a` e `46b` |  |  |  |
| 4 | `MassIDM` | REAL | — | S | Massa do material no veículo (kg) |  |  |  |
| 5 | `GHGIDM` | REAL | — | S | Emissão do material no veículo (kg CO₂e) |  |  |  |

### C12_MassGHGByVehicle

Massa e GEE do veículo · desde 0.9 · chave primária: **IDV + IDEA**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDV** (D01_Vehicle) | INTEGER | PK · ref | S | Veículo |  |  |  |
| 2 | **IDEA** (D02_EvaluationAlternative) | INTEGER | PK · ref | S | Alternativa de avaliação |  |  |  |
| 3 | `MassIDV` | REAL | — | S | Massa total do veículo (kg) |  |  |  |
| 4 | `GHGIDV` | REAL | — | S | Emissão dos materiais do veículo (kg CO₂e) |  |  |  |

### C13_AssemblyGHG

GEE da montagem por processo · desde 0.9 · chave primária: **IDV + IDEA + IDAP**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDV** (D01_Vehicle) | INTEGER | PK · ref | S | Veículo |  |  |  |
| 2 | **IDEA** (D02_EvaluationAlternative) | INTEGER | PK · ref | S | Alternativa de avaliação |  |  |  |
| 3 | **IDAP** (P21_AssemblyProcess) | INTEGER | PK · ref | S | Processo de montagem |  |  |  |
| 4 | `EnergyPerVehicle` | REAL | — | S | Energia do processo por veículo | MJ/veículo |  |  |
| 5 | `GHGAssembly` | REAL | — | S | Emissão do processo de montagem (kg CO₂e por veículo) |  |  |  |

### C14_CradleToGate

Total do berço ao portão · desde 0.9 · chave primária: **IDV + IDEA**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **IDV** (D01_Vehicle) | INTEGER | PK · ref | S | Veículo |  |  |  |
| 2 | **IDEA** (D02_EvaluationAlternative) | INTEGER | PK · ref | S | Alternativa de avaliação |  |  |  |
| 3 | `MassIDV` | REAL | — | S | Massa total do veículo (kg) |  |  |  |
| 4 | `GHGMaterials` | REAL | — | S | Emissão dos materiais (kg CO₂e) |  |  |  |
| 5 | `GHGAssembly` | REAL | — | S | Emissão da montagem (kg CO₂e) |  |  |  |
| 6 | `GHGCradleToGate` | REAL | — | S | Total do berço ao portão, materiais + montagem (kg CO₂e) |  |  |  |
| 7 | `GHGperKg` | REAL | — | N | Intensidade: total dividido pela massa (kg CO₂e/kg) |  |  |  |
| 8 | `MassNoFactor` | REAL | — | S | Massa de materiais sem fator de emissão (kg) |  |  |  |
| 9 | `ShareNoFactor` | REAL | — | S | Fração da massa sem fator de emissão |  |  |  |

### C15_Replacement

Reposições da manutenção (T16) · desde 0.11 · chave primária: **RunID + IDCase + IDMI + EventIndex**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **RunID** (D09_Run) | TEXT | PK · FK | S | Identificador da execução (UUID) |  |  |  |
| 2 | `IDA` (D07_AnalysisVehicle) | INTEGER | FK | S | Análise |  |  |  |
| 3 | **IDCase** (D07_AnalysisVehicle) | INTEGER | PK · FK | S | Ordem do caso, de 1 a 7 |  |  |  |
| 4 | **IDMI** (P31_MaintenanceItem) | TEXT | PK · FK | S | `TIRE`, `BATT_AUX`, `BATT_TRAC`, `FLD_77` a `FLD_83` |  |  |  |
| 5 | **EventIndex** | INTEGER | PK | S | Número da reposição ao longo da vida (1, 2, …) |  | >= 1 |  |
| 6 | `EventKm` | REAL | — | S | Quilometragem em que a reposição ocorre (km) |  |  |  |
| 7 | `GHGkg` | REAL | — | S | Emissão da reposição (kg CO₂e) |  |  |  |

### C16_EndOfLife

Fim de vida (T17) · desde 0.11 · chave primária: **RunID + IDCase**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **RunID** (D09_Run) | TEXT | PK · FK | S | Identificador da execução (UUID) |  |  |  |
| 2 | `IDA` (D07_AnalysisVehicle) | INTEGER | FK | S | Análise |  |  |  |
| 3 | **IDCase** (D07_AnalysisVehicle) | INTEGER | PK · FK | S | Ordem do caso, de 1 a 7 |  |  |  |
| 4 | `EoLMethod` | TEXT | — | S | Método de fim de vida (B1, T17): `GLIDER_BATTERY` (padrão), `AGGREGATE_VEHICLE` ou `EXCLUDED`. Coluna acrescentada na 0.11 |  | 'GLIDER_BATTERY', 'AGGREGATE_VEHICLE', 'EXCLUDED' |  |
| 5 | `GliderMassKg` | REAL | — | N | Massa do glider (veículo sem bateria de tração; kg) |  |  |  |
| 6 | `BatteryKWh` | REAL | — | N | Energia da bateria de tração (kWh) |  |  |  |
| 7 | `FactorGlider` | REAL | — | N | Fator de fim de vida do glider (kg CO₂e/kg) |  |  |  |
| 8 | `FactorBattery` | REAL | — | N | Fator de fim de vida da bateria (kg CO₂e/kWh) |  |  |  |
| 9 | `FactorVehicle` | REAL | — | N | Fator agregado por veículo da lista BR23, quando o método é AGGREGATE_VEHICLE |  |  |  |
| 10 | `GHGEoL` | REAL | — | S | Emissão de fim de vida (kg CO₂e) |  |  |  |
| 11 | `BatteryEoLShare` | REAL | — | N | Parcela do fim de vida da última bateria de tração que fica com o veículo: 1 − f(1 − u) (só com BATT_METHOD = BatteryLife) |  |  | +0.17 |
| 12 | `SecondLifeCreditKg` | REAL | — | N | Crédito da segunda vida da bateria: −f(1 − u) × produção da bateria (negativo; só com BatteryLife) | kg CO₂e |  | +0.17 |

### C17_CycleStatistics

 · desde 0.13 · chave primária: **RunID + IDCase + IDTN + IDTC + Run**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **RunID** (D09_Run) | TEXT | PK · FK | S | Rodada |  |  |  |
| 2 | `IDA` (D07_AnalysisVehicle) | INTEGER | FK | S | Análise |  |  |  |
| 3 | **IDCase** (D07_AnalysisVehicle) | INTEGER | PK · FK | S | Caso |  |  |  |
| 4 | **IDTN** (P39_TestNorm) | TEXT | PK · ref | S | Norma |  |  |  |
| 5 | **IDTC** (P37_TestCycle) | TEXT | PK · ref | S | Ciclo; vazio = norma agregada |  |  |  |
| 6 | **Run** | TEXT | PK | S | EID ou PD |  | 'EID', 'PD' |  |
| 7 | `DistanceKm` | REAL | — | N | Distância | km |  |  |
| 8 | `TotalTimeS` | REAL | — | N | Tempo total | s |  |  |
| 9 | `IdleTimeS` | REAL | — | N | Tempo parado | s |  |  |
| 10 | `AvgSpeedKmh` | REAL | — | N | Velocidade média, com as paradas | km/h |  |  |
| 11 | `AvgDrivingSpeedKmh` | REAL | — | N | Velocidade média em movimento | km/h |  |  |
| 12 | `MaxSpeedKmh` | REAL | — | N | Velocidade máxima | km/h |  |  |
| 13 | `AvgAccelMs2` | REAL | — | N | Aceleração média (soma das acelerações ÷ tempo total) | m/s² |  |  |
| 14 | `MaxAccelMs2` | REAL | — | N | Aceleração máxima | m/s² |  |  |
| 15 | `AvgDecelMs2` | REAL | — | N | Desaceleração média | m/s² |  |  |
| 16 | `MaxDecelMs2` | REAL | — | N | Desaceleração máxima | m/s² |  |  |

### C18_TractiveEnergy

 · desde 0.13 · chave primária: **RunID + IDCase + IDTN + IDTC + Run**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **RunID** (D09_Run) | TEXT | PK · FK | S | Identificador da execução (UUID) |  |  |  |
| 2 | `IDA` (D07_AnalysisVehicle) | INTEGER | FK | S | Análise |  |  |  |
| 3 | **IDCase** (D07_AnalysisVehicle) | INTEGER | PK · FK | S | Ordem do caso, de 1 a 7 |  |  |  |
| 4 | **IDTN** (P39_TestNorm) | TEXT | PK · ref | S | Norma: NBR, EPA, NEDC ou WLTC (`P30` `X31` escolhe a ativa) |  |  |  |
| 5 | **IDTC** (P37_TestCycle) | TEXT | PK · ref | S | Código do ciclo: NBR6601, NBR7024, FTP75, HWFET, NEDC, WLTC3B |  |  |  |
| 6 | **Run** | TEXT | PK | S | EID ou PD |  | 'EID', 'PD' |  |
| 7 | `KineticTotal` | REAL | — | N | Energia cinética liberada nas desacelerações, por km (M3 linha 31) | MJ/km |  |  |
| 8 | `KineticToRB` | REAL | — | N | Parte disponível para a frenagem regenerativa (linha 32) | MJ/km |  |  |
| 9 | `KineticToForces` | REAL | — | N | Parte absorvida pelas forças resistivas (linha 33) | MJ/km |  |  |
| 10 | `ERegen` | REAL | — | N | Energia recuperada pela frenagem regenerativa (linha 34; negativa) | MJ/km |  |  |
| 11 | `EEngine5F` | REAL | — | N | Energia no motor pelas cinco forças, sem descontar a cinética (linha 35) | MJ/km |  |  |
| 12 | `EAero` | REAL | — | N | Parcela da força aerodinâmica (linha 36) | MJ/km |  |  |
| 13 | `ERolling` | REAL | — | N | Parcela do rolamento (linha 37) | MJ/km |  |  |
| 14 | `EInertia` | REAL | — | N | Parcela da inércia (linha 38) | MJ/km |  |  |
| 15 | `EGrade` | REAL | — | N | Parcela da rampa (linha 39) | MJ/km |  |  |
| 16 | `ETransmission` | REAL | — | N | Perda na transmissão (linha 40) | MJ/km |  |  |
| 17 | `ENetRequired` | REAL | — | N | Energia líquida exigida no eixo (linha 41) | MJ/km |  |  |

### C19_EnergyIntensity

 · desde 0.13 · chave primária: **RunID + IDCase + IDTN + Run**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **RunID** (D09_Run) | TEXT | PK · FK | S | Identificador da execução (UUID) |  |  |  |
| 2 | `IDA` (D07_AnalysisVehicle) | INTEGER | FK | S | Análise |  |  |  |
| 3 | **IDCase** (D07_AnalysisVehicle) | INTEGER | PK · FK | S | Ordem do caso, de 1 a 7 |  |  |  |
| 4 | **IDTN** (P39_TestNorm) | TEXT | PK · ref | S | Norma: NBR, EPA, NEDC ou WLTC (`P30` `X31` escolhe a ativa) |  |  |  |
| 5 | **Run** | TEXT | PK | S | EID ou PD |  | 'EID', 'PD' |  |
| 6 | `OperatingMassKg` | REAL | — | S | Massa em operação usada: massa do veículo + massa adicional (forma `AM_METHOD`, §2.1) + leveza | kg |  |  |
| 7 | `EIWheel` | REAL | — | N | Intensidade energética no eixo, com frenagem regenerativa (M3 linha 25) | MJ/km |  |  |
| 8 | `EIWheelNoRB` | REAL | — | N | Idem, sem frenagem regenerativa (linha 30) | MJ/km |  |  |
| 9 | `EIFromForces` | REAL | — | N | Intensidade pela velocidade e aceleração médias (linha 26) | MJ/km |  |  |
| 10 | `MaxPowerKW` | REAL | — | N | Potência máxima no ciclo (linha 27); na rodada PD é a potência exigida | kW |  |  |
| 11 | `AvgPowerKW` | REAL | — | N | Potência média (linha 28) | kW |  |  |
| 12 | `AvgPowerFromForcesKW` | REAL | — | N | Potência média pelas médias (linha 29) | kW |  |  |
| 13 | `RBImpact` | REAL | — | N | Impacto da frenagem regenerativa sobre a eficiência, ƒrb (linha 45) |  |  |  |
| 14 | `PathEfficiency` | REAL | — | N | Eficiência do tanque ou da tomada à roda (M4 linha 60) |  |  |  |
| 15 | `EnergyTankMJkm` | REAL | — | N | Energia exigida do tanque (M4 linha 83) | MJ/km |  |  |
| 16 | `EnergyPlugMJkm` | REAL | — | N | Energia exigida da tomada (M4 linha 84) | MJ/km |  |  |
| 17 | `EnergyWeightedMJkm` | REAL | — | N | Energia ponderada pelo fator de utilização (M4 linha 87) | MJ/km |  |  |

### C20_PowerSizing

 · desde 0.13 · chave primária: **RunID + IDCase + Iteration**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **RunID** (D09_Run) | TEXT | PK · FK | S | Identificador da execução (UUID) |  |  |  |
| 2 | `IDA` (D07_AnalysisVehicle) | INTEGER | FK | S | Análise |  |  |  |
| 3 | **IDCase** (D07_AnalysisVehicle) | INTEGER | PK · FK | S | Ordem do caso, de 1 a 7 |  |  |  |
| 4 | **Iteration** | INTEGER | PK | S | Iteração da equalização (a maior é a final) |  | >= 0 |  |
| 5 | `IDTN` (P39_TestNorm) | TEXT | ref | S | Norma usada |  |  |  |
| 6 | `RequiredPowerKW` | REAL | — | N | Potência exigida: máxima da rodada PD (M4 linha 69) | kW |  |  |
| 7 | `ReferenceMarginFactor` | REAL | — | N | Folga do ICEV de referência: potência informada ÷ potência exigida dele na rampa; calculada a cada rodada (regra I66) |  |  |  |
| 8 | `ICEPowerKW` | REAL | — | N | Potência do motor a combustão (M4 linha 71) | kW |  |  |
| 9 | `EEPowerKW` | REAL | — | N | Potência do motor elétrico (linha 72) | kW |  |  |
| 10 | `GeneratorKW` | REAL | — | N | Potência do gerador (linha 74) | kW |  |  |
| 11 | `CombinedPowerKW` | REAL | — | N | Potência combinada pelos fatores de `P56` (regra da Fase A) | kW |  |  |
| 12 | `SizingOrigin` | TEXT | — | S | Calculated, ExcelReference ou Manufacturer |  | 'Calculated', 'ExcelReference', 'Manufacturer' |  |

### C21_BatterySizing

 · desde 0.13 · chave primária: **RunID + IDCase + Iteration**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **RunID** (D09_Run) | TEXT | PK · FK | S | Identificador da execução (UUID) |  |  |  |
| 2 | `IDA` (D07_AnalysisVehicle) | INTEGER | FK | S | Análise |  |  |  |
| 3 | **IDCase** (D07_AnalysisVehicle) | INTEGER | PK · FK | S | Ordem do caso, de 1 a 7 |  |  |  |
| 4 | **Iteration** | INTEGER | PK | S | Iteração da equalização (a maior é a final) |  | >= 0 |  |
| 5 | `BatteryRule` | TEXT | — | S | Range, Parameter ou None (de `P40`) |  | 'Range', 'Parameter', 'None' |  |
| 6 | `TargetRangeKm` | REAL | — | N | Autonomia elétrica alvo | km |  |  |
| 7 | `EnergyPlugMJkm` | REAL | — | N | Energia da tomada usada no dimensionamento | MJ/km |  |  |
| 8 | `UsableFactor` | REAL | — | N | Fator de capacidade utilizável |  |  |  |
| 9 | `BatteryKWh` | REAL | — | N | Energia da bateria (M4 linha 73) | kWh |  |  |
| 10 | `ResultRangeKm` | REAL | — | N | Autonomia resultante (M4 linha 76) | km |  |  |
| 11 | `IDB` | TEXT | — | N | Modelo de bateria associado (P19, D15 ou genérico de P58) |  |  |  |

### C22_EqualizationLog

 · desde 0.13 · chave primária: **RunID + IDCase + Iteration**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **RunID** (D09_Run) | TEXT | PK · FK | S | Identificador da execução (UUID) |  |  |  |
| 2 | `IDA` (D07_AnalysisVehicle) | INTEGER | FK | S | Análise |  |  |  |
| 3 | **IDCase** (D07_AnalysisVehicle) | INTEGER | PK · FK | S | Ordem do caso, de 1 a 7 |  |  |  |
| 4 | **Iteration** | INTEGER | PK | S | Iteração da equalização (a maior é a final) |  | >= 0 |  |
| 5 | `OperatingMassKg` | REAL | — | N | Massa em operação na iteração | kg |  |  |
| 6 | `ICEPowerKW` | REAL | — | N | Motor a combustão na iteração | kW |  |  |
| 7 | `EEPowerKW` | REAL | — | N | Motor elétrico na iteração | kW |  |  |
| 8 | `GeneratorKW` | REAL | — | N | Gerador na iteração | kW |  |  |
| 9 | `BatteryKWh` | REAL | — | N | Bateria na iteração | kWh |  |  |
| 10 | `MaxRelChange` | REAL | — | N | Maior variação relativa em relação à iteração anterior, entre massa, potências e bateria |  |  |  |
| 11 | `Status` | TEXT | — | S | Iterating, Converged ou NotConverged (regra I68) |  | 'Iterating', 'Converged', 'NotConverged' |  |
| 12 | `Tolerance` | REAL | — | N | Tolerância usada (decisão 3: 10⁻⁶ relativa, até 100 iterações) |  |  |  |

### C23_UtilityFactor

 · desde 0.14 · chave primária: **RunID**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **RunID** (D09_Run) | TEXT | PK · FK | S | Rodada |  |  |  |
| 2 | `IDA` (D06_Analysis) | INTEGER | ref | S | Análise |  |  |  |
| 3 | `Method` | TEXT | — | S | Calculated ou Entered (`UF_METHOD`) |  | 'Calculated', 'Entered' |  |
| 4 | `IDProfile` (P42_DailyDistanceCurve) | TEXT | ref | N | Perfil de distância diária usado |  |  |  |
| 5 | `ElectricRangeKm` | REAL | — | N | Autonomia elétrica dos plug-in usada (`X24`) | km |  |  |
| 6 | `AnnualKm` | REAL | — | S | Distância anual = vida em km ÷ vida em anos | km/ano |  |  |
| 7 | `DaysBelow` | REAL | — | N | Dias por ano com distância diária até a autonomia | dias |  |  |
| 8 | `AvgBelowKm` | REAL | — | N | Distância média nesses dias | km |  |  |
| 9 | `AvgAboveKm` | REAL | — | N | Distância média nos demais dias | km |  |  |
| 10 | `BRF` | REAL | — | N | Falha de recarga (`X29`) |  |  |  |
| 11 | `ElectricKmYear` | REAL | — | N | Distância anual em modo elétrico | km/ano |  |  |
| 12 | `FuelKmYear` | REAL | — | N | Distância anual a combustível | km/ano |  |  |
| 13 | `UFFullCharge` | REAL | — | N | Fator de utilização com recarga em todos os dias (sem BRF) |  |  |  |
| 14 | `UF` | REAL | — | S | Fator de utilização usado (PHEV e SPHEV) |  | 0 a 1 |  |

### C24_UsePhaseEnergy

 · desde 0.14 · chave primária: **RunID + IDCase + IDVF**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **RunID** (D09_Run) | TEXT | PK · FK | S | Rodada |  |  |  |
| 2 | `IDA` (D06_Analysis) | INTEGER | ref | S | Análise |  |  |  |
| 3 | **IDCase** (D07_AnalysisVehicle) | INTEGER | PK · ref | S | Caso |  |  |  |
| 4 | **IDVF** (P41_VehicleFuel) | TEXT | PK · ref | S | Cenário de combustível |  |  |  |
| 5 | `IsAnalysisFuel` | INTEGER | — | S | 1 no combustível da análise (`X19`) |  | 0, 1 |  |
| 6 | `EngineEfficiency` | REAL | — | N | Eficiência do motor a combustão no cenário (família do combustível) |  |  |  |
| 7 | `EnergyTankMJkm` | REAL | — | N | Energia exigida do tanque | MJ/km |  |  |
| 8 | `EnergyPlugMJkm` | REAL | — | N | Energia exigida da tomada | MJ/km |  |  |
| 9 | `UF` | REAL | — | N | Fator de utilização da motorização (0, UF ou 1) |  |  |  |
| 10 | `ElectricKmYear` | REAL | — | N | Distância anual em modo elétrico | km/ano |  |  |
| 11 | `FuelKmYear` | REAL | — | N | Distância anual a combustível | km/ano |  |  |
| 12 | `KmPerUnit` | REAL | — | N | Rendimento do combustível | km/u |  |  |
| 13 | `KmPerKWh` | REAL | — | N | Rendimento elétrico | km/kWh |  |  |
| 14 | `FuelUnitsYear` | REAL | — | N | Consumo anual de combustível | u/ano |  |  |
| 15 | `KWhYear` | REAL | — | N | Consumo anual de eletricidade | kWh/ano |  |  |
| 16 | `FuelAutonomyKm` | REAL | — | N | Autonomia com o tanque (o maior entre o tanque padrão e o necessário) | km |  |  |
| 17 | `TankForTargetL` | REAL | — | N | Volume do tanque para a autonomia recomendada | u |  |  |

### C25_UsePhaseGHG

 · desde 0.14 · chave primária: **RunID + IDCase + IDVF**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **RunID** (D09_Run) | TEXT | PK · FK | S | Identificador da execução (UUID) |  |  |  |
| 2 | `IDA` (D06_Analysis) | INTEGER | ref | S | Análise |  |  |  |
| 3 | **IDCase** (D07_AnalysisVehicle) | INTEGER | PK · ref | S | Ordem do caso, de 1 a 7 |  |  |  |
| 4 | **IDVF** (P41_VehicleFuel) | TEXT | PK · ref | S | Código: ELEC, E100, ETHA, GASA, GASC, B100, DSLA, DSLB, CBM, CNG, VMB |  |  |  |
| 5 | `FuelGPerUnit` | REAL | — | N | Fator do combustível por unidade | g CO₂e/u |  |  |
| 6 | `ElecGPerMJ` | REAL | — | N | Fator da eletricidade | g CO₂e/MJ |  |  |
| 7 | `FuelKgYear` | REAL | — | N | GEE anual do combustível | kg CO₂e/ano |  |  |
| 8 | `ElecKgYear` | REAL | — | N | GEE anual da eletricidade | kg CO₂e/ano |  |  |
| 9 | `UseKgYear` | REAL | — | N | GEE anual do uso | kg CO₂e/ano |  |  |
| 10 | `FuelGkm` | REAL | — | N | GEE do combustível por km rodado a combustível | g CO₂e/km |  |  |
| 11 | `ElecGkm` | REAL | — | N | GEE da eletricidade por km rodado em modo elétrico | g CO₂e/km |  |  |
| 12 | `UseGkm` | REAL | — | N | GEE do uso por km rodado | g CO₂e/km |  |  |

### C26_CradleToGrave

 · desde 0.14 · chave primária: **RunID + IDCase + IDVF**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **RunID** (D09_Run) | TEXT | PK · FK | S | Identificador da execução (UUID) |  |  |  |
| 2 | `IDA` (D06_Analysis) | INTEGER | ref | S | Análise |  |  |  |
| 3 | **IDCase** (D07_AnalysisVehicle) | INTEGER | PK · ref | S | Ordem do caso, de 1 a 7 |  |  |  |
| 4 | **IDVF** (P41_VehicleFuel) | TEXT | PK · ref | S | Código: ELEC, E100, ETHA, GASA, GASC, B100, DSLA, DSLB, CBM, CNG, VMB |  |  |  |
| 5 | `LifespanKm` | REAL | — | S | Vida do veículo | km |  |  |
| 6 | `LifespanYears` | REAL | — | S | Vida do veículo | anos |  |  |
| 7 | `ProductionKg` | REAL | — | N | Produção inicial (berço ao portão, `C35`) | kg CO₂e |  |  |
| 8 | `ReplacementsKg` | REAL | — | N | Reposições ao longo da vida (`C35`) | kg CO₂e |  |  |
| 9 | `EndOfLifeKg` | REAL | — | N | Fim de vida (`C35`) | kg CO₂e |  |  |
| 10 | `VehicleKg` | REAL | — | N | Vida do veículo sem a energia de uso | kg CO₂e |  |  |
| 11 | `UseKg` | REAL | — | N | Uso ao longo da vida | kg CO₂e |  |  |
| 12 | `TotalKg` | REAL | — | N | Berço ao túmulo | kg CO₂e |  |  |
| 13 | `VehicleGkm` | REAL | — | N | Veículo por km | g CO₂e/km |  |  |
| 14 | `UseGkm` | REAL | — | N | Uso por km | g CO₂e/km |  |  |
| 15 | `TotalGkm` | REAL | — | N | Berço ao túmulo por km | g CO₂e/km |  |  |
| 16 | `CorrectiveKg` | REAL | — | N | Emissões da manutenção corretiva na vida (`CM_EMISSIONS` ligada; 0 = como o i3ET); já somadas em `VehicleKg` e `TotalKg`. Também gravadas em `C35` (etapa LIFETIME_REPLACEMENTS, sub-etapa CORRECTIVE) e distribuídas ano a ano em `C27` | kg CO₂e |  | +0.16 |
| 17 | `SecondLifeCreditKg` | REAL | — | N | Crédito da segunda vida da bateria de tração, no último ano (negativo; 0 no método da planilha). EndOfLifeKg não o inclui; VehicleKg e TotalKg incluem | kg CO₂e |  | +0.17 |

### C27_CumulativeGHG

 · desde 0.14 · chave primária: **RunID + IDCase + IDVF + Year**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **RunID** (D09_Run) | TEXT | PK · FK | S | Identificador da execução (UUID) |  |  |  |
| 2 | `IDA` (D06_Analysis) | INTEGER | ref | S | Análise |  |  |  |
| 3 | **IDCase** (D07_AnalysisVehicle) | INTEGER | PK · ref | S | Ordem do caso, de 1 a 7 |  |  |  |
| 4 | **IDVF** (P41_VehicleFuel) | TEXT | PK · ref | S | Código: ELEC, E100, ETHA, GASA, GASC, B100, DSLA, DSLB, CBM, CNG, VMB |  |  |  |
| 5 | **Year** | INTEGER | PK | S | Ano da vida (0 = produção) |  | >= 0 |  |
| 6 | `Km` | REAL | — | S | Quilometragem acumulada no fim do ano | km |  |  |
| 7 | `CumulativeKg` | REAL | — | S | GEE acumulado até o fim do ano | kg CO₂e |  |  |

### C28_LightweightingEffect

 · desde 0.15 · chave primária: **RunID + IDCase + IDM**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **RunID** (D09_Run) | TEXT | PK · FK | S | Rodada |  |  |  |
| 2 | `IDA` (D06_Analysis) | INTEGER | ref | S | Análise |  |  |  |
| 3 | **IDCase** (D07_AnalysisVehicle) | INTEGER | PK · ref | S | Caso |  |  |  |
| 4 | **IDM** (P09_Material) | TEXT | PK · ref | S | Material |  |  |  |
| 5 | `OriginalKg` | REAL | — | S | Massa em carroceria e chassi sem a redução (M5 P:U) | kg |  |  |
| 6 | `ReducedKg` | REAL | — | S | Massa com a redução (M5 X:AC) | kg |  |  |
| 7 | `EF` | REAL | — | N | Fator de emissão da lista da análise | kg CO₂e/kg |  |  |
| 8 | `OriginalGHGKg` | REAL | — | N | GEE do material sem a redução | kg CO₂e |  |  |
| 9 | `ReducedGHGKg` | REAL | — | N | GEE com a redução | kg CO₂e |  |  |
| 10 | `CostUSDkg` | REAL | — | N | Custo de matéria-prima | US$/kg |  |  |
| 11 | `OriginalCostUSD` | REAL | — | N | Custo sem a redução (M5 linha 5) | US$ |  |  |
| 12 | `ReducedCostUSD` | REAL | — | N | Custo com a redução | US$ |  |  |

### C29_VehiclePrice

 · desde 0.16 · chave primária: **RunID + IDCase + IDCG**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **RunID** (D09_Run) | TEXT | PK · FK | S | Rodada |  |  |  |
| 2 | `IDA` (D06_Analysis) | INTEGER | ref | S | Análise |  |  |  |
| 3 | **IDCase** (D07_AnalysisVehicle) | INTEGER | PK · ref | S | Caso |  |  |  |
| 4 | **IDCG** (P45_CostGroup) | TEXT | PK · ref | S | Grupo de custo (`P45`) |  |  |  |
| 5 | `Quantity` | REAL | — | S | Massa do grupo ou energia da bateria | kg ou kWh |  |  |
| 6 | `UnitCostUSD` | REAL | — | S | Custo unitário antes do fator Brasil/EUA | US$/kg ou US$/kWh |  |  |
| 7 | `PriceFactor` | REAL | — | S | Fator Brasil/EUA da categoria |  |  |  |
| 8 | `CostUSD` | REAL | — | S | Quantidade × custo unitário × fator | US$ |  |  |

### C30_CostCashFlow

 · desde 0.16 · chave primária: **RunID + IDCase + IDVF + Year**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **RunID** (D09_Run) | TEXT | PK · FK | S | Rodada |  |  |  |
| 2 | `IDA` (D06_Analysis) | INTEGER | ref | S | Análise |  |  |  |
| 3 | **IDCase** (D07_AnalysisVehicle) | INTEGER | PK · ref | S | Caso |  |  |  |
| 4 | **IDVF** (P41_VehicleFuel) | TEXT | PK · ref | S | Cenário de combustível (`P41`) |  |  |  |
| 5 | **Year** | INTEGER | PK | S | Ano, de 0 à vida em anos |  |  |  |
| 6 | `Km` | REAL | — | S | Distância rodada no ano | km |  |  |
| 7 | `ResidualUSD` | REAL | — | S | Valor residual do veículo no fim do ano | US$ |  |  |
| 8 | `PurchaseUSD` | REAL | — | S | Compra (ano 0, menos o subsídio) e destino final (último ano: descarte ou −valor residual na venda) | US$ |  |  |
| 9 | `LoanUSD` | REAL | — | S | Entrada (ano 0) e prestações (Tabela Price) | US$ |  |  |
| 10 | `FuelUSD` | REAL | — | S | Combustível líquido ou gasoso | US$ |  |  |
| 11 | `ElectricityUSD` | REAL | — | S | Eletricidade (mistura casa, empresa, eletroposto) | US$ |  |  |
| 12 | `InsuranceUSD` | REAL | — | S | Seguro e licença | US$ |  |  |
| 13 | `MaintenanceUSD` | REAL | — | S | Manutenção e reparo | US$ |  |  |
| 14 | `TaxesUSD` | REAL | — | S | Impostos e taxas | US$ |  |  |
| 15 | `ChargersUSD` | REAL | — | S | Carregadores (ano 0) e troca de bateria de tração (ano da troca) | US$ |  |  |
| 16 | `CarbonUSD` | REAL | — | S | Carbono valorado do ano | US$ |  |  |
| 17 | `TotalUSD` | REAL | — | S | Soma das categorias do ano (o financiamento entra pela diferença em relação à compra à vista, como a planilha) | US$ |  |  |
| 18 | `GHGKg` | REAL | — | S | Emissões valoradas no ano | kg CO₂e |  |  |

### C31_LifeCycleCost

 · desde 0.16 · chave primária: **RunID + IDCase + IDVF**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **RunID** (D09_Run) | TEXT | PK · FK | S | Rodada |  |  |  |
| 2 | `IDA` (D06_Analysis) | INTEGER | ref | S | Análise |  |  |  |
| 3 | **IDCase** (D07_AnalysisVehicle) | INTEGER | PK · ref | S | Caso |  |  |  |
| 4 | **IDVF** (P41_VehicleFuel) | TEXT | PK · ref | S | Cenário de combustível (`P41`) |  |  |  |
| 5 | `IsAnalysisFuel` | INTEGER | — | S | 1 = combustível da análise |  | 0, 1 |  |
| 6 | `Years` | INTEGER | — | S | Horizonte (vida em anos) | ano |  |  |
| 7 | `PriceUSD` | REAL | — | S | Preço do veículo (soma de `C29`) | US$ |  |  |
| 8 | `PVKm` | REAL | — | S | Valor presente dos km anuais (denominador do custo por km) | km |  |  |
| 9 | `PurchasePV` | REAL | — | S | VP da compra e do destino final | US$ |  |  |
| 10 | `LoanPV` | REAL | — | S | Custo do financiamento: VP(prestações) + entrada − preço | US$ |  |  |
| 11 | `EnergyPV` | REAL | — | S | VP do combustível e da eletricidade | US$ |  |  |
| 12 | `InsurancePV` | REAL | — | S | VP do seguro e licença | US$ |  |  |
| 13 | `MaintenancePV` | REAL | — | S | VP da manutenção e reparo | US$ |  |  |
| 14 | `TaxesPV` | REAL | — | S | VP dos impostos e taxas | US$ |  |  |
| 15 | `ChargersPV` | REAL | — | S | VP dos carregadores e da troca de bateria | US$ |  |  |
| 16 | `CarbonPV` | REAL | — | S | VP do carbono valorado | US$ |  |  |
| 17 | `LCCUSD` | REAL | — | S | Custo de ciclo de vida por veículo (soma dos VP) | US$ |  |  |
| 18 | `LCCUSDkm` | REAL | — | S | Custo nivelado por km (`LCCUSD` ÷ `PVKm`) | US$/km |  |  |
| 19 | `GHGgkm` | REAL | — | S | Emissões do berço ao túmulo por km usadas no abatimento | g CO₂e/km |  |  |
| 20 | `BaseIDCase` | INTEGER | — | N | Caso comparador padrão (ICEV da mesma categoria, mesmo combustível) |  |  |  |
| 21 | `AbatementUSDt` | REAL | — | N | Custo de abatimento sem a parcela de carbono | US$/t CO₂e |  |  |
| 22 | `AbatementCarbonUSDt` | REAL | — | N | Custo de abatimento com a parcela de carbono (definição da planilha) | US$/t CO₂e |  |  |
| 23 | `AbatementFlag` | TEXT | — | N | Base, EmitsMore, DoubleGain, Unstable ou Ok (seção 2, item 4) |  |  |  |

### C34_MassValidation

Validação de massa contra o fabricante (T38) · desde 0.11 · chave primária: **RunID + IDCase**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **RunID** (D09_Run) | TEXT | PK · FK | S | Identificador da execução (UUID) |  |  |  |
| 2 | `IDA` (D07_AnalysisVehicle) | INTEGER | FK | S | Análise |  |  |  |
| 3 | **IDCase** (D07_AnalysisVehicle) | INTEGER | PK · FK | S | Ordem do caso, de 1 a 7 |  |  |  |
| 4 | `IDV` (D01_Vehicle) | INTEGER | ref | S | Veículo |  |  |  |
| 5 | `IDEA` (D02_EvaluationAlternative) | INTEGER | ref | S | Alternativa de avaliação |  |  |  |
| 6 | `MassBasis` | TEXT | — | N | Declared quando há massa declarada pelo fabricante; Estimated quando não há |  |  |  |
| 7 | `DeclaredMassKg` | REAL | — | N | Massa declarada do caso, kg (B1, T38). Nulo: sem declarada. Coluna da 0.11 |  |  |  |
| 8 | `CalculatedMassKg` | REAL | — | S | Massa estimada pelo M1 (kg) |  |  |  |
| 9 | `DiffKg` | REAL | — | N | Diferença declarada − estimada (kg) |  |  |  |
| 10 | `DiffPct` | REAL | — | N | Diferença relativa à massa declarada |  |  |  |
| 11 | `AdjustmentKg` | REAL | — | S | Ajuste aplicado (automático ou manual, com sinal; kg) |  |  |  |
| 12 | `ResidualKg` | REAL | — | N | Diferença que resta depois do ajuste (kg) |  |  |  |
| 13 | `DeclaredSource` | TEXT | — | N | Origem da massa declarada. Coluna da 0.11 |  |  |  |
| 14 | `BodyShare` | REAL | — | N | s usado |  |  |  |
| 15 | `BodyShareEstimated` | REAL | — | N | Parcela s da carroceria no ajuste, pelas massas estimadas (0 a 1) |  |  |  |
| 16 | `BodyShareReference` | REAL | — | N | s do GREET para a receita, `P63`; só referência, nulo se a receita não está em `P63` |  |  |  |
| 17 | `BodyChassisMassBefore` | REAL | — | N | Massa de carroceria + chassi antes do ajuste (kg) |  |  |  |
| 18 | `BodyChassisMassAfter` | REAL | — | N | Massa de carroceria + chassi depois do ajuste (kg) |  |  |  |

### C35_VehicleLifeStage

Vida do veículo por estágio (T18) · desde 0.11 · chave primária: **RunID + IDCase + Stage + SubStage**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **RunID** (D09_Run) | TEXT | PK · FK | S | Identificador da execução (UUID) |  |  |  |
| 2 | `IDA` (D07_AnalysisVehicle) | INTEGER | FK | S | Análise |  |  |  |
| 3 | **IDCase** (D07_AnalysisVehicle) | INTEGER | PK · FK | S | Ordem do caso, de 1 a 7 |  |  |  |
| 4 | `IDV` (D01_Vehicle) | INTEGER | ref | S | Veículo |  |  |  |
| 5 | **Stage** | TEXT | PK | S | `INITIAL_PRODUCTION`, `LIFETIME_REPLACEMENTS`, `END_OF_LIFE` |  | 'INITIAL_PRODUCTION', 'LIFETIME_REPLACEMENTS', 'END_OF_LIFE' |  |
| 6 | **SubStage** | TEXT | PK | S | Subestágio dentro do estágio (vazio quando não há) |  |  |  |
| 7 | `GHGkg` | REAL | — | S | Emissão do estágio (kg CO₂e) |  |  |  |
| 8 | `SourceCell` | TEXT | — | N | Célula de origem |  |  |  |
| 9 | `Method` | TEXT | — | N | `from_EF` (lê o `IDM 99` de `P11` na versão `IDEFV` do cenário — **padrão**), `process` (calcula por `P22` × `P25`) ou `fixed` (usa o valor agregado) |  |  |  |
| 10 | `Note` | TEXT | — | N | Observação do cálculo |  |  |  |

### C36_SensitivityPoint

 · desde 0.17 · chave primária: **BaseRunID + PointHash + IDCase + IDVF**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **BaseRunID** (D09_Run) | TEXT | PK · FK | S | Rodada base |  |  |  |
| 2 | **PointHash** | TEXT | PK | S | Impressão do ponto: SHA-256 (16 caracteres) da rodada base e das alterações |  |  |  |
| 3 | `IDA` (D06_Analysis) | INTEGER | ref | S | Análise da rodada base |  |  |  |
| 4 | `Changes` | TEXT | — | S | Alterações do ponto, em JSON: lista de [IDCP, valor]; vazia no ponto base |  |  |  |
| 5 | **IDCase** (D07_AnalysisVehicle) | INTEGER | PK · ref | S | Caso da EC |  |  |  |
| 6 | **IDVF** (P41_VehicleFuel) | TEXT | PK · ref | S | Combustível |  |  |  |
| 7 | `GHGgkm` | REAL | — | N | GEE do berço ao túmulo (C26.TotalGkm) | g CO₂e/km |  |  |
| 8 | `CradleToGateKg` | REAL | — | N | GEE do berço ao portão (C26.ProductionKg) | kg CO₂e |  |  |
| 9 | `MassKg` | REAL | — | N | Massa do veículo (soma de C10.FinalMassKg) | kg |  |  |
| 10 | `LCCUSDkm` | REAL | — | N | Custo nivelado (C31.LCCUSDkm) | US$/km |  |  |
| 11 | `AbatementUSDt` | REAL | — | N | Custo de abatimento em relação ao caso de comparação (C31) | US$/t CO₂e |  |  |

## Tabelas de resultado (R)

### R45_PowertrainSummary

Resultado da rodada por caso e indicador · desde 0.10 · chave primária: **RunID + CaseKey + IDInd**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **RunID** (D09_Run) | TEXT | PK · FK | S | Rodada |  |  |  |
| 2 | **CaseKey** | TEXT | PK | S | Caso, como congelado na rodada |  |  |  |
| 3 | `IDVPT` (P12_Powertrain) | TEXT | FK | S | Motorização do caso |  |  |  |
| 4 | **IDInd** (P51_OutputIndicator) | TEXT | PK · FK | S | Indicador |  |  |  |
| 5 | `Value` | REAL | — | N | Valor numérico |  |  |  |
| 6 | `ValueText` | TEXT | — | N | Valor textual |  |  |  |
| 7 | `ValueOrigin` | TEXT | — | S | Selo de origem: `Calculated`, `ExcelReference` ou `Preview` |  | 'Calculated', 'ExcelReference', 'Preview' |  |

## Tabelas de metadados (M)

### M00_BaseInfo

Identificação da base de referência (versão do esquema, hash, origem) · desde 0.9 · chave primária: **Key**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **Key** | TEXT | PK | S | Chave da informação (SchemaVersion, ParamBaseHash, SourceWorkbook, BuiltAt…) |  |  |  |
| 2 | `Value` | TEXT | — | N | Valor da informação |  |  |  |

### M01_RunMetadata

Metadados de cada execução do cálculo · desde 0.9 · chave primária: **RunID**

Sua chave é usada em: D09_Run, M02_ValidationLog.

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **RunID** | TEXT | PK | S | Identificador da execução (UUID) |  |  |  |
| 2 | `RunTimestamp` | TEXT | — | S | Data e hora ISO 8601 |  |  |  |
| 3 | `CalculatorVersion` | TEXT | — | S | Versão da calculadora |  |  |  |
| 4 | `ParamBaseHash` | TEXT | — | S | SHA-256 da base de parâmetros |  |  |  |
| 5 | `ProjectName` | TEXT | — | N | Nome do projeto do usuário |  |  |  |
| 6 | `ValidationStatus` | TEXT | — | S | `OK` ou `FALHA`, com a lista de invariantes violados |  |  |  |

### M02_ValidationLog

Registro das verificações de cada execução · desde 0.9 · chave primária: **—**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | `RunID` (M01_RunMetadata) | TEXT | FK | S | Identificador da execução (UUID) |  |  |  |
| 2 | `Severity` | TEXT | — | S | Gravidade: INFO, AVISO ou ERRO |  | 'INFO', 'AVISO', 'ERRO' |  |
| 3 | `RuleID` | TEXT | — | S | Regra de integridade verificada (I1, I2, …) |  |  |  |
| 4 | `Message` | TEXT | — | S | Mensagem da verificação |  |  |  |
| 5 | `Context` | TEXT | — | N | Contexto (tabela, chave) |  |  |  |

### M03_Project

Identidade do projeto (uma linha) · desde 0.10 · chave primária: **ProjectID**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **ProjectID** | TEXT | PK | S | `PRJ-` mais oito caracteres. O alfabeto exclui `0`, `O`, `1` e `I`, que se confundem |  |  |  |
| 2 | `ProjectName` | TEXT | — | S | Nome dado pelo usuário |  |  |  |
| 3 | `Domain` | TEXT | — | S | `LV` |  | 'LV' |  |
| 4 | `OwnerLabel` | TEXT | — | N | Rótulo de quem criou. Não é credencial |  |  |  |
| 5 | `CreatedAt` | TEXT | — | S | Data e hora ISO 8601 |  |  |  |
| 6 | `CopiedFromProjectID` | TEXT | — | N | Projeto de origem, quando criado por *Save as* |  |  |  |
| 7 | `SchemaVersion` | TEXT | — | S | Versão do esquema (`0.10`) |  |  |  |
| 8 | `IsExample` | INTEGER | — | S | 1 para projeto de exemplo, aberto em leitura |  | 0, 1 |  |

## Contas (arquivo separado, fora do Git)

### Account

Contas locais e papéis Master/User (arquivo de contas, fora do Git) · desde 0.12 · chave primária: **Email**

| # | Coluna | Tipo | Chave | Obr. | Descrição | Un. | Domínio | Desde |
|---|---|---|---|---|---|---|---|---|
| 1 | **Email** | TEXT | PK | S | E-mail da conta (identificador, normalizado em minúsculas) |  |  |  |
| 2 | `PasswordHash` | TEXT | — | S | Hash da senha (PBKDF2-SHA256) |  |  |  |
| 3 | `Salt` | TEXT | — | S | Sal aleatório do hash |  |  |  |
| 4 | `Iterations` | INTEGER | — | S | Número de iterações do PBKDF2 (200.000) |  |  |  |
| 5 | `Role` | TEXT | — | S | Papel: Master ou User |  | 'Master', 'User' |  |
| 6 | `Failures` | INTEGER | — | S | Tentativas de senha erradas seguidas |  |  |  |
| 7 | `LockedUntil` | REAL | — | S | Instante até o qual a conta fica bloqueada (5 falhas → 300 s) |  |  |  |
| 8 | `CreatedAt` | REAL | — | S | Instante de criação da conta (época Unix) |  |  |  |

## Observações

- `IDEFV` vem de `P10_EFVersion` (listas da base) ou de `D04_UserEFVersion` (listas do usuário); `IDBMd`, de `P19_BatteryModel` ou de `P58_GenericBatteryModel`.
- `IDMS` tem dois sentidos sem ligação entre si: cenário de manutenção (`D10_MaintenanceScenario`) e linha de licenciamento (`P47_MarketSales`).
- `CaseKey`, `Route`, `Seq` e `ReviewDate` repetem nomes entre tabelas sem formar vínculo de chave.
- `M00_BaseInfo` é criada pelo carregador da base (`tools/make_db.py`); `Account` fica no arquivo de contas local (`local_accounts.sqlite`), fora do Git.
- `M02_ValidationLog` não tem chave primária declarada: é um registro sequencial por execução.
