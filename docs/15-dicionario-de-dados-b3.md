# Dicionário de Dados — Bloco B3 (esquema 0.13)
## Passo 2 do método para o B3: base e esquema

06/12/2026 · versão c (massa adicional separada; integração com a rodada, §9) · Complementa `11-dicionario-de-dados-b2.md`. Especificação de origem: `EspecificacaoB3_EnergiaEDimensionamento_20261206c.md` (pasta Documentação), com as decisões do autor de 06/12/2026. A definição normativa é o DDL de `core/schema.py` (blocos S17 a S19); este documento explica cada tabela e cada coluna.

Referência de validação: `LCA_LV_i3ET_20261119.xlsx`. Fixtures: `tools/import_cycles.py` (P37 a P40 e parâmetros novos de P30) e `tools/extract_b3_reference.py` (gabarito `tests/fixtures/b3_reference.json`). Carga numa base pronta: `tools/load_b3.py`.

---

## 1. O que o B3 acrescenta

| Bloco | Tabelas | Entram no `ParamBaseHash` |
|---|---|---|
| S17 parâmetros | `P37`, `P38`, `P39`, `P40` e 20 linhas novas em `P30` | Sim (o cálculo os lê) |
| S18 resultados | `C17` a `C22`, por rodada congelada | Não (resultados) |

Próximos números livres depois do B3: P75, D23, C36, R54, I71.

---

## 2. Parâmetros novos em `P30_ControlParam`

Decisão do autor (06/12/2026): todo fator do M3 é **parâmetro escolhido**, editável na T04 e por perfil (`D08`), nunca um valor fixo no código. Treze valores estavam digitados fora do bloco X:Z do Control Panel; entram como linhas de `P30` (arquivo `data/csv/fase_a/P30_ControlParam.energia.csv`), com o código `IDCP` dizendo a guia e a célula de origem. Outros sete não têm célula na planilha: são os da forma separada da massa adicional (§2.1), com `Cell` = "Aplicativo (B3)".

| IDCP | Origem | Nome | Unidade | Padrão |
|---|---|---|---|---|
| `M4W73` | M4 W73 | HEV and SHEV Energy Battery (not sized by range) | kWh | 2,3 |
| `M4P42` | M4 P42 | HEV electric motor power / ICE power | – | 0,5 |
| `M4P67` | M4 P67 | Idle fuel energy per engine displacement | MJ/(h·L) | 16 |
| `M4P78` | M4 P78 | Test load added to vehicle mass (NBR 6601 / FTP-75: 300 lb), same for all powertrains | kg | 136 |
| `M4U75` a `M4Y75` | M4 U75:Y75 | Fuel tank volume: ICEV, HEV, SHEV, PHEV, SPHEV (um parâmetro por motorização; o BEV não tem tanque) | L | 50 |
| `M3E47` | M3 E47 | NBR combined cycle: urban share (NBR 6601) | % | 0,55 |
| `M3E48` | M3 E48 | EPA combined cycle: urban share (FTP-75) | % | 0,55 |
| `M4P160` | M4 P160 | Series hybrid auxiliary systems as a share of the conventional vehicle's | – | 0,8 |
| `CPV35` | Control Panel V35 | Engine displacement threshold (GE Compact below, GE at or above) | L | 1,4 |

### 2.1 Massa adicional em operação: motorista e combustível

Pedido do autor (06/12/2026): separar o motorista e o combustível e torná-los parametrizáveis por motorização. Na planilha, os 136 kg (`M4 P78`) não são uma estimativa de motorista e combustível: são a **carga de ensaio da NBR 6601 (FTP-75), 300 lb para todas as motorizações** (nota da célula R78). O aplicativo oferece as duas formas, escolhidas por `AM_METHOD`:

| Forma | Massa adicional da motorização *p* | Uso |
|---|---|---|
| `Standard` (padrão, decisão do autor) | `M4P78` (136 kg), igual para todas | Paridade com a planilha e com o ensaio do INMETRO |
| `Separate` | `AM_DRIVER` + volume do tanque de *p* (`M4U75`…`M4Y75`; BEV 0) × `AM_FUELFILL` × densidade do combustível considerado (`X19`) | Massa física em operação, diferente por motorização |

| IDCP | Nome | Unidade | Padrão | Fonte |
|---|---|---|---|---|
| `AM_METHOD` | Additional operating mass method (Standard ou Separate) | – | Standard | Decisão do autor |
| `AM_DRIVER` | Driver mass (Separate method), valor único | kg | 75 | UE 2017/1151; decisão do autor |
| `AM_FUELFILL` | Fuel tank fill fraction | % | 0,9 | UE 2017/1151 (**provisório**) |
| `AM_DENS_E100` | Fuel density: Ethanol E100 | kg/L | 0,809 | ANP (**provisório**) |
| `AM_DENS_E30` | Fuel density: Gasoline E30 | kg/L | 0,754 | Valor típico (**provisório**) |
| `AM_DENS_B15` | Fuel density: Diesel B15 | kg/L | 0,84 | ANP (**provisório**) |
| `AM_DENS_GAS` | Fuel density: Gas VMB B0 | kg/Nm³ | 0,74 | Valor típico (**provisório**; o tanque de gás é em Nm³) |

Os valores marcados como provisórios aguardam a confirmação do autor. Com a forma `Standard`, nenhum deles entra na conta.

Os demais fatores do M3 já estavam em `P30` (51 parâmetros `M3`, bloco X:Z do Control Panel). O bloco F:P do painel os repete; o aplicativo tem um só (regra já usada no B1).

---

## 3. `P37_TestCycle` (ciclos de teste)

Um registro por ciclo usado pelas normas. ECE 15 e EUDC não entram sozinhos: são partes do NEDC, e a planilha só os usa na comparação ilustrativa da guia `Test Cycles`.

| Coluna | Tipo | Chave | Obr. | Descrição | Un. |
|---|---|---|---|---|---|
| `IDTC` | TEXT | PK | S | Código do ciclo: NBR6601, NBR7024, FTP75, HWFET, NEDC, WLTC3B | |
| `DsTC` | TEXT | — | S | Nome do ciclo | |
| `Kind` | TEXT | — | S | Tipo: Urban, Road ou Combined | |
| `DurationS` | INTEGER | — | S | Duração, em segundos (número de pontos de `P38`) | s |
| `DistanceKm` | REAL | — | S | Distância do ciclo, soma de v/3,6 + a/2 em todos os segundos (conferência da regra I63) | km |
| `SourceSheet` | TEXT | — | N | Guia de cálculo da planilha de onde a série foi lida (EID-ICEV_…) | |
| `SourceRange` | TEXT | — | N | Intervalo da série na guia de cálculo (colunas C, D e E) | |
| `SpeedSource` | TEXT | — | N | Guia de ciclo de onde a planilha tira a velocidade | |
| `Reference` | TEXT | — | N | Norma ou publicação do ciclo | |
| `NotesTC` | TEXT | — | N | Observações, como a distância gravada na planilha | |

## 4. `P38_TestCyclePoint` (velocidade segundo a segundo)

| Coluna | Tipo | Chave | Obr. | Descrição | Un. |
|---|---|---|---|---|---|
| `IDTC` | TEXT | PK, FK→P37 | S | Ciclo | |
| `Second` | INTEGER | PK | S | Segundo do ciclo, de 1 até `DurationS`, sem lacunas | s |
| `SpeedKmh` | REAL | — | S | Velocidade no início do segundo | km/h |
| `AccelMs2` | REAL | — | S | Aceleração do segundo, gravada como na planilha (coluna E), não recalculada, para a paridade ser exata | m/s² |

## 5. `P39_TestNorm` (normas e composição)

| Coluna | Tipo | Chave | Obr. | Descrição | Un. |
|---|---|---|---|---|---|
| `IDTN` | TEXT | PK | S | Norma: NBR, EPA, NEDC ou WLTC (`P30` `X31` escolhe a ativa) | |
| `IDTC` | TEXT | PK, FK→P37 | S | Ciclo que compõe a norma | |
| `SeqTN` | INTEGER | — | S | Ordem do ciclo na norma (1 = urbano) | |
| `Weight` | REAL | — | S | Peso do ciclo na média da norma, valor de referência da planilha | |
| `WeightIDCP` | TEXT | FK→P30 | N | Parâmetro que dá o peso no projeto (`M3E47`, `M3E48`): o ciclo 1 recebe o valor, o ciclo 2 recebe 1 − valor. Vazio = peso fixo 1 | |
| `DsTN` | TEXT | — | S | Nome da norma | |

**Agregação por norma** (núcleo, bloco CY4): médias (velocidades, acelerações, intensidades, potência média, energias por força) pela média ponderada; máximos e mínimos pelo maior e pelo menor dos ciclos; distância e tempos somados.

## 6. `P40_PowertrainSystem` (regras por motorização)

Só a estrutura: cada coluna `…IDCP` aponta para o parâmetro de `P30` que dá o valor. Nenhum valor numérico fica nesta tabela.

| Coluna | Tipo | Chave | Obr. | Descrição | Un. |
|---|---|---|---|---|---|
| `IDVPT` | TEXT | PK, FK→P12 | S | Motorização | |
| `SeqPS` | INTEGER | — | S | Ordem de apresentação (ICEV, HEV, SHEV, PHEV, SPHEV, BEV, como no M4) | |
| `PathKind` | TEXT | — | S | Caminho da energia: Combustion, Series, PlugInParallel, PlugInSeries ou Electric | |
| `EngineEffRule` | TEXT | — | N | Qual eficiência de motor a combustão usar (ICEV, HEV, PHEV); a tecnologia (GE Compact, GE ou Diesel) sai do combustível e da cilindrada contra `CPV35` | |
| `TransmissionIDCP` | TEXT | FK→P30 | S | Eficiência da transmissão (`X50` CV ou `X62` EV) | |
| `MotorEffIDCP` | TEXT | FK→P30 | N | Eficiência do motor elétrico de tração (`X61`) | |
| `RangeExtenderIDCP` | TEXT | FK→P30 | N | Eficiência do motor a combustão estacionário dos híbridos série (`X51`) | |
| `PlugIDCP` | TEXT | FK→P30 | N | Eficiência da carga na tomada (`X58`) | |
| `RTEIDCP` | TEXT | FK→P30 | N | Eficiência de ida e volta da bateria (`X59`) | |
| `PowerElecIDCP` | TEXT | FK→P30 | N | Eficiência da eletrônica de potência, com o inversor (`X60`) | |
| `GeneratorIDCP` | TEXT | FK→P30 | N | Eficiência do gerador e da retificação (`X52`) | |
| `RBUsageIDCP` | TEXT | FK→P30 | N | Uso da frenagem regenerativa (`X63`) | |
| `UFIDCP` | TEXT | FK→P30 | N | Fator de utilização dos plug-in (`X30`) | |
| `IdleSavingIDCP` | TEXT | FK→P30 | N | Economia de energia em marcha lenta (`F84`, `F85`, `F86`) | |
| `AuxIDCP` | TEXT | FK→P30 | N | Sistemas auxiliares (`X64` CV, `X65` EV) | |
| `RBInEID` | INTEGER | — | S | 1 = a rodada EID usa frenagem regenerativa | |
| `RBInPD` | INTEGER | — | S | 1 = a rodada PD usa frenagem regenerativa (o ICEV não, M3 AD9) | |
| `ICEPowerRule` | TEXT | — | S | Potência do motor a combustão: Reference (a informada do ICEV de referência), Scaled (exigida × folga), FromTraction (motor elétrico ÷ cadeia dos híbridos série) ou None | |
| `EEPowerRule` | TEXT | — | S | Potência do motor elétrico: Scaled, ShareOfICE (motor a combustão × `EEShareIDCP`) ou None | |
| `GenPowerRule` | TEXT | — | S | Gerador: EqualsEE (HEV), EqualsICE (híbridos série) ou None | |
| `EEShareIDCP` | TEXT | FK→P30 | N | Razão motor elétrico / motor a combustão do HEV (`M4P42`) | |
| `BatteryRule` | TEXT | — | S | Bateria: Range (pela autonomia), Parameter (kWh escolhido) ou None | |
| `BatteryRangeIDCP` | TEXT | FK→P30 | N | Autonomia elétrica alvo (`X23` BEV, `X24` PHEV e SPHEV) | |
| `BatteryUsableIDCP` | TEXT | FK→P30 | N | Fator de capacidade utilizável ao longo da vida (`X53` BEV, `X54` PHEV e SPHEV) | |
| `BatteryKWhIDCP` | TEXT | FK→P30 | N | Energia da bateria escolhida (`M4W73`, HEV e SHEV) | |
| `TankVolumeIDCP` | TEXT | FK→P30 | N | Volume do tanque de combustível da motorização (`M4U75` a `M4Y75`; vazio no BEV), usado na forma Separate da massa adicional | |
| `SourceCells` | TEXT | — | N | Células da planilha que a regra reproduz | |
| `NotesPS` | TEXT | — | N | Fórmula do caminho de eficiência e observações | |

---

## 7. Resultados (`C17` a `C22`)

Todas por rodada congelada (`RunID`, `D09`), com o caso (`IDA`, `IDCase` → `D07`), como `C15` e `C16`. `Run`: `EID` (consumo, inclinação 0) ou `PD` (potência, rampa `F36`). Em `C17` e `C18`, `IDTC` vazio = norma agregada.

### `C17_CycleStatistics`

| Coluna | Tipo | Chave | Obr. | Descrição | Un. |
|---|---|---|---|---|---|
| `RunID` | TEXT | PK, FK→D09 | S | Rodada | |
| `IDA` | INTEGER | FK→D07 | S | Análise | |
| `IDCase` | INTEGER | PK, FK→D07 | S | Caso | |
| `IDTN` | TEXT | PK | S | Norma | |
| `IDTC` | TEXT | PK | S | Ciclo; vazio = norma agregada | |
| `Run` | TEXT | PK | S | EID ou PD | |
| `DistanceKm` | REAL | — | N | Distância | km |
| `TotalTimeS` | REAL | — | N | Tempo total | s |
| `IdleTimeS` | REAL | — | N | Tempo parado | s |
| `AvgSpeedKmh` | REAL | — | N | Velocidade média, com as paradas | km/h |
| `AvgDrivingSpeedKmh` | REAL | — | N | Velocidade média em movimento | km/h |
| `MaxSpeedKmh` | REAL | — | N | Velocidade máxima | km/h |
| `AvgAccelMs2` | REAL | — | N | Aceleração média (soma das acelerações ÷ tempo total) | m/s² |
| `MaxAccelMs2` | REAL | — | N | Aceleração máxima | m/s² |
| `AvgDecelMs2` | REAL | — | N | Desaceleração média | m/s² |
| `MaxDecelMs2` | REAL | — | N | Desaceleração máxima | m/s² |

### `C18_TractiveEnergy`

| Coluna | Tipo | Chave | Obr. | Descrição | Un. |
|---|---|---|---|---|---|
| `RunID`, `IDA`, `IDCase`, `IDTN`, `IDTC`, `Run` | | PK | S | Como em `C17` | |
| `KineticTotal` | REAL | — | N | Energia cinética liberada nas desacelerações, por km (M3 linha 31) | MJ/km |
| `KineticToRB` | REAL | — | N | Parte disponível para a frenagem regenerativa (linha 32) | MJ/km |
| `KineticToForces` | REAL | — | N | Parte absorvida pelas forças resistivas (linha 33) | MJ/km |
| `ERegen` | REAL | — | N | Energia recuperada pela frenagem regenerativa (linha 34; negativa) | MJ/km |
| `EEngine5F` | REAL | — | N | Energia no motor pelas cinco forças, sem descontar a cinética (linha 35) | MJ/km |
| `EAero` | REAL | — | N | Parcela da força aerodinâmica (linha 36) | MJ/km |
| `ERolling` | REAL | — | N | Parcela do rolamento (linha 37) | MJ/km |
| `EInertia` | REAL | — | N | Parcela da inércia (linha 38) | MJ/km |
| `EGrade` | REAL | — | N | Parcela da rampa (linha 39) | MJ/km |
| `ETransmission` | REAL | — | N | Perda na transmissão (linha 40) | MJ/km |
| `ENetRequired` | REAL | — | N | Energia líquida exigida no eixo (linha 41) | MJ/km |

### `C19_EnergyIntensity`

| Coluna | Tipo | Chave | Obr. | Descrição | Un. |
|---|---|---|---|---|---|
| `RunID`, `IDA`, `IDCase`, `IDTN`, `Run` | | PK | S | Rodada, caso, norma e rodada EID/PD | |
| `OperatingMassKg` | REAL | — | S | Massa em operação usada: massa do veículo + massa adicional (forma `AM_METHOD`, §2.1) + leveza | kg |
| `EIWheel` | REAL | — | N | Intensidade energética no eixo, com frenagem regenerativa (M3 linha 25) | MJ/km |
| `EIWheelNoRB` | REAL | — | N | Idem, sem frenagem regenerativa (linha 30) | MJ/km |
| `EIFromForces` | REAL | — | N | Intensidade pela velocidade e aceleração médias (linha 26) | MJ/km |
| `MaxPowerKW` | REAL | — | N | Potência máxima no ciclo (linha 27); na rodada PD é a potência exigida | kW |
| `AvgPowerKW` | REAL | — | N | Potência média (linha 28) | kW |
| `AvgPowerFromForcesKW` | REAL | — | N | Potência média pelas médias (linha 29) | kW |
| `RBImpact` | REAL | — | N | Impacto da frenagem regenerativa sobre a eficiência, ƒrb (linha 45) | |
| `PathEfficiency` | REAL | — | N | Eficiência do tanque ou da tomada à roda (M4 linha 60) | |
| `EnergyTankMJkm` | REAL | — | N | Energia exigida do tanque (M4 linha 83) | MJ/km |
| `EnergyPlugMJkm` | REAL | — | N | Energia exigida da tomada (M4 linha 84) | MJ/km |
| `EnergyWeightedMJkm` | REAL | — | N | Energia ponderada pelo fator de utilização (M4 linha 87) | MJ/km |

### `C20_PowerSizing`

| Coluna | Tipo | Chave | Obr. | Descrição | Un. |
|---|---|---|---|---|---|
| `RunID`, `IDA`, `IDCase` | | PK | S | Rodada e caso | |
| `Iteration` | INTEGER | PK | S | Iteração da equalização (a maior é a final) | |
| `IDTN` | TEXT | — | S | Norma usada | |
| `RequiredPowerKW` | REAL | — | N | Potência exigida: máxima da rodada PD (M4 linha 69) | kW |
| `ReferenceMarginFactor` | REAL | — | N | Folga do ICEV de referência: potência informada ÷ potência exigida dele na rampa; calculada a cada rodada (regra I66) | |
| `ICEPowerKW` | REAL | — | N | Potência do motor a combustão (M4 linha 71) | kW |
| `EEPowerKW` | REAL | — | N | Potência do motor elétrico (linha 72) | kW |
| `GeneratorKW` | REAL | — | N | Potência do gerador (linha 74) | kW |
| `CombinedPowerKW` | REAL | — | N | Potência combinada pelos fatores de `P56` (regra da Fase A) | kW |
| `SizingOrigin` | TEXT | — | S | Calculated, ExcelReference ou Manufacturer | |

### `C21_BatterySizing`

| Coluna | Tipo | Chave | Obr. | Descrição | Un. |
|---|---|---|---|---|---|
| `RunID`, `IDA`, `IDCase`, `Iteration` | | PK | S | Como em `C20` | |
| `BatteryRule` | TEXT | — | S | Range, Parameter ou None (de `P40`) | |
| `TargetRangeKm` | REAL | — | N | Autonomia elétrica alvo | km |
| `EnergyPlugMJkm` | REAL | — | N | Energia da tomada usada no dimensionamento | MJ/km |
| `UsableFactor` | REAL | — | N | Fator de capacidade utilizável | |
| `BatteryKWh` | REAL | — | N | Energia da bateria (M4 linha 73) | kWh |
| `ResultRangeKm` | REAL | — | N | Autonomia resultante (M4 linha 76) | km |
| `IDB` | TEXT | — | N | Modelo de bateria associado (P19, D15 ou genérico de P58) | |

### `C22_EqualizationLog`

| Coluna | Tipo | Chave | Obr. | Descrição | Un. |
|---|---|---|---|---|---|
| `RunID`, `IDA`, `IDCase`, `Iteration` | | PK | S | Como em `C20` | |
| `OperatingMassKg` | REAL | — | N | Massa em operação na iteração | kg |
| `ICEPowerKW` | REAL | — | N | Motor a combustão na iteração | kW |
| `EEPowerKW` | REAL | — | N | Motor elétrico na iteração | kW |
| `GeneratorKW` | REAL | — | N | Gerador na iteração | kW |
| `BatteryKWh` | REAL | — | N | Bateria na iteração | kWh |
| `MaxRelChange` | REAL | — | N | Maior variação relativa em relação à iteração anterior, entre massa, potências e bateria | |
| `Status` | TEXT | — | S | Iterating, Converged ou NotConverged (regra I68) | |
| `Tolerance` | REAL | — | N | Tolerância usada (decisão 3: 10⁻⁶ relativa, até 100 iterações) | |

---

## 8. Regras de integridade

- **I63** Cada ciclo de `P38` tem os segundos 1…`DurationS` sem lacunas, velocidade ≥ 0, e a distância é igual a `P37.DistanceKm` (10⁻⁶).
- **I64** Os pesos de cada norma em `P39` somam 1.
- **I65** A rodada PD usa a rampa `F36`; a EID, inclinação 0.
- **I66** A folga do ICEV de referência é calculada a cada rodada (potência informada ÷ potência exigida na rampa); nenhuma folga é fixa.
- **I67** Bateria pela autonomia só com `BatteryRule = Range`; com `Parameter`, o kWh é o do parâmetro escolhido no projeto.
- **I68** A equalização é gravada com a situação da convergência; `NotConverged` aparece nas telas e no relatório.
- **I69** Em EC, o padrão é o dimensionamento calculado; o gravado na planilha fica para comparação.
- **I70** Massa adicional em operação: com `AM_METHOD = Standard`, `M4P78` para todas as motorizações; com `Separate`, `AM_DRIVER` + tanque × enchimento × densidade, com o BEV sem combustível. A forma usada é gravada com a rodada.

Testes: `tests/test_b3_fixtures.py` (I63, I64, P40 e os parâmetros novos; ciclos contra a planilha).

---

## 9. Na rodada (`core/b3_run.py`)

**Fonte do dimensionamento em EC** (decisão 2 do autor; `cfg['sizing']` de `analysis.create_ec`, escolhido na T03):

| Escolha | ICEV de referência = SELEÇÃO da categoria | Outro ICEV de referência |
|---|---|---|
| `Calculated` (padrão) | REF `ExcelReference`; as cinco equalizadas `Calculated` | REF `Manufacturer`; as cinco `Calculated` |
| `ExcelReference` | as seis `ExcelReference` (como até a 0.12) | REF `Manufacturer`; as cinco `Pending` |

O projeto de exemplo continua sendo o modelo em Excel: usa `ExcelReference`.

**Parâmetros dos casos `Calculated` com outro ICEV de referência:** os da motorização vêm da configuração gravada da categoria (P52, `MV_AUX`). Os de carroceria e geometria (`BODY_IDVP`: IDVP 6 a 14, 27 e 28) vêm do veículo de referência (P27): conferido nas 36 configurações gravadas, esses parâmetros são iguais nas seis motorizações de cada categoria. Potências e bateria (IDVP 2, 3, 31 e 5) vêm da equalização.

**Instantâneo da rodada** (`D09.InputSnapshot`, chave `b3`):
- norma: `D06.TestNorm`;
- coeficientes de estrada de cada motorização (IDMP 55 δ, 49 fr, 48 Cd, 50 área frontal): na configuração gravada, os de cada configuração (P52, `MV_AUX`), como a planilha, em que a área do ICEV difere da dos demais; com outro ICEV, os do veículo de referência (P27) para as seis;
- cilindrada (IDMP 52) e potência informada do ICEV de referência;
- tolerância 10⁻⁶ e limite de 100 passadas.

Os parâmetros de `P30` já estão no instantâneo (`control_params`).

**Execução** (`run._compute_cases`): calcula os casos com os parâmetros iniciais, usa as massas resultantes (mais a massa adicional, I70) como ponto de partida da equalização (`core/equalization.py`) e refaz os casos `Calculated` com o dimensionamento final. A rodada grava `C17` a `C22` (`b3_run.write`):
- `C17` e `C18` por norma (`IDTC` vazio) e por ciclo da norma;
- `C19` da rodada EID e da PD;
- `C20`, `C21` e `C22` uma linha por passada.

**Conferência** (`tests/test_project_analysis_run.py`, `tests/test_equalization.py`):
- EC da A0 com a regra de paridade: as cinco calculadas dão as massas e potências gravadas pela planilha. Partindo delas, a primeira passada já converge.
- Com outro ICEV de referência: as seis convergem, e todas as linhas de `C20` têm a mesma folga.

---

## 10. Telas (passo 5)

| Tela | Menu | Lê | O que mostra |
|---|---|---|---|
| T19 Test cycles | Auxiliary Data | P37 a P39 | Velocidade e aceleração segundo a segundo, normas com os pesos, estatísticas; CSV. Abre sem projeto |
| T20 Performance parameters | Auxiliary Data | P30, D08 | Parâmetros do M3 por grupo, com o valor de referência e o adotado na análise; edição na T04 |
| T21 Powertrain architecture | Auxiliary Data | P40 | Caminho da energia, fórmula da eficiência, matriz de componentes e regras de potência e de bateria. Abre sem projeto |
| T22 Energy results | Results | C18, C19 | Intensidade energética (EID e PD), energia por força, perfil segundo a segundo refeito com as entradas congeladas; CSV |
| T23 Power sizing | Results | C20, P52 | Folga do ICEV de referência, potências por componente, comparação com o gravado na planilha |
| T24 Battery sizing | Results | C21 | Regra, autonomia alvo, kWh, autonomia resultante |
| T25 Equalization | Results | C22 | Situação da convergência, passadas, dimensionamento final, registro por passada e gráficos; CSV |
| T44 Autonomy sweep | Results | instantâneo da rodada | Refaz a equalização com a autonomia do BEV (X23) ou dos plug-in (X24) em vários valores; kWh, massa, potência e GEE de fabricação; nada é gravado |

As telas de resultado só mostram dados de rodadas com a equalização calculada. Sem essas rodadas, explicam como obtê-las (T03 e T41).
