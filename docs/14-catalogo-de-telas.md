# Catálogo de telas do aplicativo i3ET Calculator

**Gerado por** `tools/doc_screens/` · **código** b6846ed 2026-12-08 · **data** 2026-12-08 · **telas em uso:** 46 · **referência de interface:** Interfaces Revisadas para o i3ET_T01-T46_20261116

Este catálogo documenta as telas **como estão no aplicativo**, uma ficha por tela, e compara cada uma com a tela revisada que é a especificação-alvo desde 16/11/2026. Ele substitui, para as telas em uso, a descrição das sete telas da 0.9.0 no §4 de `docs/04` e completa as descrições por fase (`docs/06` §8 e as especificações do B1 e do B2), que registram como cada tela foi especificada, e não como ficou.

## Como foi feito e como manter

- **Capturas do aplicativo:** o código do repositório rodou com a base de referência mais as tabelas do B2 (`tools/load_b2.py`), uma conta Master e o projeto de exemplo “Excel Model LCA_LV_i3ET_20261119”, que é somente leitura; por isso os controles de edição aparecem desabilitados e as telas mostram o aviso de cópia editável. Largura 1440 px.
- **Capturas dos protótipos:** os arquivos HTML do pacote Interfaces Revisadas, abertos no navegador na mesma largura.
- **Blocos e controles:** lidos do código de cada tela (seções, abas, campos, botões e atalhos, na ordem do arquivo). Os rótulos ficam em inglês, como na interface; o glossário (`docs/glossario.md`) traz a tradução.
- **Tabelas lidas:** registradas durante a navegação, pelo rastro das consultas ao banco. **Tabelas gravadas:** lidas do código da tela e das funções de `core/` e `ui/` que ela chama. `M03_Project` e `D22_FormatSetting` são lidas por todas as telas (cabeçalho do projeto e formato dos números) e não se repetem nas fichas. A composição de cada tabela está em `docs/13-inventario-de-tabelas.md`.
- **Comparação com o protótipo:** redigida a partir das duas capturas, dos títulos e botões de cada protótipo e das decisões registradas. “Ainda não no aplicativo” não quer dizer descartado: pela regra de 18/11, descartar algo do protótipo depende da aprovação do autor; adiar é decisão do Claude.
- **Para atualizar:** `tools/doc_screens/README.md` explica a sequência (`pages_ast.py` e `writes.py` leem o código; `tour.py` percorre o aplicativo com o rastro de SQL ligado; `reads.py` cruza o rastro com as telas; `proto.py` captura os protótipos; `fichas.py` guarda o texto redigido de cada ficha; `build_catalog.py` monta este arquivo). A cada versão publicada (§8.1 de `docs/04`), refazer as capturas e revisar em `fichas.py` as fichas das telas alteradas.

## Mapa de navegação

| Menu | Tela | Arquivo | Protótipo | Situação |
|---|---|---|---|---|
| Home | [T01 · Home](#t01) | `pages/T01_Home.py` | T01 · Home | Segue o protótipo com acréscimos |
| Home | [T02 · Vehicle picker](#t02) | `pages/T02_Vehicle_picker.py` | Vehicle picker | Simplificada em relação ao protótipo |
| Home | [T03 · Project Configuration](#t03) | `pages/T03_Project_configuration.py` | Analysis setup | Segue o protótipo com acréscimos |
| Analysis Parameters Setup | [T04 · Selected Parameters](#t04) | `pages/T04_Selected_parameters.py` | Parameters | Segue o protótipo com acréscimos |
| Analysis Parameters Setup | [T10 · Vehicle parameters](#t10) | `pages/3_Vehicle_parameters.py` | Vehicle parameters | Tela da 0.9.0 mantida |
| Analysis Parameters Setup | [T11 · Default parameters](#t11) | `pages/T11_Default_parameters.py` | Default parameters | Simplificada em relação ao protótipo |
| Analysis Parameters Setup | [T16 · Maintenance](#t16) | `pages/T16_Maintenance.py` | T16 — Maintenance | Simplificada em relação ao protótipo |
| Analysis Parameters Setup | [T17 · End of life](#t17) | `pages/T17_End_of_life.py` | T17 — End of life | Simplificada em relação ao protótipo |
| Analysis Parameters Setup | [T38 · Mass validation](#t38) | `pages/T38_Mass_validation.py` | T38 · Mass validation | Segue o protótipo com acréscimos |
| Analysis Parameters Setup | [T28 · Daily distance & utility factor](#t28) | `pages/T28_Daily_distance_utility_factor.py` | T28 — Daily distance and utility factor | Segue o protótipo com acréscimos |
| Analysis Parameters Setup | [T32 · Lightweighting](#t32) | `pages/T32_Lightweighting.py` | T32 — Lightweighting | Segue o protótipo com acréscimos |
| Analysis Parameters Setup | [T34 · Life-cycle cost parameters](#t34) | `pages/T34_Life_cycle_cost_parameters.py` | T34 — Cost parameters | Segue o protótipo com acréscimos |
| Analysis Parameters Setup | [T41 · Validate and Freeze Inputs](#t41) | `pages/T41_Validate_and_freeze.py` | T41 · Validate and freeze inputs | Segue o protótipo com acréscimos |
| Results | [T05 · Dashboard](#t05) | `pages/T05_Dashboard.py` | Results dashboard | Simplificada em relação ao protótipo |
| Results | [T06 · Multiple Projects](#t06) | `pages/T06_Multiple_projects.py` | Runs comparison | Simplificada em relação ao protótipo |
| Results | [T18 · Vehicle life](#t18) | `pages/T18_Vehicle_life.py` | T18 — Vehicle life results | Segue o protótipo com acréscimos |
| Results | [T22 · Energy results](#t22) | `pages/T22_Energy_results.py` | T22 — Forces & energy consumption | Segue o protótipo com acréscimos |
| Results | [T23 · Power sizing](#t23) | `pages/T23_Power_sizing.py` | T23 — Power sizing | Segue o protótipo com acréscimos |
| Results | [T24 · Battery sizing](#t24) | `pages/T24_Battery_sizing.py` | T24 — Battery sizing | Simplificada em relação ao protótipo |
| Results | [T25 · Equalization](#t25) | `pages/T25_Equalization.py` | T25 — Equalization | Segue o protótipo com acréscimos |
| Results | [T44 · Autonomy sweep](#t44) | `pages/T44_Autonomy_sweep.py` | T44 · Autonomy sweep | Simplificada em relação ao protótipo |
| Results | [T31 · Use phase & life cycle](#t31) | `pages/T31_Use_phase_life_cycle.py` | T31 — Use phase and life cycle | Segue o protótipo com acréscimos |
| Results | [T35 · Life-cycle cost](#t35) | `pages/T35_Life_cycle_cost.py` | T35 — Life-cycle cost | Segue o protótipo com acréscimos |
| Results | [T45 · Abatement cost](#t45) | `pages/T45_Abatement_cost.py` | T45 · Abatement cost | Segue o protótipo com acréscimos |
| Results | [T36 · Sensitivity](#t36) | `pages/T36_Sensitivity.py` | T36 — Sensitivity | Segue o protótipo com acréscimos |
| Auxiliary Data | [T09 · Market Vehicles](#t09) | `pages/2_Vehicles.py` | Vehicle register | Tela da 0.9.0 mantida |
| Auxiliary Data | [T12 · Subsystems](#t12) | `pages/T12_Subsystems.py` | Systems and subsystems | Simplificada em relação ao protótipo |
| Auxiliary Data | [T13 · Mass parameters](#t13) | `pages/T13_Mass_parameters.py` | Mass estimation | Segue o protótipo com acréscimos |
| Auxiliary Data | [T14 · Materials and recipes](#t14) | `pages/T14_Materials_recipes.py` | Materials and recipes | Segue o protótipo com acréscimos |
| Auxiliary Data | [T15 · Emission factors](#t15) | `pages/T15_Emission_factors.py` | T15 — Emission factors | Segue o protótipo com acréscimos |
| Auxiliary Data | [T46 · Battery and assembly](#t46) | `pages/T46_Battery_assembly.py` | T46 · Battery and assembly | Segue o protótipo com acréscimos |
| Auxiliary Data | [T48 · Parameter review](#t48) | `pages/T48_Parameter_review.py` | — | Nova, sem protótipo |
| Auxiliary Data | [T39 · PBEV INMETRO import](#t39) | `pages/T39_PBEV_import.py` | T39 · PBEV import | Segue o protótipo com acréscimos |
| Auxiliary Data | [T40 · FENABRAVE import](#t40) | `pages/T40_FENABRAVE_import.py` | T40 · FENABRAVE import | Segue o protótipo com acréscimos |
| Auxiliary Data | [T42 · Concept vehicles and weighted references](#t42) | `pages/T42_Weighted_references.py` | T42 · Weighted references | Segue o protótipo com acréscimos |
| Auxiliary Data | [T19 · Test cycles](#t19) | `pages/T19_Test_cycles.py` | T19 — Test cycles | Simplificada em relação ao protótipo |
| Auxiliary Data | [T20 · Performance parameters](#t20) | `pages/T20_Performance_parameters.py` | T20 — Performance parameters | Segue o protótipo com acréscimos |
| Auxiliary Data | [T21 · Powertrain architecture](#t21) | `pages/T21_Powertrain_architecture.py` | T21 — Powertrain architecture | Segue o protótipo com acréscimos |
| Auxiliary Data | [T26 · Fuels and blends](#t26) | `pages/T26_Fuels_blends.py` | T26 — Fuels and blends | Segue o protótipo com acréscimos |
| Auxiliary Data | [T27 · Fuel emission factors](#t27) | `pages/T27_Fuel_emission_factors.py` | T27 — Fuel emission factors | Simplificada em relação ao protótipo |
| Auxiliary Data | [T29 · Load point shifting](#t29) | `pages/T29_Load_point_shifting.py` | T29 — LPS and BSFC | Segue o protótipo com acréscimos |
| Auxiliary Data | [T30 · Battery degradation](#t30) | `pages/T30_Battery_degradation.py` | T30 — Battery degradation | Segue o protótipo com acréscimos |
| Auxiliary Data | [T33 · Lightweight materials](#t33) | `pages/T33_Lightweight_materials.py` | T33 — Lightweight materials | Segue o protótipo com acréscimos |
| Help and export | [T07 · Equations & glossary](#t07) | `pages/T07_Equations_and_glossary.py` | Equations and glossary | Simplificada em relação ao protótipo |
| Help and export | [T08 · Export](#t08) | `pages/T08_Export.py` | Export | Segue o protótipo com acréscimos |
| Help and export | [T47 · Display format](#t47) | `pages/T47_Display_format.py` | — | Nova, sem protótipo |

Resumo: 30 seguem o protótipo com acréscimos; 12 estão simplificadas em relação ao protótipo; 2 são telas da 0.9.0 mantidas; 2 são novas, sem protótipo. T09 e T10 ainda executam as páginas da 0.9.0 (`pages/2_Vehicles.py` e `pages/3_Vehicle_parameters.py`). T39, T40 e T42 só mostram conteúdo para quem entrou com conta Master.

## Telas do plano que ainda não existem

Previstas no quadro do Monday e no pacote Interfaces Revisadas; entram com os blocos indicados.

| Telas | Bloco | Conteúdo |
|---|---|---|
| T37 | Etapas finais | Monte Carlo |
| T43 | Transversal | Biblioteca de relatórios |

## Fichas das telas

### Menu Home

#### T01

**T01 · Home** · menu Home · arquivo `pages/T01_Home.py` (252 linhas)

**Finalidade.** Ponto de partida: conta (Master ou User), projetos (criar, abrir, copiar, renomear, baixar, fechar), tipo de análise, base de referência e o diagrama “How i3ET works”, que leva às telas de cada bloco.

| Aplicativo (02/12/2026) | Protótipo revisado (16/11/2026) |
|---|---|
| ![T01 no aplicativo](interface/catalogo/aplicativo/T01.jpg) | ![T01 no protótipo](interface/catalogo/prototipo/T01.jpg) |

**Blocos e controles** (na ordem do código)

- **Project**
  - Botão: “Open selection”
  - Atalho → T06 · Multiple Projects
  - Download: “Download project”
  - Campo: “Rename selected project”
  - Botão: “Save name”
  - Campo: “Name for the copy”
  - Botão: “Save a copy”
  - Botão: “Close project”
  - Campo: “Name”
  - Opção: “Comparison mode”
  - Lista: “Copy from”
  - Botão: “Create project / Save as”
  - Lista: “Open a saved project”
  - Botão: “Open saved project”
  - Importação de arquivo: “…or open an existing project (.sqlite)”
  - Botão: “Open … (read-only)”
  - Lista: “Analysis”
  - Botão: “Open analysis”
- **Reference base**
  - Indicador: “Parameter hash”
  - Indicador: “Vehicles in the project”
  - Indicador: “Program version”
- **How i3ET works**

**Tabelas lidas:** D06_Analysis, M00_BaseInfo

**Tabelas gravadas:** M03_Project

**Comparação com o protótipo — segue o protótipo com acréscimos**

| | |
|---|---|
| No protótipo | Cabeçalho com logotipo; seleção de projetos; escolha do tipo de análise; diagrama “How i3ET works” com entradas, cálculos e saídas. |
| Acrescentado no aplicativo | Entrada por e-mail e senha com papéis Master e User e gestão de usuários (23/11, antecipada da Fase C); pasta fixa de projetos salvos (21/11); cópia, renomear e fechar projeto; quadro “Reference base” com hash, número de veículos e versão do programa. |
| Do protótipo, ainda não no aplicativo | Botão “Start local session” do protótipo (substituído pela conta local); a ilustração do modelo original fica para a camada visual do fim do projeto. |

**Referências:** docs/06 §8 (T01); EspecificacaoB2_…_20261123c §4d (contas); FaseB_Plano (21/11, pasta de projetos).

#### T02

**T02 · Vehicle picker** · menu Home · arquivo `pages/T02_Vehicle_picker.py` (43 linhas)

**Finalidade.** Catálogo dos 154 veículos de mercado (P26) com filtros de motorização, carroceria, porte e busca; escolhe o ICEV de referência (EC) ou os casos da comparação livre (FC) e devolve a escolha à T03.

| Aplicativo (02/12/2026) | Protótipo revisado (16/11/2026) |
|---|---|
| ![T02 no aplicativo](interface/catalogo/aplicativo/T02.jpg) | ![T02 no protótipo](interface/catalogo/prototipo/T02.jpg) |

**Blocos e controles** (na ordem do código)

  - Lista: “Powertrain”
  - Lista: “Body”
  - Lista: “Size”
  - Campo: “Search make or model”
  - Atalho → T03 · Project Configuration

**Tabelas lidas:** P26_MarketVehicle

**Tabelas gravadas:** nenhuma (somente consulta)

**Comparação com o protótipo — simplificada em relação ao protótipo**

| | |
|---|---|
| No protótipo | Catálogo de mercado com filtros e lista de escolhidos. |
| Acrescentado no aplicativo | Licenciamentos do ano de referência (FENABRAVE) no catálogo, com a fonte citada. |
| Do protótipo, ainda não no aplicativo | Atribuição de papel a cada veículo escolhido (“Assign vehicle”) dentro da própria tela; visão por categoria A0–A5 com o SELEÇÃO de cada uma. |

**Referências:** docs/06 §8 (T02); etapa-telas-t01-t05 (debate de 11/11).

#### T03

**T03 · Project Configuration** · menu Home · arquivo `pages/T03_Project_configuration.py` (200 linhas)

**Finalidade.** Configuração da análise: modo (EC ou FC), categoria e referência, combustível, norma, curva de distância, versões (fatores, massa, montagem), perfil de parâmetros, regra de potência combinada, receita por caso e fatores de uso combinado de HEV e PHEV.

| Aplicativo (02/12/2026) | Protótipo revisado (16/11/2026) |
|---|---|
| ![T03 no aplicativo](interface/catalogo/aplicativo/T03.jpg) | ![T03 no protótipo](interface/catalogo/prototipo/T03.jpg) |

**Blocos e controles** (na ordem do código)

- **New analysis**
  - Opção: “Mode”
  - Lista: “Category (EC)”
  - Lista: “Reference ICEV”
  - Campo: “Analysis name”
  - Lista: “Vehicles (FC)”
  - Opção: “Sizing of the equalized powertrains (EC)”
  - Lista: “Mass parameters”
  - Lista: “Assembly”
  - Lista: “Combined power rule”
  - Caixa: “SPHEV Eco”
  - Lista: “Fuel scenario”
  - Lista: “Test norm”
  - Lista: “Distance curve”
  - Lista: “Emission factors”
  - Caixa: “Lightweighting”
  - Botão: “Create analysis”
- **Cases**
- **Material recipe per case**
  - Lista: “Recipe”
- **Combined power factors**
  - Número: “kICE”
  - Número: “kEE”
  - Botão: “Save”
  - Botão: “Restore default”
  - Atalho → T04 · Selected Parameters
  - Atalho → T41 · Validate and Freeze Inputs

**Tabelas lidas:** D01_Vehicle, D02_EvaluationAlternative, D04_UserEFVersion, D05_UserEmissionFactor, D06_Analysis, D07_AnalysisVehicle, D08_ControlParamValue, D12_CombinedPowerOverride, D13_UserRecipe, D17_UserAssemblyVersion, D20_UserMassParamVersion, P05_MassParamVersion, P06_MassEstimationParam, P10_EFVersion, P15_VehicleMaterialRecipe, P23_AssemblyParamVersion, P26_MarketVehicle, P29_VehicleCategory, P30_ControlParam, P42_DailyDistanceCurve, P53_CombinedPowerRule

**Tabelas gravadas:** D01_Vehicle, D02_EvaluationAlternative, D03_VehicleParamValue, D06_Analysis, D07_AnalysisVehicle, D08_ControlParamValue, D12_CombinedPowerOverride

**Comparação com o protótipo — segue o protótipo com acréscimos**

| | |
|---|---|
| No protótipo | Modo de comparação, escolha da referência, motorizações da análise, quatro veículos de mercado e resumo da análise. |
| Acrescentado no aplicativo | Receita de materiais escolhida caso a caso (16/11); ICEV de referência de outra categoria e origem do dimensionamento (Calculated pelo M3 ou ExcelReference) na criação da análise (06/12); tabela dos fatores de uso combinado kICE e kEE com restaurar padrão (17/11); versões de usuário de fatores, massa e montagem nas listas. |
| Do protótipo, ainda não no aplicativo | Resumo da análise em cartão, como no protótipo (hoje a frase-resumo aparece nas telas seguintes); botão “Confirm setup” separado do salvar. |

**Referências:** docs/06 §5.1–5.2 e §6; docs/09 (versões do usuário).

### Menu Analysis Parameters Setup

#### T04

**T04 · Selected Parameters** · menu Analysis Parameters Setup · arquivo `pages/T04_Selected_parameters.py` (202 linhas)

**Finalidade.** Os 225 parâmetros do Control Panel (P30) em três profundidades (Basic, Expert, Expanded), com faixa, fonte, módulo que usa e o valor alterado pelo usuário (D08).

| Aplicativo (02/12/2026) | Protótipo revisado (16/11/2026) |
|---|---|
| ![T04 no aplicativo](interface/catalogo/aplicativo/T04.jpg) | ![T04 no protótipo](interface/catalogo/prototipo/T04.jpg) |

**Blocos e controles** (na ordem do código)

  - Lista: “Run”
  - Opção: “Depth”
  - Campo: “Search parameter”
  - Caixa: “Different from current only”
  - Lista: “Module”
  - Caixa: “Changed only”
  - Botão: “Restore all changes”
- Painel recolhível: *… · …*
  - Lista: “Value”
  - Botão: “Save”
  - Campo: “Value”
  - Número: “Value”
  - Botão: “Restore”
- Painel recolhível: *Open the screen of an input*

**Tabelas lidas:** D04_UserEFVersion, D06_Analysis, D07_AnalysisVehicle, D08_ControlParamValue, D09_Run, D10_MaintenanceScenario, D12_CombinedPowerOverride, D13_UserRecipe, D15_UserBatteryModel, D17_UserAssemblyVersion, D20_UserMassParamVersion, P05_MassParamVersion, P10_EFVersion, P30_ControlParam, P41_VehicleFuel, P42_DailyDistanceCurve

**Tabelas gravadas:** D02_EvaluationAlternative, D06_Analysis, D08_ControlParamValue

**Comparação com o protótipo — segue o protótipo com acréscimos**

| | |
|---|---|
| No protótipo | Parâmetros por seção do Control Panel, com contagem por seção e restauração do perfil. |
| Acrescentado no aplicativo | Busca por parâmetro; filtro “Changed only”; lista de opções para os parâmetros de escolha (método de massa de operação, regra de bateria; 06/12); restaurar uma alteração ou todas; aviso “Recorded — not used until Mx” para módulos ainda não implementados. |
| Do protótipo, ainda não no aplicativo | Nada essencial; as seções seguem a mesma divisão do protótipo. |

**Referências:** docs/06 §5.3 e §8 (T04).

#### T10

**T10 · Vehicle parameters** · menu Analysis Parameters Setup · arquivo `pages/3_Vehicle_parameters.py` (104 linhas)

**Finalidade.** Valores que descrevem cada veículo do projeto: exógenos (informados) e endógenos (calculados), com a massa resultante e o total do berço ao portão.

| Aplicativo (02/12/2026) | Protótipo revisado (16/11/2026) |
|---|---|
| ![T10 no aplicativo](interface/catalogo/aplicativo/T10.jpg) | ![T10 no protótipo](interface/catalogo/prototipo/T10.jpg) |

**Blocos e controles** (na ordem do código)

  - Lista: “Vehicle”
- **Exogenous — what you set**
  - Botão: “Save values”
- **Endogenous — computed from the above**
- **Resulting mass**
  - Indicador: “Vehicle mass (kg)”
  - Indicador: “Cradle to gate (kg CO₂e)”

**Tabelas lidas:** C01_MassBySubgroup, D01_Vehicle, D03_VehicleParamValue, P07_VehicleParam (a tela carrega a base inteira pelo `core.loader`; listadas as tabelas que ela usa)

**Tabelas gravadas:** D03_VehicleParamValue

**Comparação com o protótipo — tela da 0.9.0 mantida**

| | |
|---|---|
| No protótipo | Parâmetros do veículo por grupo e massa resultante. |
| Acrescentado no aplicativo | — |
| Do protótipo, ainda não no aplicativo | Procedência de cada valor (fabricante, padrão, calculado, PBEV), escolha da edição e versão do PBEV, abas Engineering, Battery e Identification e “Create editable copy”, todos previstos na Fase A (docs/06 §8, T10) e ainda não levados para esta tela; também a parte do usuário comum da decisão 21 do B2. |

**Referências:** docs/04 §4.4 (tela 3 da 0.9.0); docs/06 §8 (T10).

#### T11

**T11 · Default parameters** · menu Analysis Parameters Setup · arquivo `pages/T11_Default_parameters.py` (28 linhas)

**Finalidade.** Regras que preenchem os valores ausentes de um veículo (91 regras, versão TAB, P35/P49) e os fatores padrão de uso combinado (P53), só para consulta.

| Aplicativo (02/12/2026) | Protótipo revisado (16/11/2026) |
|---|---|
| ![T11 no aplicativo](interface/catalogo/aplicativo/T11.jpg) | ![T11 no protótipo](interface/catalogo/prototipo/T11.jpg) |

**Blocos e controles** (na ordem do código)

  - Lista: “Inspect parameter”
- **Combined power factors**

**Tabelas lidas:** P35_VehicleParamDefaultRule, P49_DefaultRuleVersion, P53_CombinedPowerRule, P54_MarketParam

**Tabelas gravadas:** nenhuma (somente consulta)

**Comparação com o protótipo — simplificada em relação ao protótipo**

| | |
|---|---|
| No protótipo | Regras de valor padrão. |
| Acrescentado no aplicativo | Quadro dos fatores padrão de potência combinada por motorização. |
| Do protótipo, ainda não no aplicativo | Comparação entre a regra tabulada e o que as fórmulas da planilha produziram (“Default rules and Excel comparison”) e os casos de validação. |

**Referências:** docs/06 §8 (T11); docs/07 (P35, P49).

#### T16

**T16 · Maintenance** · menu Analysis Parameters Setup · arquivo `pages/T16_Maintenance.py` (68 linhas)

**Finalidade.** Manutenção: modo (Sim, Sim Bat, Não), cenário (referência ou do usuário), vida do veículo e intervalo de reposição de cada item; grava em D10.

| Aplicativo (02/12/2026) | Protótipo revisado (16/11/2026) |
|---|---|
| ![T16 no aplicativo](interface/catalogo/aplicativo/T16.jpg) | ![T16 no protótipo](interface/catalogo/prototipo/T16.jpg) |

**Blocos e controles** (na ordem do código)

  - Opção: “Maintenance”
  - Opção: “Scenario”
  - Número: “Vehicle life (km) — empty uses the panel value”
  - Botão: “Save maintenance choices”
  - Atalho → T18 · Vehicle life

**Tabelas lidas:** D06_Analysis, D10_MaintenanceScenario, P31_MaintenanceItem

**Tabelas gravadas:** D10_Item, D10_MaintenanceScenario

**Comparação com o protótipo — simplificada em relação ao protótipo**

| | |
|---|---|
| No protótipo | Cronograma de reposições ao longo da vida, cenário de referência ou do usuário. |
| Acrescentado no aplicativo | Modos Sim, Sim Bat e Não; vida do veículo editável com padrão do painel. |
| Do protótipo, ainda não no aplicativo | Separação preventiva × corretiva com teste da contribuição adicional (a corretiva fica em 0% até o B6); detalhe por item (pneus, baterias, fluidos) em abas; rastreabilidade da referência. |

**Referências:** B1_T16_Manutencao_20261119a; docs/09 (D10, P31, P32).

#### T17

**T17 · End of life** · menu Analysis Parameters Setup · arquivo `pages/T17_End_of_life.py` (47 linhas)

**Finalidade.** Método de fim de vida (glider e bateria com fatores do painel, fator agregado da BR23 ou excluído) e o resultado da última rodada.

| Aplicativo (02/12/2026) | Protótipo revisado (16/11/2026) |
|---|---|
| ![T17 no aplicativo](interface/catalogo/aplicativo/T17.jpg) | ![T17 no protótipo](interface/catalogo/prototipo/T17.jpg) |

**Blocos e controles** (na ordem do código)

  - Opção: “Method”
  - Botão: “Save end-of-life method”
- **Last run (…)**
  - Atalho → T18 · Vehicle life

**Tabelas lidas:** C16_EndOfLife, D06_Analysis, D07_AnalysisVehicle, D09_Run

**Tabelas gravadas:** D06_Analysis

**Comparação com o protótipo — simplificada em relação ao protótipo**

| | |
|---|---|
| No protótipo | Fatores de descarte e reciclagem e a fronteira considerada. |
| Acrescentado no aplicativo | Resultado da última rodada por caso (C16). |
| Do protótipo, ainda não no aplicativo | Prévia da contribuição antes de rodar; abas de fontes e premissas, edições anteriores e cenário do usuário. |

**Referências:** B1_T17_FimDeVidaERotasBR23_20261120a; docs/09 (C16, P61, P62).

#### T38

**T38 · Mass validation** · menu Analysis Parameters Setup · arquivo `pages/T38_Mass_validation.py` (173 linhas)

**Finalidade.** Validação de massa: compara a massa declarada pelo fabricante com a estimada e reparte a diferença entre carroceria e chassi (calibração automática ou ajuste manual).

| Aplicativo (02/12/2026) | Protótipo revisado (16/11/2026) |
|---|---|
| ![T38 no aplicativo](interface/catalogo/aplicativo/T38.jpg) | ![T38 no protótipo](interface/catalogo/prototipo/T38.jpg) |

**Blocos e controles** (na ordem do código)

- **Vehicles**
  - Lista: “Vehicle”
  - Número: “Declared mass (kg)”
  - Campo: “Source of the declared mass”
  - Caixa: “Calibrate automatically to the declared mass (the gap goes to Body and Chassis)”
  - Botão: “Fix the gap of the last run as a manual adjustment”
  - Número: “Manual adjustment (kg, signed; overrides the automatic one)”
  - Caixa: “Set the Body share s myself”
  - Controle: “Body share s (Chassis gets 1 − s)”
  - Botão: “Save”
  - Botão: “Reset”
  - Download: “Download CSV”
  - Atalho → T04 · Selected Parameters

**Tabelas lidas:** C34_MassValidation, D01_Vehicle, D02_EvaluationAlternative, D03_VehicleParamValue, D06_Analysis, D07_AnalysisVehicle, D09_Run

**Tabelas gravadas:** D07_AnalysisVehicle

**Comparação com o protótipo — segue o protótipo com acréscimos**

| | |
|---|---|
| No protótipo | Comparação por veículo, ajuste carroceria + chassi e exportação em CSV. |
| Acrescentado no aplicativo | Fonte da massa declarada; calibração automática ligável; ajuste manual com sinal; parcela s da carroceria definida pelo usuário. |
| Do protótipo, ainda não no aplicativo | — |

**Referências:** B1_T38_ValidacaoDeMassa_20261120a; docs/05c (decisão 1).

#### T28

**T28 · Daily distance & utility factor** · menu Analysis Parameters Setup · arquivo `pages/T28_Daily_distance_utility_factor.py` (78 linhas)

**Finalidade.** Perfil de distância diária (P42) normalizado para a distância anual do projeto e fator de utilização dos plug-in, com autonomia elétrica e falha de recarga; prévia com os controles e o valor que a rodada usa (UF_METHOD).

| Aplicativo (02/12/2026) | Protótipo revisado (16/11/2026) |
|---|---|
| ![T28 no aplicativo](interface/catalogo/aplicativo/T28.jpg) | ![T28 no protótipo](interface/catalogo/prototipo/T28.jpg) |

**Blocos e controles** (na ordem do código)

  - Lista: “Daily distance profile”
  - Número: “Electric range (km)”
  - Número: “Charging failure (% of days)”
  - Número: “Annual distance (km/year)”
  - Indicador: “Utility factor · charging adjusted”
  - Indicador: “Utility factor · full charging”
  - Indicador: “Days within electric range”
- Abas: *Distance curve · Annual distance allocation*
  - Download: “Download distribution (CSV)”
  - Atalho → T04 · Selected Parameters
  - Atalho → T31 · Use phase & life cycle

**Tabelas lidas:** D06_Analysis, D08_ControlParamValue, P30_ControlParam, P42_DailyDistanceCurve

**Tabelas gravadas:** nenhuma (somente consulta)

**Comparação com o protótipo — segue o protótipo com acréscimos**

| | |
|---|---|
| No protótipo | Curvas SAE J2841, NBR 16567 e WLTC; UF com e sem falha de recarga; repartição da distância anual; download da distribuição. |
| Acrescentado no aplicativo | Mesmo cálculo da rodada (I73); método Calculated ou Entered da análise. |
| Do protótipo, ainda não no aplicativo | Comparação lado a lado dos três perfis no mesmo gráfico. |

**Referências:** docs/17 (P42, C23); docs/05f (B4-DIV-03, 04, 09).

#### T32

**T32 · Lightweighting** · menu Analysis Parameters Setup · arquivo `pages/T32_Lightweighting.py` (263 linhas)

**Finalidade.** Redução de massa da análise: chave (X130) e cenário de substituição do aço comum de carroceria e chassi (teor, MSR e custo de seis substitutos), balanço por material da rodada (C28), antes e depois entre duas rodadas e varredura do teor de aço substituído.

| Aplicativo (02/12/2026) | Protótipo revisado (16/11/2026) |
|---|---|
| ![T32 no aplicativo](interface/catalogo/aplicativo/T32.jpg) | ![T32 no protótipo](interface/catalogo/prototipo/T32.jpg) |

**Blocos e controles** (na ordem do código)

- Abas: *Scenario · Material balance · Before and after · Steel replacement sweep*
  - Chave: “Lightweighting on”
  - Indicador: “Steel replaced (X131)”
  - Botão: “Save scenario”
  - Lista: “Run”
  - Lista: “Vehicle”
  - Download: “Download C28 (CSV)”
  - Lista: “Run before”
  - Lista: “Run after”
  - Lista: “Indicators”
  - Campo: “Steel shares replaced (%)”
  - Botão: “Run sweep”
  - Download: “Download sweep (CSV)”
  - Atalho → T33 · Lightweight materials
  - Atalho → T41 · Validate and Freeze Inputs

**Tabelas lidas:** C19_EnergyIntensity, C21_BatterySizing, C24_UsePhaseEnergy, C26_CradleToGrave, C28_LightweightingEffect, D06_Analysis, D07_AnalysisVehicle, D08_ControlParamValue, D09_Run, P30_ControlParam

**Tabelas gravadas:** D02_EvaluationAlternative, D06_Analysis, D08_ControlParamValue

**Comparação com o protótipo — segue o protótipo com acréscimos**

| | |
|---|---|
| No protótipo | Teores de HSLA e alumínio, economia de massa, variação de GEE e de custo de matéria-prima, balanço por material, efeitos acoplados e procedência. |
| Acrescentado no aplicativo | Seis substitutos (com CFRP, GFRP e magnésio); efeito calculado na rodada, com a equalização refeita (motor, gerador e bateria), como a planilha; antes e depois de massa, bateria, energia e berço ao túmulo; varredura como o R11. |
| Do protótipo, ainda não no aplicativo | Escolha por veículo (D11), descartada pelo autor em 07/12/2026. |

**Referências:** docs/19 (C28, I79 a I84); docs/20 (roteiro).

#### T34

**T34 · Life-cycle cost parameters** · menu Analysis Parameters Setup · arquivo `pages/T34_Life_cycle_cost_parameters.py` (151 linhas)

**Finalidade.** Premissas do custo de ciclo de vida da análise (M6): câmbio e preços, financiamento, horizonte, depreciação, manutenção, custos unitários e fatores Brasil/EUA, recarga e subsídios, carbono e emissões da manutenção corretiva; preços de energia que decorrem da paridade.

| Aplicativo (02/12/2026) | Protótipo revisado (16/11/2026) |
|---|---|
| ![T34 no aplicativo](interface/catalogo/aplicativo/T34.jpg) | ![T34 no protótipo](interface/catalogo/prototipo/T34.jpg) |

**Blocos e controles** (na ordem do código)

- Abas: *Parameters · Energy prices that follow*
  - Lista: “… (…)”
  - Botão: “Save parameters”
  - Atalho → T35 · Life-cycle cost
  - Atalho → T45 · Abatement cost
  - Atalho → T04 · Selected Parameters

**Tabelas lidas:** D06_Analysis, D08_ControlParamValue, P29_VehicleCategory, P30_ControlParam, P41_VehicleFuel

**Tabelas gravadas:** D08_ControlParamValue

**Comparação com o protótipo — segue o protótipo com acréscimos**

| | |
|---|---|
| No protótipo | Parâmetros com unidade, valor adotado, origem e fonte; restauração dos valores do modelo; nota sobre os rótulos da planilha e a relação com a T33. |
| Acrescentado no aplicativo | Preço próprio por combustível (0 = paridade), momento do carbono, emissões da corretiva, subsídio por motorização, horizonte de 5 a 25 anos (I85); gravação na análise, congelada pela rodada. |
| Do protótipo, ainda não no aplicativo | Incerteza e ano de preço por parâmetro (ficam para a sensibilidade e o Monte Carlo). |

**Referências:** docs/21 (P45, P46, parâmetros do M6); docs/22 (roteiro).

#### T41

**T41 · Validate and Freeze Inputs** · menu Analysis Parameters Setup · arquivo `pages/T41_Validate_and_freeze.py` (22 linhas)

**Finalidade.** Lista de verificações antes do cálculo e o botão que congela as entradas (D09, com hash) e executa a rodada.

| Aplicativo (02/12/2026) | Protótipo revisado (16/11/2026) |
|---|---|
| ![T41 no aplicativo](interface/catalogo/aplicativo/T41.jpg) | ![T41 no protótipo](interface/catalogo/prototipo/T41.jpg) |

**Blocos e controles** (na ordem do código)

- **Previous runs**

**Tabelas lidas:** D02_EvaluationAlternative, D04_UserEFVersion, D05_UserEmissionFactor, D06_Analysis, D07_AnalysisVehicle, D08_ControlParamValue, D09_Run, D12_CombinedPowerOverride, D17_UserAssemblyVersion, D20_UserMassParamVersion, P05_MassParamVersion, P10_EFVersion, P23_AssemblyParamVersion, P26_MarketVehicle, P29_VehicleCategory, P30_ControlParam

**Tabelas gravadas:** C15_Replacement, C16_EndOfLife, C34_MassValidation, C35_VehicleLifeStage

**Comparação com o protótipo — segue o protótipo com acréscimos**

| | |
|---|---|
| No protótipo | Revisar e congelar as entradas; lista de instantâneos. |
| Acrescentado no aplicativo | Mensagem do que será e do que não será calculado em casos pendentes. |
| Do protótipo, ainda não no aplicativo | “Download project and snapshots” nesta tela (a exportação fica na T08). |

**Referências:** docs/06 §5.4 e §8 (T41).

### Menu Results

#### T05

**T05 · Dashboard** · menu Results · arquivo `pages/T05_Dashboard.py` (79 linhas)

**Finalidade.** Resultados de uma rodada congelada (R45), com selo de origem em cada número, e gráficos por caso que levam à T18.

| Aplicativo (02/12/2026) | Protótipo revisado (16/11/2026) |
|---|---|
| ![T05 no aplicativo](interface/catalogo/aplicativo/T05.jpg) | ![T05 no protótipo](interface/catalogo/prototipo/T05.jpg) |

**Blocos e controles** (na ordem do código)

  - Atalho → T41 · Validate and Freeze Inputs
  - Lista: “Run”
- **Results**
- **Charts**
  - Atalho → T18 · Vehicle life
  - Atalho → T08 · Export

**Tabelas lidas:** D01_Vehicle, D06_Analysis, D07_AnalysisVehicle, D08_ControlParamValue, D09_Run, P29_VehicleCategory, P30_ControlParam, P51_OutputIndicator, R45_PowertrainSummary

**Tabelas gravadas:** nenhuma (somente consulta)

**Comparação com o protótipo — simplificada em relação ao protótipo**

| | |
|---|---|
| No protótipo | Tabela de indicadores por caso e gráficos com o selo da rodada. |
| Acrescentado no aplicativo | Gráficos de massa, potência combinada, GEE de fabricação e energia da bateria que abrem o detalhe na T18. |
| Do protótipo, ainda não no aplicativo | Gráficos de emissões no ciclo de vida, acumuladas, custo × emissões e custo nivelado: dependem de M3, M4 e M6 (blocos B3, B4 e B6). |

**Referências:** docs/06 §8 (T05).

#### T06

**T06 · Multiple Projects** · menu Results · arquivo `pages/T06_Multiple_projects.py` (38 linhas)

**Finalidade.** Rodadas de vários projetos lado a lado, em leitura (visão R46).

| Aplicativo (02/12/2026) | Protótipo revisado (16/11/2026) |
|---|---|
| ![T06 no aplicativo](interface/catalogo/aplicativo/T06.jpg) | ![T06 no protótipo](interface/catalogo/prototipo/T06.jpg) |

**Blocos e controles** (na ordem do código)

  - Lista: “Projects”

**Tabelas lidas:** R46_RunComparison

**Tabelas gravadas:** nenhuma (somente consulta)

**Comparação com o protótipo — simplificada em relação ao protótipo**

| | |
|---|---|
| No protótipo | Comparação de rodadas de projetos diferentes. |
| Acrescentado no aplicativo | — |
| Do protótipo, ainda não no aplicativo | Gráfico das diferenças por motorização, quadro “o que difere entre as entradas” e “Swap A and B”. |

**Referências:** docs/06 §8 (T06).

#### T18

**T18 · Vehicle life** · menu Results · arquivo `pages/T18_Vehicle_life.py` (213 linhas)

**Finalidade.** Vida do veículo: estágios (produção inicial, reposições, fim de vida), detalhe do berço ao portão por grupo GREET, material, bateria e montagem, e comparação entre veículos.

| Aplicativo (02/12/2026) | Protótipo revisado (16/11/2026) |
|---|---|
| ![T18 no aplicativo](interface/catalogo/aplicativo/T18.jpg) | ![T18 no protótipo](interface/catalogo/prototipo/T18.jpg) |

**Blocos e controles** (na ordem do código)

  - Atalho → T41 · Validate and Freeze Inputs
  - Lista: “Run”
  - Opção: “Unit”
  - Lista: “Vehicle”
  - Indicador: “Vehicle mass (kg)”
  - Indicador: “Materials (kg CO₂e)”
  - Indicador: “Assembly (kg CO₂e)”
  - Indicador: “Cradle to gate (kg CO₂e)”
- Abas: *Life stages · Initial production · By GREET group · By material · Battery · Assembly · Compare vehicles · Traceability*
  - Caixa: “Show the material × group detail, with shares and factors”
- Painel recolhível: *Which materials have mass but no emission factor?*
  - Download: “Download CSV”
  - Atalho → T05 · Dashboard

**Tabelas lidas:** C03_MassByMaterialGroup, C07_BatteryGHGByMaterial, C10_MassGHGByGroup, C11_MassGHGByMaterial, C13_AssemblyGHG, C15_Replacement, C16_EndOfLife, C35_VehicleLifeStage, D01_Vehicle, D07_AnalysisVehicle (a tela carrega a base inteira pelo `core.loader`; listadas as tabelas que ela usa)

**Tabelas gravadas:** nenhuma (somente consulta)

**Comparação com o protótipo — segue o protótipo com acréscimos**

| | |
|---|---|
| No protótipo | Contribuição por estágio, inventário da produção inicial, comparação de veículos, fontes e exportação CSV. |
| Acrescentado no aplicativo | Unidade por veículo ou por km; abas por grupo GREET, material, bateria e montagem, com a matriz material × grupo; lista dos materiais com massa e sem fator de emissão. |
| Do protótipo, ainda não no aplicativo | — |

**Referências:** B1_T18_FabricacaoEVidaDoVeiculo_20261120a; docs/09 (C35).

#### T22

**T22 · Energy results** · menu Results · arquivo `pages/T22_Energy_results.py` (93 linhas)

**Finalidade.** Resultados de energia de uma rodada: intensidade energética por norma e motorização (roda, tanque e tomada), energia por força (aerodinâmica, rolamento, inércia, rampa) e o detalhe segundo a segundo nas condições EID (sem rampa) e PD (rampa de 10%).

| Aplicativo (02/12/2026) | Protótipo revisado (16/11/2026) |
|---|---|
| ![T22 no aplicativo](interface/catalogo/aplicativo/T22.jpg) | ![T22 no protótipo](interface/catalogo/prototipo/T22.jpg) |

**Blocos e controles** (na ordem do código)

- Abas: *Energy intensity · Energy by force · Second-by-second*
  - Opção: “Conditions”
  - Lista: “Powertrain”
  - Lista: “Cycle”
  - Download: “Download second-by-second CSV”
  - Atalho → T23 · Power sizing
  - Atalho → T25 · Equalization

**Tabelas lidas:** C18_TractiveEnergy, C19_EnergyIntensity, C22_EqualizationLog, D06_Analysis, D07_AnalysisVehicle, D09_Run, P37_TestCycle, P38_TestCyclePoint, P39_TestNorm, P40_PowertrainSystem

**Tabelas gravadas:** nenhuma (somente consulta)

**Comparação com o protótipo — segue o protótipo com acréscimos**

| | |
|---|---|
| No protótipo | Contexto da rodada, velocidade, aceleração, forças com sinais, potência de demanda e energia líquida por intervalo de 1 s. |
| Acrescentado no aplicativo | Abas Energy intensity, Energy by force, Second-by-second e Conditions; frenagem regenerativa por motorização. |
| Do protótipo, ainda não no aplicativo | Gráfico de forças sobreposto ao perfil de velocidade, como no protótipo. |

**Referências:** docs/15 (C18, C19); EspecificacaoB3_EnergiaEDimensionamento_20261206d.

#### T23

**T23 · Power sizing** · menu Results · arquivo `pages/T23_Power_sizing.py` (61 linhas)

**Finalidade.** Dimensionamento de potência: folga do ICEV de referência (potência informada ÷ potência requerida na rampa de 10%) e potências do motor a combustão, do motor elétrico e do gerador de cada motorização, com comparação aos valores gravados na planilha.

| Aplicativo (02/12/2026) | Protótipo revisado (16/11/2026) |
|---|---|
| ![T23 no aplicativo](interface/catalogo/aplicativo/T23.jpg) | ![T23 no protótipo](interface/catalogo/prototipo/T23.jpg) |

**Blocos e controles** (na ordem do código)

  - Indicador: “Margin of the reference ICEV (rated ÷ required)”
- Painel recolhível: *Compare with the sizing recorded in the Excel model*
  - Atalho → T24 · Battery sizing
  - Atalho → T25 · Equalization

**Tabelas lidas:** C20_PowerSizing, C22_EqualizationLog, D06_Analysis, D07_AnalysisVehicle, D09_Run, P52_ExcelReferenceValue

**Tabelas gravadas:** nenhuma (somente consulta)

**Comparação com o protótipo — segue o protótipo com acréscimos**

| | |
|---|---|
| No protótipo | Metas de potência, dimensionamento por componente, comparação entre famílias de motorização e critérios. |
| Acrescentado no aplicativo | Folga calculada por veículo de referência (não fixa em 1,18); comparação com o dimensionamento registrado no modelo Excel (P52). |
| Do protótipo, ainda não no aplicativo | Pico de demanda do ciclo como referência alternativa ao critério de rampa. |

**Referências:** docs/15 (C20); EspecificacaoB3_EnergiaEDimensionamento_20261206d.

#### T24

**T24 · Battery sizing** · menu Results · arquivo `pages/T24_Battery_sizing.py` (42 linhas)

**Finalidade.** Dimensionamento das baterias: capacidade nominal pela regra de autonomia (PHEV, SPHEV, BEV) e capacidade escolhida para HEV e SHEV (parâmetro, padrão 2,3 kWh), com energia utilizável, autonomia e massa resultante.

| Aplicativo (02/12/2026) | Protótipo revisado (16/11/2026) |
|---|---|
| ![T24 no aplicativo](interface/catalogo/aplicativo/T24.jpg) | ![T24 no protótipo](interface/catalogo/prototipo/T24.jpg) |

**Blocos e controles** (na ordem do código)

  - Atalho → T46 · Battery and assembly
  - Atalho → T44 · Autonomy sweep

**Tabelas lidas:** C21_BatterySizing, C22_EqualizationLog, D06_Analysis, D07_AnalysisVehicle, D09_Run

**Tabelas gravadas:** nenhuma (somente consulta)

**Comparação com o protótipo — simplificada em relação ao protótipo**

| | |
|---|---|
| No protótipo | Metas, configuração informada, comparação entre famílias, requisitos de energia e potência, dimensionamento acoplado e prévia independente. |
| Acrescentado no aplicativo | Regra de autonomia com rendimento de recarga, √RTE e fração utilizável, todos parâmetros. |
| Do protótipo, ainda não no aplicativo | Prévia de dimensionamento independente da equalização (coberta em parte pela T44). |

**Referências:** docs/15 (C21); EspecificacaoB3_EnergiaEDimensionamento_20261206d.

#### T25

**T25 · Equalization** · menu Results · arquivo `pages/T25_Equalization.py` (65 linhas)

**Finalidade.** Equalização de massa, potência e bateria por ponto fixo: situação (convergiu ou não), passadas, tolerância, dimensionamento final e o registro de cada passada.

| Aplicativo (02/12/2026) | Protótipo revisado (16/11/2026) |
|---|---|
| ![T25 no aplicativo](interface/catalogo/aplicativo/T25.jpg) | ![T25 no protótipo](interface/catalogo/prototipo/T25.jpg) |

**Blocos e controles** (na ordem do código)

  - Indicador: “Status”
  - Indicador: “Passes”
  - Indicador: “Tolerance”
- Abas: *Final sizing · Iteration log · Convergence*
  - Lista: “Powertrain”
  - Download: “Download iteration log (CSV)”
  - Atalho → T23 · Power sizing
  - Atalho → T24 · Battery sizing

**Tabelas lidas:** C22_EqualizationLog, D06_Analysis, D07_AnalysisVehicle, D09_Run

**Tabelas gravadas:** nenhuma (somente consulta)

**Comparação com o protótipo — segue o protótipo com acréscimos**

| | |
|---|---|
| No protótipo | Critérios de convergência, divergência de validação, saídas em cache e registro de iterações. |
| Acrescentado no aplicativo | Gráfico de convergência por motorização; tolerância e limite de passadas como parâmetros (1e-6, 100). |
| Do protótipo, ainda não no aplicativo | — |

**Referências:** docs/15 (C22); docs/05e (B3-DIV).

#### T44

**T44 · Autonomy sweep** · menu Results · arquivo `pages/T44_Autonomy_sweep.py` (86 linhas)

**Finalidade.** Varredura de autonomia: refaz a equalização para uma faixa de autonomias do BEV ou dos híbridos plugáveis e mostra a bateria, a massa e o GEE de cada ponto, sem gravar rodada.

| Aplicativo (02/12/2026) | Protótipo revisado (16/11/2026) |
|---|---|
| ![T44 no aplicativo](interface/catalogo/aplicativo/T44.jpg) | ![T44 no protótipo](interface/catalogo/prototipo/T44.jpg) |

**Blocos e controles** (na ordem do código)

  - Opção: “Range to vary”
  - Número: “From (km)”
  - Número: “To (km)”
  - Número: “Step (km)”
  - Botão: “Run sweep”
  - Download: “Download sweep (CSV)”
  - Atalho → T24 · Battery sizing
  - Atalho → T25 · Equalization

**Tabelas lidas:** C22_EqualizationLog, D06_Analysis, D09_Run

**Tabelas gravadas:** nenhuma (somente consulta)

**Comparação com o protótipo — simplificada em relação ao protótipo**

| | |
|---|---|
| No protótipo | Matriz de cenários de autonomia. |
| Acrescentado no aplicativo | Faixa e passo escolhidos pelo usuário; tabela e gráfico por ponto. |
| Do protótipo, ainda não no aplicativo | Varredura de outros parâmetros além da autonomia. |

**Referências:** EspecificacaoB3_EnergiaEDimensionamento_20261206d; docs/16 (roteiro).

#### T31

**T31 · Use phase & life cycle** · menu Results · arquivo `pages/T31_Use_phase_life_cycle.py` (166 linhas)

**Finalidade.** Fase de uso e berço ao túmulo de uma rodada: contribuição por estágio (produção, reposições, fim de vida, uso), consumo por motorização, cenários de combustível, curva acumulada com cruzamentos e procedência.

| Aplicativo (02/12/2026) | Protótipo revisado (16/11/2026) |
|---|---|
| ![T31 no aplicativo](interface/catalogo/aplicativo/T31.jpg) | ![T31 no protótipo](interface/catalogo/prototipo/T31.jpg) |

**Blocos e controles** (na ordem do código)

  - Lista: “Fuel / electricity scenario”
  - Opção: “Unit”
- Abas: *Contribution by life stage · Use phase · Fuel scenarios · Cumulative emissions · Boundary & provenance*
  - Download: “Download results (CSV)”
  - Lista: “Vehicle”
  - Atalho → T28 · Daily distance & utility factor
  - Atalho → T18 · Vehicle life

**Tabelas lidas:** C23_UtilityFactor, C24_UsePhaseEnergy, C25_UsePhaseGHG, C26_CradleToGrave, C27_CumulativeGHG, D06_Analysis, D07_AnalysisVehicle, D08_ControlParamValue, D09_Run, P29_VehicleCategory, P30_ControlParam, P41_VehicleFuel

**Tabelas gravadas:** nenhuma (somente consulta)

**Comparação com o protótipo — segue o protótipo com acréscimos**

| | |
|---|---|
| No protótipo | Contribuição por estágio, comparação de veículos, cenários de combustível, fronteira e procedência (instantâneo da planilha). |
| Acrescentado no aplicativo | Resultado calculado na rodada (C23 a C27), com as escolhas da T16, T17 e T28; curva acumulada por ano com as reposições no km em que ocorrem e o cruzamento entre motorizações; unidade g/km ou kg/veículo; comparação livre incluída. |
| Do protótipo, ainda não no aplicativo | — |

**Referências:** docs/17 (C24 a C27); docs/18 (roteiro).

#### T35

**T35 · Life-cycle cost** · menu Results · arquivo `pages/T35_Life_cycle_cost.py` (210 linhas)

**Finalidade.** Custo de ciclo de vida de cada motorização e combustível da rodada: custo nivelado por km ou por veículo, composição por categoria, preço do veículo, fluxo de caixa anual e custo acumulado descontado.

| Aplicativo (02/12/2026) | Protótipo revisado (16/11/2026) |
|---|---|
| ![T35 no aplicativo](interface/catalogo/aplicativo/T35.jpg) | ![T35 no protótipo](interface/catalogo/prototipo/T35.jpg) |

**Blocos e controles** (na ordem do código)

  - Lista: “Fuel / electricity scenario”
  - Opção: “Unit”
- Abas: *Comparison · Cost breakdown · Vehicle price · Annual cash flow · Cumulative cost · Calculation basis*
- Painel recolhível: *Quantities and unit costs*
  - Lista: “Vehicle”
  - Download: “Download cash flow (CSV)”
  - Download: “Download results (CSV)”
  - Atalho → T34 · Life-cycle cost parameters
  - Atalho → T45 · Abatement cost

**Tabelas lidas:** C29_VehiclePrice, C30_CostCashFlow, C31_LifeCycleCost, D06_Analysis, D07_AnalysisVehicle, D08_ControlParamValue, D09_Run, P29_VehicleCategory, P30_ControlParam, P41_VehicleFuel, P45_CostGroup

**Tabelas gravadas:** nenhuma (somente consulta)

**Comparação com o protótipo — segue o protótipo com acréscimos**

| | |
|---|---|
| No protótipo | Custo nivelado por motorização, diferença para o ICEV, composição por categoria e base de cálculo; resultados de referência da planilha. |
| Acrescentado no aplicativo | Resultado calculado na rodada (C29 a C31) para os 5 combustíveis; moeda US$ ou R$; preço por grupo de custo; fluxo de caixa ano a ano (Tabela Price) e o ano em que uma motorização passa a compensar. |
| Do protótipo, ainda não no aplicativo | — |

**Referências:** docs/21 (C29 a C31); docs/05h; docs/22 (roteiro).

#### T45

**T45 · Abatement cost** · menu Results · arquivo `pages/T45_Abatement_cost.py` (110 linhas)

**Finalidade.** Custo de abatimento (US$/t CO₂e) de cada alternativa contra um comparador escolhido (motorização e combustível), com ou sem o carbono valorado, e a curva de custo marginal de abatimento.

| Aplicativo (02/12/2026) | Protótipo revisado (16/11/2026) |
|---|---|
| ![T45 no aplicativo](interface/catalogo/aplicativo/T45.jpg) | ![T45 no protótipo](interface/catalogo/prototipo/T45.jpg) |

**Blocos e controles** (na ordem do código)

  - Lista: “Vehicle”
  - Lista: “Fuel”
  - Lista: “Fuel of the alternatives”
  - Chave: “Include the valued carbon in the costs”
  - Atalho → T35 · Life-cycle cost
  - Atalho → T34 · Life-cycle cost parameters

**Tabelas lidas:** C31_LifeCycleCost, D06_Analysis, D07_AnalysisVehicle, D08_ControlParamValue, D09_Run, P29_VehicleCategory, P30_ControlParam, P41_VehicleFuel

**Tabelas gravadas:** nenhuma (somente consulta)

**Comparação com o protótipo — segue o protótipo com acréscimos**

| | |
|---|---|
| No protótipo | Resultado para base e alternativa compatíveis (o protótipo é um esboço). |
| Acrescentado no aplicativo | Comparador escolhível; padrão sem a parcela de carbono; marcas de 'emite mais', 'ganho duplo' e instabilidade; curva de custo marginal. |
| Do protótipo, ainda não no aplicativo | Persistência de comparadores escolhidos pelo usuário (o padrão fica em C31). |

**Referências:** docs/21 (C31); docs/05h (B6-DIV-04).

#### T36

**T36 · Sensitivity** · menu Results · arquivo `pages/T36_Sensitivity.py` (404 linhas)

**Finalidade.** Sensibilidade dos resultados aos parâmetros: tornado com a faixa mín./máx. da P30, um a um com ±x% e elasticidade, cenários combinados (os 10 da R12 e os do usuário) e varredura de um parâmetro com os cruzamentos entre motorizações. Cada ponto é uma rodada completa contra uma rodada base congelada.

| Aplicativo (02/12/2026) | Protótipo revisado (16/11/2026) |
|---|---|
| ![T36 no aplicativo](interface/catalogo/aplicativo/T36.jpg) | ![T36 no protótipo](interface/catalogo/prototipo/T36.jpg) |

**Blocos e controles** (na ordem do código)

  - Download: “Download (CSV)”
  - Download: “Download (Excel)”
  - Lista: “Fuel / electricity scenario”
  - Lista: “Output”
  - Opção: “Parameters”
  - Lista: “Parameters to vary”
  - Botão: “Calculate … point(s)”
- Abas: *Tornado · One at a time (±x%) · Scenarios · Sweep · Calculation basis*
- Painel recolhível: *Ranges (edit for this study; P30 does not change)*
  - Lista: “Vehicle”
  - Número: “Change (±%)”
  - Lista: “Scenarios”
- Painel recolhível: *Scenario contents*
- Painel recolhível: *New combined scenario*
  - Campo: “Name”
  - Botão: “Save scenario”
  - Lista: “Delete a user scenario”
  - Botão: “Delete”
  - Lista: “Parameter”
  - Número: “From”
  - Número: “To”
  - Número: “Points”

**Tabelas lidas:** C31_LifeCycleCost, C36_SensitivityPoint, D06_Analysis, D07_AnalysisVehicle, D08_ControlParamValue, D09_Run, D23_UserScenario, D24_UserScenarioValue, P29_VehicleCategory, P30_ControlParam, P41_VehicleFuel, P77_SensitivityScenario, P78_SensitivityScenarioValue, P79_SensitivityDefault

**Tabelas gravadas:** C36_SensitivityPoint, D09_Run, D23_UserScenario, D24_UserScenarioValue, M01_RunMetadata

**Comparação com o protótipo — segue o protótipo com acréscimos**

| | |
|---|---|
| No protótipo | Faixas editáveis (baixo, base, alto) por parâmetro, escolha da saída e do veículo, ranking de impacto, método e exportação em CSV. |
| Acrescentado no aplicativo | Rodada completa por ponto (massa, dimensionamento, energia, uso e custo, não só o custo direto); cinco saídas (GEE do berço ao túmulo, custo nivelado, berço ao portão, massa, abatimento); conjunto padrão da R10 mais custo ou escolha livre; ±x% com elasticidade; cenários da R12 e do usuário, com o vencedor; varredura com cruzamentos; cache dos pontos (C36); Excel. |
| Do protótipo, ainda não no aplicativo | Grupo de menu 'Uncertainty' do protótipo (a tela fica em Results); o Monte Carlo (T37) é a etapa E2. |

**Referências:** docs/23 (especificação, P77 a P79, D23, D24, C36); docs/24 (roteiro).

### Menu Auxiliary Data

#### T09

**T09 · Market Vehicles** · menu Auxiliary Data · arquivo `pages/2_Vehicles.py` (97 linhas)

**Finalidade.** Veículos do projeto: criar um veículo a partir de outro e remover os do usuário.

| Aplicativo (02/12/2026) | Protótipo revisado (16/11/2026) |
|---|---|
| ![T09 no aplicativo](interface/catalogo/aplicativo/T09.jpg) | ![T09 no protótipo](interface/catalogo/prototipo/T09.jpg) |

**Blocos e controles** (na ordem do código)

- **Create a vehicle**
  - Lista: “Copy from”
  - Campo: “Name”
  - Lista: “Size”
  - Lista: “Powertrain”
  - Lista: “Body”
  - Lista: “Material recipe”
  - Botão: “Create”
- **Remove a vehicle of yours**
  - Lista: “Vehicle”
  - Botão: “Remove”

**Tabelas lidas:** D01_Vehicle, D02_EvaluationAlternative, D03_VehicleParamValue, P12_Powertrain, P13_DesignType, P14_VehicleSize, P15_VehicleMaterialRecipe

**Tabelas gravadas:** D01_Vehicle, D02_EvaluationAlternative, D03_VehicleParamValue

**Comparação com o protótipo — tela da 0.9.0 mantida**

| | |
|---|---|
| No protótipo | Lista de veículos do projeto. |
| Acrescentado no aplicativo | — |
| Do protótipo, ainda não no aplicativo | Botão “Add from Market Vehicles” (abrir a T02) e cadastro a partir de dados publicados, com links de pesquisa das especificações que faltam. Pendente também a parte do usuário comum da decisão 21 do B2: veículos de mercado e de referência oferecidos como sugestão copiável. |

**Referências:** docs/04 §4.4 (tela 2 da 0.9.0); docs/06 §8 (T09).

#### T12

**T12 · Subsystems** · menu Auxiliary Data · arquivo `pages/T12_Subsystems.py` (40 linhas)

**Finalidade.** Consulta da correlação do M1: subgrupo → grupo genérico → grupo GREET, e o parâmetro do veículo usado como GC.

| Aplicativo (02/12/2026) | Protótipo revisado (16/11/2026) |
|---|---|
| ![T12 no aplicativo](interface/catalogo/aplicativo/T12.jpg) | ![T12 no protótipo](interface/catalogo/prototipo/T12.jpg) |

**Blocos e controles** (na ordem do código)

  - Lista: “GREET group”
  - Campo: “Search subsystem”
  - Atalho → T13 · Mass parameters

**Tabelas lidas:** P02_VehicleSubgroup, P03_GenericGroup, P04_GreetGroup, P07_VehicleParam, P08_SubgroupCorrelation (a tela carrega a base inteira pelo `core.loader`; listadas as tabelas que ela usa)

**Tabelas gravadas:** nenhuma (somente consulta)

**Comparação com o protótipo — simplificada em relação ao protótipo**

| | |
|---|---|
| No protótipo | Sistemas, subsistemas e grupos GREET. |
| Acrescentado no aplicativo | Busca por subsistema. |
| Do protótipo, ainda não no aplicativo | Agrupamento visual por sistema (1 Corpo … 9 Célula de combustível), quadro de regras de mapeamento e “Create mapping draft”. |

**Referências:** docs/09; docs/02 (P02, P03, P08).

#### T13

**T13 · Mass parameters** · menu Auxiliary Data · arquivo `pages/T13_Mass_parameters.py` (79 linhas)

**Finalidade.** Parâmetros de massa MR, GCR e β de cada subsistema, com prévia da massa e cópias do usuário (prefixo UM-).

| Aplicativo (02/12/2026) | Protótipo revisado (16/11/2026) |
|---|---|
| ![T13 no aplicativo](interface/catalogo/aplicativo/T13.jpg) | ![T13 no protótipo](interface/catalogo/prototipo/T13.jpg) |

**Blocos e controles** (na ordem do código)

  - Campo: “Your name”
  - Lista: “Version”
- **Preview**
  - Lista: “Subsystem”
  - Número: “GC (value of the vehicle parameter)”
  - Indicador: “ME”
- **Your copies**
  - Campo: “Identifier (starts with UM-)”
  - Lista: “Copy from”
  - Campo: “Name”
  - Botão: “Create copy”
  - Lista: “Edit copy”
  - Botão: “Save parameters”
  - Atalho → T12 · Subsystems

**Tabelas lidas:** D20_UserMassParamVersion, D21_UserMassParam, P02_VehicleSubgroup, P05_MassParamVersion, P06_MassEstimationParam, P08_SubgroupCorrelation (a tela carrega a base inteira pelo `core.loader`; listadas as tabelas que ela usa)

**Tabelas gravadas:** D20_UserMassParamVersion, D21_UserMassParam

**Comparação com o protótipo — segue o protótipo com acréscimos**

| | |
|---|---|
| No protótipo | Tabela de parâmetros, prévia do escalonamento e cópia editável. |
| Acrescentado no aplicativo | Regra I58 (MR ≥ 0, GCR > 0, fLM ≥ 0) aplicada ao salvar. |
| Do protótipo, ainda não no aplicativo | Aba “Data checks & sources” com os dados de origem a revisar. |

**Referências:** docs/09 (D20, D21).

#### T14

**T14 · Materials and recipes** · menu Auxiliary Data · arquivo `pages/T14_Materials_recipes.py` (178 linhas)

**Finalidade.** Receitas de materiais por grupo GREET: consultar, comparar duas receitas e editar cópias do usuário (prefixo U-), com normalização das participações.

| Aplicativo (02/12/2026) | Protótipo revisado (16/11/2026) |
|---|---|
| ![T14 no aplicativo](interface/catalogo/aplicativo/T14.jpg) | ![T14 no protótipo](interface/catalogo/prototipo/T14.jpg) |

**Blocos e controles** (na ordem do código)

  - Lista: “Run”
  - Lista: “Vehicle”
  - Caixa: “Include the traction battery materials”
  - Indicador: “Total mass in the list (kg)”
  - Indicador: “Battery included”
  - Campo: “Your name”
- Abas: *Recipe · Compare · Copy and edit*
  - Lista: “Recipe”
  - Lista: “Group”
  - Caixa: “Hide zero entries”
  - Lista: “Compare with”
  - Campo: “Identifier (starts with U-)”
  - Lista: “Copy from”
  - Campo: “Name”
  - Campo: “Notes and sources”
  - Botão: “Create copy”
  - Lista: “Your recipe”
  - Lista: “Group to edit”
  - Botão: “Save group”
  - Botão: “Normalize material shares”
  - Atalho → T04 · Selected Parameters

**Tabelas lidas:** C03_MassByMaterialGroup, C07_BatteryGHGByMaterial, D13_UserRecipe, D14_UserMaterialShare, P04_GreetGroup, P09_Material, P15_VehicleMaterialRecipe, P16_MaterialShare (a tela carrega a base inteira pelo `core.loader`; listadas as tabelas que ela usa)

**Tabelas gravadas:** D13_UserRecipe, D14_UserMaterialShare

**Comparação com o protótipo — segue o protótipo com acréscimos**

| | |
|---|---|
| No protótipo | Composição por grupo, comparação de receitas, fechamento por grupo e normalização. |
| Acrescentado no aplicativo | Lista acumulada de materiais do veículo de uma rodada, com ou sem a bateria de tração (opção “All groups”). |
| Do protótipo, ainda não no aplicativo | Aba de catálogo de materiais com famílias e papéis. |

**Referências:** B1_T14_MateriaisEReceitas_20261120a; docs/09 (D13, D14).

#### T15

**T15 · Emission factors** · menu Auxiliary Data · arquivo `pages/T15_Emission_factors.py` (156 linhas)

**Finalidade.** Listas de fatores de emissão: consultar, comparar versões, ver cobertura e origem (Digitada ou Publicada), corrigir fatores de listas digitadas ou próprias com histórico (D19) e criar versões do usuário.

| Aplicativo (02/12/2026) | Protótipo revisado (16/11/2026) |
|---|---|
| ![T15 no aplicativo](interface/catalogo/aplicativo/T15.jpg) | ![T15 no protótipo](interface/catalogo/prototipo/T15.jpg) |

**Blocos e controles** (na ordem do código)

  - Campo: “Your name”
- Abas: *Factors · Compare versions · Versions & coverage · History*
  - Lista: “Version”
  - Indicador: “Materials”
  - Indicador: “Without a published factor”
  - Indicador: “Origin”
  - Lista: “Application basis”
  - Caixa: “Only materials without a factor”
  - Campo: “Search material”
- **Correct a factor in …**
  - Lista: “Material”
  - Número: “kg CO₂e per unit”
  - Campo: “Reason and provenance of this value”
  - Caixa: “I confirm an explicit zero (documented above)”
  - Botão: “Save factor”
  - Botão: “Use inherited factor”
  - Lista: “Version A”
  - Lista: “Version B”
- **Copy a list to a typed version**
  - Lista: “Copy from”
  - Campo: “Identifier of the copy”
  - Campo: “Why do you need to change values? (required)”
  - Botão: “Copy”
- **Create a version of your own**
  - Campo: “Identifier”
  - Lista: “Inherit from”
  - Campo: “Description”
  - Campo: “Where do these values come from? (required)”
  - Botão: “Create version”
  - Download: “Download CSV”
- **Corrections to take back to the workbook and the base**
  - Download: “Download corrections (CSV)”
  - Atalho → T18 · Vehicle life

**Tabelas lidas:** D04_UserEFVersion, D19_EFChangeLog, P09_Material, P10_EFVersion (a tela carrega a base inteira pelo `core.loader`; listadas as tabelas que ela usa)

**Tabelas gravadas:** D04_UserEFVersion, D05_UserEmissionFactor, D19_EFChangeLog

**Comparação com o protótipo — segue o protótipo com acréscimos**

| | |
|---|---|
| No protótipo | Fatores por material, comparação de versões, fonte e cobertura, criação de versão do usuário. |
| Acrescentado no aplicativo | Origem por lista com bloqueio das Publicadas (18/11); aba de histórico; exportação das correções para levar à planilha e à base; confirmação explícita de zero. |
| Do protótipo, ainda não no aplicativo | — |

**Referências:** B1_T15_FatoresDeEmissao_20261120a; docs/09 (D19).

#### T46

**T46 · Battery and assembly** · menu Auxiliary Data · arquivo `pages/T46_Battery_assembly.py` (114 linhas)

**Finalidade.** Registro de baterias e montagem usado pelo cálculo: composição dos modelos de bateria, energia por versão de montagem, baterias genéricas e cópias do usuário (UB- e UA-).

| Aplicativo (02/12/2026) | Protótipo revisado (16/11/2026) |
|---|---|
| ![T46 no aplicativo](interface/catalogo/aplicativo/T46.jpg) | ![T46 no protótipo](interface/catalogo/prototipo/T46.jpg) |

**Blocos e controles** (na ordem do código)

  - Campo: “Your name”
- Abas: *Batteries · Assembly · Generic batteries · Your copies*
  - Opção: “Method”
  - Lista: “Composition of”
  - Lista: “Energy of version”
  - Campo: “Identifier (starts with UB-)”
  - Lista: “Copy from”
  - Campo: “Name”
  - Botão: “Create battery copy”
  - Campo: “Identifier (starts with UA-)”
  - Botão: “Create assembly copy”
  - Lista: “Edit battery copy”
  - Botão: “Save battery shares”
  - Atalho → T04 · Selected Parameters

**Tabelas lidas:** D15_UserBatteryModel, D16_UserBatteryShare, D17_UserAssemblyVersion, P09_Material, P19_BatteryModel, P20_BatteryMaterialShare, P21_AssemblyProcess, P22_AssemblyEnergy, P23_AssemblyParamVersion, P58_GenericBatteryModel (a tela carrega a base inteira pelo `core.loader`; listadas as tabelas que ela usa)

**Tabelas gravadas:** D15_UserBatteryModel, D16_UserBatteryShare, D17_UserAssemblyVersion, D18_UserAssemblyEnergy

**Comparação com o protótipo — segue o protótipo com acréscimos**

| | |
|---|---|
| No protótipo | Registro de baterias e montagem. |
| Acrescentado no aplicativo | Abas Batteries, Assembly, Generic batteries e Your copies; método de avaliação da bateria. |
| Do protótipo, ainda não no aplicativo | — |

**Referências:** B1_T46_BateriaEMontagem_20261119a; docs/09 (D15–D18).

#### T48

**T48 · Parameter review** · menu Auxiliary Data · arquivo `pages/T48_Parameter_review.py` (433 linhas)

**Finalidade.** Painel de parâmetros do bloco Expert com a revisão periódica da literatura: faixas, recomendações, fontes, alertas, notas e histórico; o Master aceita sugestões de régua e edita valores adotados com fonte.

![T48 no aplicativo](interface/catalogo/aplicativo/T48.jpg)

**Blocos e controles** (na ordem do código)

- Painel recolhível: *Suggestions to accept (…)*
  - Botão: “Accept”
  - Botão: “Undo”
  - Botão: “Undo acceptance”
  - Botão: “Accept suggested ruler”
- **Adopted value**
  - Chave: “Enable editing of the adopted values”
  - Campo: “New value”
  - Número: “New value”
  - Campo: “Source of the value (required)”
  - Botão: “Apply change”
  - Botão: “Restore catalogue value”
  - Indicador: “Parameters”
  - Indicador: “Battery”
  - Indicador: “Combustion engines”
  - Indicador: “Distinct sources”
  - Indicador: “Alerts”
  - Indicador: “Adjustments”
- Painel recolhível: *New developments (… · baseline …)*
  - Campo: “Search”
  - Lista: “Block”
  - Opção: “Filter”
- **Reading notes**
- **Revision history**
- **Parameter detail**
  - Lista: “Parameter”
  - Botão: “Open in Selected Parameters”

**Tabelas lidas:** D06_Analysis, D08_ControlParamValue, P30_ControlParam, P64_ParamRevision, P65_ParamRevisionSource, P66_ParamAlert, P67_ParamAlertParam, P68_ParamReviewNote, P69_ParamRangeAccept

**Tabelas gravadas:** D08_ControlParamValue, P69_ParamRangeAccept

**Comparação com o protótipo — nova, sem protótipo**

| | |
|---|---|
| No protótipo | — |
| Acrescentado no aplicativo | Tela inteira (21/11), a partir do artefato “I3et Parametros Expert”. |
| Do protótipo, ainda não no aplicativo | — |

**Referências:** EspecificacaoPainelDeParametros_20261121h; docs/09 (P64–P69).

#### T39

**T39 · PBEV INMETRO import** · menu Auxiliary Data · arquivo `pages/T39_PBEV_import.py` (276 linhas) · **só Master**

**Finalidade.** Só para o Master: a biblioteca do PBEV INMETRO (as tabelas gravadas na base, uma adotada no aplicativo), a tabela escolhida no modo compacto ou com todas as colunas, a associação de cada veículo de mercado a um registro da tabela e a importação de uma tabela nova (PDF do Inmetro), comparada com a escolhida e gravada na biblioteca.

| Aplicativo (02/12/2026) | Protótipo revisado (16/11/2026) |
|---|---|
| ![T39 no aplicativo](interface/catalogo/aplicativo/T39.jpg) | ![T39 no protótipo](interface/catalogo/prototipo/T39.jpg) |

**Blocos e controles** (na ordem do código)

- **PBEV INMETRO library**
  - Lista: “PBEV INMETRO table”
  - Botão: “Adopt this table in the application”
- Painel recolhível: *Edit the title of this table*
  - Campo: “Title”
  - Botão: “Save title”
  - Caixa: “Show all columns”
  - Campo: “Filter by brand or model”
- **Market vehicles × records of this table**
  - Caixa: “Only vehicles with an alert or without a record”
  - Botão: “Recommend records for the … vehicles without association”
  - Lista: “Market vehicle”
  - Caixa: “List records of any propulsion type”
  - Lista: “PBEV INMETRO record (most similar first)”
  - Campo: “Note (optional)”
  - Botão: “Save association”
- **Import a new PBEV INMETRO table**
  - Importação de arquivo: “PBEV INMETRO table (PDF from Inmetro)”
  - Número: “Year”
  - Campo: “Version (as published by Inmetro)”
  - Campo: “Edition ID”
  - Botão: “Save to the library”
  - Indicador: “Records in the file”
  - Indicador: “Added”
  - Indicador: “Removed”
  - Indicador: “Energy use changed”
- Abas: *All records in the file · Added · Removed · Changed*

**Tabelas lidas:** P26_MarketVehicle, P28_PBEVRecord, P36_PBEVEdition, P55_PBEVRecordValue, P73_PBEVAssociation, P74_AdoptedEdition

**Tabelas gravadas:** P28_PBEVRecord, P36_PBEVEdition, P48_MarketSalesEdition, P55_PBEVRecordValue, P73_PBEVAssociation, P74_AdoptedEdition

**Comparação com o protótipo — segue o protótipo com acréscimos**

| | |
|---|---|
| No protótipo | Importação do PBEV e edições publicadas. |
| Acrescentado no aplicativo | Leitura direta do PDF do Inmetro (22/11); biblioteca com título editável e tabela adotada no aplicativo (P74, 06/12); seis colunas ou todas; associação veículo de mercado × registro (P73): sugestão por semelhança entre registros de propulsão compatível, recomendação a partir da tabela adotada com alerta, escolha do Master (03/12); quadro de adicionados, removidos e alterados com o consumo da base e do arquivo. |
| Do protótipo, ainda não no aplicativo | — |

**Referências:** EspecificacaoB2_ImportacoesEVeiculos_20261206a; docs/11 (4f).

#### T40

**T40 · FENABRAVE import** · menu Auxiliary Data · arquivo `pages/T40_FENABRAVE_import.py` (287 linhas) · **só Master**

**Finalidade.** Só para o Master: a biblioteca de boletins da FENABRAVE (P48, P47), com a série de cada ano e o boletim adotado no aplicativo, e a importação de um boletim novo, com divisão por motorização, conferência dos totais e gravação da edição.

| Aplicativo (02/12/2026) | Protótipo revisado (16/11/2026) |
|---|---|
| ![T40 no aplicativo](interface/catalogo/aplicativo/T40.jpg) | ![T40 no protótipo](interface/catalogo/prototipo/T40.jpg) |

**Blocos e controles** (na ordem do código)

- **Editions in the reference base**
- **Select a bulletin to view or adjust**
  - Lista: “Bulletin”
  - Botão: “Adopt … in the application”
  - Botão: “Adopt … as the weighting of its year”
- Abas: *All models · Adjusted by the author · Adjust the units of this bulletin*
  - Botão: “Save adjusted units to this bulletin”
- **Match a new bulletin**
  - Importação de arquivo: “FENABRAVE bulletin (PDF or text)”
  - Lista: “Table”
  - Opção: “Show”
- **Not in the Market Vehicle list**
  - Caixa: “Select all”
  - Botão: “Include in the Market Vehicle list”
- Painel recolhível: *Pending vehicles (…): parameters not filled in yet*
- **Split by powertrain**
  - Caixa: “Only models with more than one powertrain”
  - Campo: “Edition ID”
  - Caixa: “Adopt this edition (use it as the weighting for the reference vehicles)”
  - Botão: “Save edition to the reference base”
  - Download: “Export this split to Excel”

**Tabelas lidas:** P26_MarketVehicle, P47_MarketSales, P48_MarketSalesEdition, P74_AdoptedEdition

**Tabelas gravadas:** P26_MarketVehicle, P47_MarketSales, P48_MarketSalesEdition, P74_AdoptedEdition

**Comparação com o protótipo — segue o protótipo com acréscimos**

| | |
|---|---|
| No protótipo | Importação da FENABRAVE e edições publicadas. |
| Acrescentado no aplicativo | Divisão de cada modelo por motorização com origem (Reported, Previous, PBEV, Master, Base); quadro boletim × adotado por classe; modelos fora do catálogo incluídos como pendentes; boletim adotado no aplicativo (P74, 06/12); exportação em Excel. |
| Do protótipo, ainda não no aplicativo | Editor do boletim (corrigir valores, religar, excluir e inserir linhas), planejado no Monday. |

**Referências:** EspecificacaoB2_ImportacoesEVeiculos_20261206a; docs/12 (roteiro de teste).

#### T42

**T42 · Concept vehicles and weighted references** · menu Auxiliary Data · arquivo `pages/T42_Weighted_references.py` (147 linhas) · **só Master**

**Finalidade.** Veículos de referência ponderados por categoria (C33), com os segmentos que compõem cada referência, os níveis de cobertura do mercado e a comparação com a planilha.

| Aplicativo (02/12/2026) | Protótipo revisado (16/11/2026) |
|---|---|
| ![T42 no aplicativo](interface/catalogo/aplicativo/T42.jpg) | ![T42 no protótipo](interface/catalogo/prototipo/T42.jpg) |

**Blocos e controles** (na ordem do código)

  - Lista: “Sales year (FENABRAVE)”
  - Indicador: “Six reference segments”
  - Indicador: “Top 50 + top 50 (FENABRAVE)”
  - Indicador: “Market total, 2025 (FENABRAVE)”
  - Indicador: “Segments / market”
- **Licensed units by design group and powertrain**
  - Download: “Export comparison to Excel (Excel model × recalculation)”
  - Lista: “Category”
- **Segments**
  - Botão: “Save segments (master)”
  - Botão: “Restore the Excel model's segments”
  - Lista: “Powertrain of the reference”
- **Market vehicles closest to the weighted reference**
- **Weighted parameters**
- **Vehicles in the segments**

**Tabelas lidas:** P26_MarketVehicle, P27_MarketVehicleParam, P29_VehicleCategory, P47_MarketSales, P48_MarketSalesEdition, P54_MarketParam, P59_EquationConstant, P60_FleetLicensingTotal, P70_ReferenceSegment, P74_AdoptedEdition

**Tabelas gravadas:** P70_ReferenceSegment

**Comparação com o protótipo — segue o protótipo com acréscimos**

| | |
|---|---|
| No protótipo | Referências SELEÇÃO da planilha. |
| Acrescentado no aplicativo | Três níveis de cobertura (referências, ranking 50+50, total FENABRAVE); segmentos editáveis pelo Master com restauração; veículos de mercado mais próximos da referência; exportação Excel planilha × recálculo. |
| Do protótipo, ainda não no aplicativo | Aba “My concept vehicles” (veículos-conceito do usuário). |

**Referências:** EspecificacaoB2_ImportacoesEVeiculos_20261206a; docs/11.

#### T19

**T19 · Test cycles** · menu Auxiliary Data · arquivo `pages/T19_Test_cycles.py` (64 linhas)

**Finalidade.** Ciclos de teste do M3 (NBR 6601 urbano e rodoviário, EPA, NEDC, WLTC): perfil de velocidade segundo a segundo, normas com os pesos urbano/rodoviário e estatísticas de cada ciclo.

| Aplicativo (02/12/2026) | Protótipo revisado (16/11/2026) |
|---|---|
| ![T19 no aplicativo](interface/catalogo/aplicativo/T19.jpg) | ![T19 no protótipo](interface/catalogo/prototipo/T19.jpg) |

**Blocos e controles** (na ordem do código)

- Abas: *Cycle profile · Norms and weights · Statistics*
  - Lista: “Test cycle”
  - Download: “Download second-by-second CSV”
  - Atalho → T20 · Performance parameters
  - Atalho → T22 · Energy results

**Tabelas lidas:** P37_TestCycle, P38_TestCyclePoint, P39_TestNorm

**Tabelas gravadas:** nenhuma (somente consulta)

**Comparação com o protótipo — simplificada em relação ao protótipo**

| | |
|---|---|
| No protótipo | Metadados, perfil de velocidade e aceleração, catálogo de ciclos, ponderação do consumo combinado e rastreabilidade. |
| Acrescentado no aplicativo | Download do ciclo segundo a segundo em CSV; ligação direta às telas T20 e T22. |
| Do protótipo, ainda não no aplicativo | Importação de ciclos do usuário e intervalos de origem editáveis. |

**Referências:** EspecificacaoB3_EnergiaEDimensionamento_20261206d; docs/15 (P37–P39).

#### T20

**T20 · Performance parameters** · menu Auxiliary Data · arquivo `pages/T20_Performance_parameters.py` (80 linhas)

**Finalidade.** Parâmetros de desempenho e energia do M3 e do dimensionamento (P30, seções do M3), agrupados por tema: resistência ao rolamento, combustão, tração elétrica, recarga e bateria, auxiliares, massa de operação e ciclos.

| Aplicativo (02/12/2026) | Protótipo revisado (16/11/2026) |
|---|---|
| ![T20 no aplicativo](interface/catalogo/aplicativo/T20.jpg) | ![T20 no protótipo](interface/catalogo/prototipo/T20.jpg) |

**Blocos e controles** (na ordem do código)

- Painel recolhível: *… (…)*
- Painel recolhível: *Other M3 parameters (…)*
  - Atalho → T04 · Selected Parameters
  - Atalho → T21 · Powertrain architecture

**Tabelas lidas:** D06_Analysis, D08_ControlParamValue, P30_ControlParam

**Tabelas gravadas:** nenhuma (somente consulta)

**Comparação com o protótipo — segue o protótipo com acréscimos**

| | |
|---|---|
| No protótipo | Coeficientes de desempenho, fator de massa rotativa, conjunto de parâmetros do usuário e fronteiras do cálculo. |
| Acrescentado no aplicativo | Massa de operação em dois métodos (carga de ensaio da norma ou motorista + combustível pelo tanque, 06/12); valores alterados pelo usuário destacados e editados pela T04. |
| Do protótipo, ainda não no aplicativo | Gravação de um conjunto de parâmetros nomeado (“Create user set”) dentro da própria tela. |

**Referências:** docs/15 §§4–6; regras I63–I70.

#### T21

**T21 · Powertrain architecture** · menu Auxiliary Data · arquivo `pages/T21_Powertrain_architecture.py` (72 linhas)

**Finalidade.** Arquitetura de cada motorização (ICEV, HEV, SHEV, PHEV, SPHEV, BEV): caminho da energia, matriz de componentes, rendimentos e regras de dimensionamento usadas pelo M3 e pelo M4.

| Aplicativo (02/12/2026) | Protótipo revisado (16/11/2026) |
|---|---|
| ![T21 no aplicativo](interface/catalogo/aplicativo/T21.jpg) | ![T21 no protótipo](interface/catalogo/prototipo/T21.jpg) |

**Blocos e controles** (na ordem do código)

- Abas: *Energy path · Component matrix · Sizing rules*
  - Opção: “Powertrain”
  - Atalho → T20 · Performance parameters
  - Atalho → T23 · Power sizing
  - Atalho → T03 · Project Configuration

**Tabelas lidas:** P40_PowertrainSystem

**Tabelas gravadas:** nenhuma (somente consulta)

**Comparação com o protótipo — segue o protótipo com acréscimos**

| | |
|---|---|
| No protótipo | Configuração da arquitetura, fatores padrão de potência combinada e matriz de componentes por motorização. |
| Acrescentado no aplicativo | Fórmulas de dimensionamento escritas por motorização, com as células da planilha de origem (M4 U52:U87; M3 F5:F14, AD5:AD14); capacidade do tanque (P40). |
| Do protótipo, ainda não no aplicativo | Edição da arquitetura pelo usuário (fica para a camada de veículos-conceito). |

**Referências:** docs/15 §3 (P40); EspecificacaoB3_EnergiaEDimensionamento_20261206d.

#### T26

**T26 · Fuels and blends** · menu Auxiliary Data · arquivo `pages/T26_Fuels_blends.py` (87 linhas)

**Finalidade.** Energéticos do veículo (P41): conteúdo energético e fator do poço à roda de cada um, com as misturas (gasolina C, diesel B, gás veicular) calculadas a partir dos componentes; construtor de mistura e prévia da contribuição do uso.

| Aplicativo (02/12/2026) | Protótipo revisado (16/11/2026) |
|---|---|
| ![T26 no aplicativo](interface/catalogo/aplicativo/T26.jpg) | ![T26 no protótipo](interface/catalogo/prototipo/T26.jpg) |

**Blocos e controles** (na ordem do código)

- Abas: *Catalogue · Blend builder · Use-phase contribution*
  - Download: “Download catalogue (CSV)”
  - Lista: “Blend”
  - Controle: “Renewable share by volume (parameter …)”
  - Indicador: “Blend energy content (MJ/…)”
  - Indicador: “Blend WTW (g CO₂e/MJ)”
  - Lista: “Fuel”
  - Número: “Energy at the tank (MJ/km)”
  - Indicador: “Use-phase contribution (g CO₂e/km)”
  - Atalho → T27 · Fuel emission factors
  - Atalho → T04 · Selected Parameters

**Tabelas lidas:** D06_Analysis, D08_ControlParamValue, P30_ControlParam, P41_VehicleFuel

**Tabelas gravadas:** nenhuma (somente consulta)

**Comparação com o protótipo — segue o protótipo com acréscimos**

| | |
|---|---|
| No protótipo | Catálogo de referência, construtor de mistura, prévia da contribuição de uso e procedência. |
| Acrescentado no aplicativo | Valores adotados na análise escolhida (ou os de referência, sem projeto); parâmetro de cada valor; download CSV. |
| Do protótipo, ainda não no aplicativo | Gravar um rascunho de mistura na própria tela (o teor da análise é editado na T04). |

**Referências:** EspecificacaoB4_UsoECicloDeVida_20261206b; docs/17 (P41).

#### T27

**T27 · Fuel emission factors** · menu Auxiliary Data · arquivo `pages/T27_Fuel_emission_factors.py` (78 linhas)

**Finalidade.** Fatores do poço à roda dos energéticos: referência e adotado na análise, comparação com a série 'FE Fuels' da planilha (P75, sem uso no cálculo) e avisos de fronteira (WTT/TTW, carbono biogênico, uso da terra, GWP).

| Aplicativo (02/12/2026) | Protótipo revisado (16/11/2026) |
|---|---|
| ![T27 no aplicativo](interface/catalogo/aplicativo/T27.jpg) | ![T27 no protótipo](interface/catalogo/prototipo/T27.jpg) |

**Blocos e controles** (na ordem do código)

- Abas: *WTW factors · Source comparison · Accounting boundaries*
  - Atalho → T26 · Fuels and blends
  - Atalho → T04 · Selected Parameters

**Tabelas lidas:** D06_Analysis, D08_ControlParamValue, P30_ControlParam, P41_VehicleFuel, P75_FuelFactorReference

**Tabelas gravadas:** nenhuma (somente consulta)

**Comparação com o protótipo — simplificada em relação ao protótipo**

| | |
|---|---|
| No protótipo | Fatores WTW, fronteiras, comparação de fontes e procedência da versão. |
| Acrescentado no aplicativo | Origem de cada valor adotado; fator do anidro como razão do hidratado (F100R). |
| Do protótipo, ainda não no aplicativo | Conjunto de fatores do usuário com nome próprio e metadados (período, cobertura, GWP): hoje a versão do usuário é a própria análise, editada na T04. |

**Referências:** docs/17 (P41, P75); docs/05f (B4-DIV-06).

#### T29

**T29 · Load point shifting** · menu Auxiliary Data · arquivo `pages/T29_Load_point_shifting.py` (85 linhas)

**Finalidade.** Eficiência do motor a combustão por família (flex compacto, flex, diesel) no ICEV, HEV e PHEV, com os fatores LPS e a equivalência BSFC escalar.

| Aplicativo (02/12/2026) | Protótipo revisado (16/11/2026) |
|---|---|
| ![T29 no aplicativo](interface/catalogo/aplicativo/T29.jpg) | ![T29 no protótipo](interface/catalogo/prototipo/T29.jpg) |

**Blocos e controles** (na ordem do código)

- Painel recolhível: *What load point shifting means*
- Abas: *Efficiency chain · BSFC equivalence*
  - Atalho → T20 · Performance parameters
  - Atalho → T04 · Selected Parameters

**Tabelas lidas:** D06_Analysis, D08_ControlParamValue, P30_ControlParam, P41_VehicleFuel

**Tabelas gravadas:** nenhuma (somente consulta)

**Comparação com o protótipo — segue o protótipo com acréscimos**

| | |
|---|---|
| No protótipo | Cadeia de eficiência ICEV → HEV → PHEV, parâmetros LPS, efeito na energia e inspeção BSFC. |
| Acrescentado no aplicativo | Figura ilustrativa do mapa de BSFC e do deslocamento do ponto de operação (como a Figura 2.2 da tese); HEV e PHEV sempre calculados pelos fatores LPS, como na planilha; poder calorífico em MJ/kg pela densidade do combustível. |
| Do protótipo, ainda não no aplicativo | Tabela de eficiência por características do motor e faixa de potência (P43), para quando houver dados. |

**Referências:** docs/17 (I77).

#### T30

**T30 · Battery degradation** · menu Auxiliary Data · arquivo `pages/T30_Battery_degradation.py` (58 linhas)

**Finalidade.** Degradação da bateria como o modelo a representa: fatores médios de capacidade utilizável (BEV, PHEV), vida da bateria × vida do veículo e reposição (T16); cenário de SOH só ilustrativo.

| Aplicativo (02/12/2026) | Protótipo revisado (16/11/2026) |
|---|---|
| ![T30 no aplicativo](interface/catalogo/aplicativo/T30.jpg) | ![T30 no protótipo](interface/catalogo/prototipo/T30.jpg) |

**Blocos e controles** (na ordem do código)

- Abas: *Source assumptions · SOH scenario (illustrative)*
  - Indicador: “Battery life ÷ vehicle life”
  - Número: “Initial SOH (%)”
  - Número: “Final SOH (%)”
  - Número: “Scenario distance (km)”
  - Atalho → T24 · Battery sizing
  - Atalho → T16 · Maintenance

**Tabelas lidas:** D06_Analysis, D08_ControlParamValue, P30_ControlParam

**Tabelas gravadas:** nenhuma (somente consulta)

**Comparação com o protótipo — segue o protótipo com acréscimos**

| | |
|---|---|
| No protótipo | Premissas de origem, cenário SOH linear, limiar de reposição e procedência. |
| Acrescentado no aplicativo | Valores adotados na análise; ligação com a T24 e a T16. |
| Do protótipo, ainda não no aplicativo | Limiar de SOH com contagem de reposições (o protótipo também não aplica ao resultado). |

**Referências:** docs/17; EspecificacaoB4, §1.5.

#### T33

**T33 · Lightweight materials** · menu Auxiliary Data · arquivo `pages/T33_Lightweight_materials.py` (104 linhas)

**Finalidade.** Biblioteca dos 45 materiais da aba 3-LWP (propriedades, MSR, CO₂e, custo, fontes e revisão) e o mapa dos materiais de carroceria e chassi usado na T32.

| Aplicativo (02/12/2026) | Protótipo revisado (16/11/2026) |
|---|---|
| ![T33 no aplicativo](interface/catalogo/aplicativo/T33.jpg) | ![T33 no protótipo](interface/catalogo/prototipo/T33.jpg) |

**Blocos e controles** (na ordem do código)

- Abas: *Substitutes used on T32 · Library · Sources and review*
  - Lista: “Material type”
  - Campo: “Search”
  - Download: “Download library (CSV)”
  - Lista: “Material”
  - Atalho → T32 · Lightweighting
  - Atalho → T15 · Emission factors

**Tabelas lidas:** D06_Analysis, D08_ControlParamValue, P09_Material, P30_ControlParam, P44_LightweightMaterial, P76_LightweightMaterialMap

**Tabelas gravadas:** nenhuma (somente consulta)

**Comparação com o protótipo — segue o protótipo com acréscimos**

| | |
|---|---|
| No protótipo | Razão de massa adotada, fator de GEE e custo de matéria-prima dos substitutos, com a fonte. |
| Acrescentado no aplicativo | Biblioteca completa com filtro e busca, gráfico densidade × resistência, fontes e situação da revisão de cada material. |
| Do protótipo, ainda não no aplicativo | Edição na própria tela (os valores usados se editam na T32 e na T04). |

**Referências:** docs/19 (P44, P76).

### Menu Help and export

#### T07

**T07 · Equations & glossary** · menu Help and export · arquivo `pages/T07_Equations_and_glossary.py` (19 linhas)

**Finalidade.** Equações (Documento 1) e glossário português–inglês dos rótulos das telas.

| Aplicativo (02/12/2026) | Protótipo revisado (16/11/2026) |
|---|---|
| ![T07 no aplicativo](interface/catalogo/aplicativo/T07.jpg) | ![T07 no protótipo](interface/catalogo/prototipo/T07.jpg) |

**Blocos e controles** (na ordem do código)

- Abas: *Glossary · Equations (Document 1)*

**Tabelas lidas:** —

**Tabelas gravadas:** nenhuma (somente consulta)

**Comparação com o protótipo — simplificada em relação ao protótipo**

| | |
|---|---|
| No protótipo | Equações e glossário. |
| Acrescentado no aplicativo | — |
| Do protótipo, ainda não no aplicativo | Índice de equações por módulo (M1-01, M1-02…), fichas por símbolo e convenções do modelo (fronteiras, unidades, versões). |

**Referências:** docs/glossario.md; docs/01.

#### T08

**T08 · Export** · menu Help and export · arquivo `pages/T08_Export.py` (68 linhas)

**Finalidade.** Exportação de uma rodada (JSON canônico, Excel, CSV e relatório HTML) e do projeto inteiro (JSON), seguindo o formato da T47.

| Aplicativo (02/12/2026) | Protótipo revisado (16/11/2026) |
|---|---|
| ![T08 no aplicativo](interface/catalogo/aplicativo/T08.jpg) | ![T08 no protótipo](interface/catalogo/prototipo/T08.jpg) |

**Blocos e controles** (na ordem do código)

- **A run**
  - Lista: “Run”
  - Download: “Download run (JSON)”
- **The run as tables and report**
  - Botão: “Prepare Excel, CSV and report”
  - Download: “Excel (.xlsx)”
  - Download: “CSV (.zip)”
  - Download: “Report (.html)”
- **The project**
  - Download: “Download project (JSON)”

**Tabelas lidas:** D01_Vehicle, D02_EvaluationAlternative, D03_VehicleParamValue, D06_Analysis, D07_AnalysisVehicle, D08_ControlParamValue, D09_Run, D12_CombinedPowerOverride, M00_BaseInfo, P51_OutputIndicator, R45_PowertrainSummary

**Tabelas gravadas:** nenhuma (somente consulta)

**Comparação com o protótipo — segue o protótipo com acréscimos**

| | |
|---|---|
| No protótipo | Escolha de formatos, convenção do CSV e área de download. |
| Acrescentado no aplicativo | Formato de exibição da T47 aplicado às tabelas e ao relatório. |
| Do protótipo, ainda não no aplicativo | Prévia do pacote e quadro “Validation & precision”. |

**Referências:** docs/04 §6; docs/06 §8 (T08).

#### T47

**T47 · Display format** · menu Help and export · arquivo `pages/T47_Display_format.py` (88 linhas)

**Finalidade.** Formato de exibição: casas decimais por grandeza, unidades, notação científica e separadores, gravado no projeto (D22) e usado por todas as telas e relatórios.

![T47 no aplicativo](interface/catalogo/aplicativo/T47.jpg)

**Blocos e controles** (na ordem do código)

  - Opção: “Profile”
- **Decimals by quantity**
- **Units and notation**
  - Lista: “Mass”
  - Lista: “GHG emissions”
  - Lista: “Shares”
  - Número: “Scientific notation below (0 = never)”
- **Separators**
  - Lista: “Decimal”
  - Lista: “Thousands”
  - Lista: “CSV field separator”
  - Caixa: “Round the numbers in the CSV export too”
- **Preview**
  - Botão: “Save format”

**Tabelas lidas:** —

**Tabelas gravadas:** D22_FormatSetting

**Comparação com o protótipo — nova, sem protótipo**

| | |
|---|---|
| No protótipo | — |
| Acrescentado no aplicativo | Tela inteira (20–21/11). |
| Do protótipo, ainda não no aplicativo | — |

**Referências:** docs/09 (D22); decisões de 20–21/11.
