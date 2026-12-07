# Dicionário de Dados — Bloco B4 (esquema 0.14)
## Passo 2 do método para o B4: base e esquema

06/12/2026 · versão a · Complementa `15-dicionario-de-dados-b3.md`. Especificação de origem: `EspecificacaoB4_UsoECicloDeVida_20261206b.md` (pasta Documentação), com as decisões do autor de 06/12/2026. A definição normativa é o DDL de `core/schema.py` (blocos S20 a S22); este documento explica cada tabela e cada coluna.

Referência de validação: `LCA_LV_i3ET_20261119.xlsx`. Fixtures: `tools/import_use_phase.py` (P41, P42, P75 e parâmetros novos de P30). Carga numa base pronta: `tools/load_b4.py`.

---

## 1. O que o B4 acrescenta

| Bloco | Tabelas | Entram no `ParamBaseHash` |
|---|---|---|
| S20 parâmetros | `P41`, `P42`, `P75` e 5 linhas novas em `P30` | Sim (o cálculo os lê) |
| S21 resultados | `C23` a `C27`, por rodada congelada | Não (resultados) |

`P24_EnergyCarrier` e `P25_FuelEmissionFactor` não mudam: continuam sendo os energéticos e os fatores da **montagem**, ligados às listas de fatores (`P10`). Os energéticos do **veículo** ficam em `P41`, e os seus valores, em `P30` (todo fator é parâmetro, editável na T04 e na T27). O quadro do Monday previa ampliar `P24` e `P25`; a separação evita misturar a energia da fábrica com a do uso.

Próximos números livres depois do B4: P76, D23, C36, R54, I79.

---

## 2. Parâmetros novos em `P30_ControlParam`

Arquivo `data/csv/fase_a/P30_ControlParam.uso.csv`.

| IDCP | Origem | Nome | Unidade | Padrão |
|---|---|---|---|---|
| `F100R` | Control Panel P100 | Razão entre os fatores do etanol anidro e do hidratado (constante 0,985 da fórmula) | – | 0,985 |
| `UF_METHOD` | Aplicativo (B4) | Como obter o fator de utilização: `Calculated` (pela curva de distância diária) ou `Entered` (usa `UF_ENTERED`) | – | Calculated |
| `UF_ENTERED` | Aplicativo (B4) | Fator de utilização informado pelo usuário (`X30` é calculado e não aceita valor do usuário) | % | 0,7418 |
| `DDP_MAXKM` | 14 UPP I6:I705 | Maior distância diária considerada na curva | km | 700 |

O `LPS_METHOD` (eficiências do HEV e do PHEV pelos fatores LPS ou por valores gravados) foi retirado em 07/12/2026, antes da publicação: vale sempre a regra I77.

Os demais já existiam em `P30`: combustível da análise `X19`; teores das misturas `X20`, `X21`, `X22`; autonomias `X23`, `X24`; perfil `X27`; falha de recarga `X29`; fator de utilização gravado na planilha `X30`; vida do veículo `X74` (mil km) e `F91` (anos); fatores `X79`, `X80`, `X81`, `F102`…`F115`; conteúdo energético `F97`…`F115`; eficiências e LPS `X35`…`X49`. Os valores que a planilha calcula (`F20`…`F31`, `X25`, `X26`, `X28`, `X30` com a forma `Calculated`) passam a ser resultados (`C23`) e ficam em `P30` só como referência.

---

## 3. `P41_VehicleFuel` (energéticos do veículo)

Um registro por energético. Os componentes têm parâmetros próprios; as misturas são calculadas a partir dos componentes e do teor.

| Coluna | Tipo | Chave | Obr. | Descrição | Un. |
|---|---|---|---|---|---|
| `IDVF` | TEXT | PK | S | Código: ELEC, E100, ETHA, GASA, GASC, B100, DSLA, DSLB, CBM, CNG, VMB | |
| `DsVF` | TEXT | — | S | Nome do energético | |
| `SeqVF` | INTEGER | — | S | Ordem de apresentação | |
| `Kind` | TEXT | — | S | Electricity, Liquid ou Gas | |
| `Role` | TEXT | — | S | Single (usado como está), Component (só entra em mistura) ou Blend (mistura) | |
| `UnitVF` | TEXT | — | S | Unidade de venda: kWh, L ou Nm3 | |
| `MJIDCP` | TEXT | FK→P30 | N | Parâmetro com o conteúdo energético (MJ por unidade); vazio nas misturas | |
| `GHGIDCP` | TEXT | FK→P30 | N | Parâmetro com o fator do poço à roda (g CO₂e/MJ); vazio nas misturas e quando o fator é razão de outro | |
| `GHGRatioIDCP` | TEXT | FK→P30 | N | Parâmetro da razão sobre o fator de outro energético (`F100R` no anidro) | |
| `GHGBaseIDVF` | TEXT | FK→P41 | N | Energético cujo fator a razão multiplica (E100 no anidro) | |
| `FossilIDVF` | TEXT | FK→P41 | N | Componente fóssil da mistura | |
| `BioIDVF` | TEXT | FK→P41 | N | Componente renovável da mistura | |
| `ShareIDCP` | TEXT | FK→P30 | N | Parâmetro do teor do componente renovável, em volume | |
| `EngineFamily` | TEXT | — | N | Família do motor a combustão nos cenários de uso: GE (flex) ou Diesel | |
| `ScenarioLabel` | TEXT | — | N | Rótulo do cenário de combustível (o mesmo de `X19`, quando existe); vazio = não é cenário. Nas telas, o teor final do rótulo de uma mistura acompanha o parâmetro (`Gasoline E30` com `X20` = 0,27 aparece como `Gasoline E27`); a correspondência com `X19` ignora o teor | |
| `SourceCells` | TEXT | — | N | Células da planilha que o registro reproduz | |
| `NotesVF` | TEXT | — | N | Observações | |

**Mistura** (núcleo, `core/fuels.py`): conteúdo energético ponderado pelo volume; fator ponderado pela energia de cada componente:

```
MJ/u = t · MJ/u bio + (1 − t) · MJ/u fóssil
g/MJ = [t · MJ/u bio · g/MJ bio + (1 − t) · MJ/u fóssil · g/MJ fóssil] ÷ MJ/u
```

## 4. `P42_DailyDistanceCurve` (curvas de distância diária)

Curva acumulada da fração de dias com distância diária até *d*, em três trechos cúbicos.

| Coluna | Tipo | Chave | Obr. | Descrição | Un. |
|---|---|---|---|---|---|
| `IDProfile` | TEXT | PK | S | Perfil: SAE_J2841_EPA_USA, NBR_16567, WLTC_EU (o mesmo texto de `X27`) | |
| `Segment` | INTEGER | PK | S | Trecho 1, 2 ou 3 | |
| `UpperKm` | REAL | — | N | Limite superior do trecho; vazio no último | km |
| `CoefA` | REAL | — | S | Coeficiente de d³ | |
| `CoefB` | REAL | — | S | Coeficiente de d² | |
| `CoefC` | REAL | — | S | Coeficiente de d | |
| `CoefK` | REAL | — | S | Constante | |
| `DsProfile` | TEXT | — | S | Nome do perfil | |
| `Reference` | TEXT | — | N | Células e norma de origem | |

## 5. `P75_FuelFactorReference` (série de comparação)

Valores de outras fontes, só para comparação na T27. Não entram em conta.

| Coluna | Tipo | Chave | Obr. | Descrição | Un. |
|---|---|---|---|---|---|
| `IDVF` | TEXT | PK, FK→P41 | S | Energético | |
| `RefSet` | TEXT | PK | S | Série (FE_FUELS = guia 'FE Fuels' da planilha) | |
| `MJPerUnit` | REAL | — | N | Conteúdo energético da série | MJ/u |
| `GHGPerMJ` | REAL | — | N | Fator do poço à roda da série | g CO₂e/MJ |
| `SourceRef` | TEXT | — | N | Células de origem | |

---

## 6. Resultados (`C23` a `C27`)

Por rodada congelada (`RunID`, `D09`). `IDVF` = cenário de combustível.

### `C23_UtilityFactor`

| Coluna | Tipo | Chave | Obr. | Descrição | Un. |
|---|---|---|---|---|---|
| `RunID` | TEXT | PK, FK→D09 | S | Rodada | |
| `IDA` | INTEGER | — | S | Análise | |
| `Method` | TEXT | — | S | Calculated ou Entered (`UF_METHOD`) | |
| `IDProfile` | TEXT | — | N | Perfil de distância diária usado | |
| `ElectricRangeKm` | REAL | — | N | Autonomia elétrica dos plug-in usada (`X24`) | km |
| `AnnualKm` | REAL | — | S | Distância anual = vida em km ÷ vida em anos | km/ano |
| `DaysBelow` | REAL | — | N | Dias por ano com distância diária até a autonomia | dias |
| `AvgBelowKm` | REAL | — | N | Distância média nesses dias | km |
| `AvgAboveKm` | REAL | — | N | Distância média nos demais dias | km |
| `BRF` | REAL | — | N | Falha de recarga (`X29`) | |
| `ElectricKmYear` | REAL | — | N | Distância anual em modo elétrico | km/ano |
| `FuelKmYear` | REAL | — | N | Distância anual a combustível | km/ano |
| `UFFullCharge` | REAL | — | N | Fator de utilização com recarga em todos os dias (sem BRF) | |
| `UF` | REAL | — | S | Fator de utilização usado (PHEV e SPHEV) | |

### `C24_UsePhaseEnergy`

| Coluna | Tipo | Chave | Obr. | Descrição | Un. |
|---|---|---|---|---|---|
| `RunID` | TEXT | PK, FK→D09 | S | Rodada | |
| `IDA` | INTEGER | — | S | Análise | |
| `IDCase` | INTEGER | PK | S | Caso | |
| `IDVF` | TEXT | PK | S | Cenário de combustível | |
| `IsAnalysisFuel` | INTEGER | — | S | 1 no combustível da análise (`X19`) | |
| `EngineEfficiency` | REAL | — | N | Eficiência do motor a combustão no cenário (família do combustível) | |
| `EnergyTankMJkm` | REAL | — | N | Energia exigida do tanque | MJ/km |
| `EnergyPlugMJkm` | REAL | — | N | Energia exigida da tomada | MJ/km |
| `UF` | REAL | — | N | Fator de utilização da motorização (0, UF ou 1) | |
| `ElectricKmYear` | REAL | — | N | Distância anual em modo elétrico | km/ano |
| `FuelKmYear` | REAL | — | N | Distância anual a combustível | km/ano |
| `KmPerUnit` | REAL | — | N | Rendimento do combustível | km/u |
| `KmPerKWh` | REAL | — | N | Rendimento elétrico | km/kWh |
| `FuelUnitsYear` | REAL | — | N | Consumo anual de combustível | u/ano |
| `KWhYear` | REAL | — | N | Consumo anual de eletricidade | kWh/ano |
| `FuelAutonomyKm` | REAL | — | N | Autonomia com o tanque (o maior entre o tanque padrão e o necessário) | km |
| `TankForTargetL` | REAL | — | N | Volume do tanque para a autonomia recomendada | u |

### `C25_UsePhaseGHG`

| Coluna | Tipo | Chave | Obr. | Descrição | Un. |
|---|---|---|---|---|---|
| `RunID`, `IDA`, `IDCase`, `IDVF` | | PK | S | Como em `C24` | |
| `FuelGPerUnit` | REAL | — | N | Fator do combustível por unidade | g CO₂e/u |
| `ElecGPerMJ` | REAL | — | N | Fator da eletricidade | g CO₂e/MJ |
| `FuelKgYear` | REAL | — | N | GEE anual do combustível | kg CO₂e/ano |
| `ElecKgYear` | REAL | — | N | GEE anual da eletricidade | kg CO₂e/ano |
| `UseKgYear` | REAL | — | N | GEE anual do uso | kg CO₂e/ano |
| `FuelGkm` | REAL | — | N | GEE do combustível por km rodado a combustível | g CO₂e/km |
| `ElecGkm` | REAL | — | N | GEE da eletricidade por km rodado em modo elétrico | g CO₂e/km |
| `UseGkm` | REAL | — | N | GEE do uso por km rodado | g CO₂e/km |

### `C26_CradleToGrave`

| Coluna | Tipo | Chave | Obr. | Descrição | Un. |
|---|---|---|---|---|---|
| `RunID`, `IDA`, `IDCase`, `IDVF` | | PK | S | Como em `C24` | |
| `LifespanKm` | REAL | — | S | Vida do veículo | km |
| `LifespanYears` | REAL | — | S | Vida do veículo | anos |
| `ProductionKg` | REAL | — | N | Produção inicial (berço ao portão, `C35`) | kg CO₂e |
| `ReplacementsKg` | REAL | — | N | Reposições ao longo da vida (`C35`) | kg CO₂e |
| `EndOfLifeKg` | REAL | — | N | Fim de vida (`C35`) | kg CO₂e |
| `VehicleKg` | REAL | — | N | Vida do veículo sem a energia de uso | kg CO₂e |
| `UseKg` | REAL | — | N | Uso ao longo da vida | kg CO₂e |
| `TotalKg` | REAL | — | N | Berço ao túmulo | kg CO₂e |
| `VehicleGkm` | REAL | — | N | Veículo por km | g CO₂e/km |
| `UseGkm` | REAL | — | N | Uso por km | g CO₂e/km |
| `TotalGkm` | REAL | — | N | Berço ao túmulo por km | g CO₂e/km |

### `C27_CumulativeGHG`

| Coluna | Tipo | Chave | Obr. | Descrição | Un. |
|---|---|---|---|---|---|
| `RunID`, `IDA`, `IDCase`, `IDVF` | | PK | S | Como em `C24` | |
| `Year` | INTEGER | PK | S | Ano da vida (0 = produção) | |
| `Km` | REAL | — | S | Quilometragem acumulada no fim do ano | km |
| `CumulativeKg` | REAL | — | S | GEE acumulado até o fim do ano | kg CO₂e |

---

## 7. Regras de integridade

- **I71** Os teores das misturas (`X20`, `X21`, `X22`) ficam entre 0 e 1.
- **I72** O fator e o conteúdo energético de uma mistura são sempre calculados a partir dos componentes; nenhuma mistura tem valor próprio gravado.
- **I73** Com `UF_METHOD = Calculated`, o fator de utilização é refeito em cada rodada pela curva de `P42` (perfil `X27`), pela autonomia `X24`, pela falha de recarga `X29` e pela distância anual; com `Entered`, vale `UF_ENTERED`. O valor usado entra também no M3 (energia ponderada e equalização), no lugar de `X30`.
- **I74** A distância anual é a vida do veículo em km dividida pela vida em anos (`X74` × 1000 ÷ `F91`).
- **I75** Cada cenário de combustível usa a eficiência do motor da sua família (`EngineFamily`); o combustível da análise reproduz a planilha.
- **I76** O berço ao túmulo soma a vida do veículo do B1 (`C35`: produção, reposições e fim de vida) e o uso; o berço ao portão continua separado.
- **I77** As eficiências do HEV e do PHEV são a do ICEV multiplicada pelos fatores LPS da família (X37 = X35 × X36, X39 = X37 × X38; idem X42, X44, X47, X49), como no Control Panel. Esses seis parâmetros são calculados a partir dos valores efetivos da análise: mudar o ICEV ou um fator LPS na T04 muda o HEV e o PHEV. O parâmetro `LPS_METHOD`, que permitia usar os valores gravados (`Separate`), foi retirado em 07/12/2026, antes da publicação (decisão do autor no teste do B4).
- **I78** Os valores de `P75` não entram em conta.

Testes: `tests/test_b4_fixtures.py`.

---

## Ajustes do teste do autor (07/12/2026)

- **Configuração da análise editável na T04.** Combustível `X19`, ciclo `X31`, curva de distância `X27` e lista de fatores `X90` deixam de ser só leitura na T04. A gravação é uma só (`core/control_params.set_config`), usada também pela T03: `X19` e `X27` vão para `D08` (com a coluna de `D06` como espelho do título); `X31` e `X90` vivem em `D06.TestNorm` e `D06.IDEFV` (e `X90` também em `D02.IDEFV` dos casos). Os valores efetivos de `X31` e `X90` passam a ser os de `D06`, com origem `Analysis`. Na T03, "Fuel scenario" e "Distance curve" viram listas com as opções de `X19` e de `X27`.
- **Rótulos dos cenários** acompanham os teores `X20`, `X21` e `X22` (`core/fuels.labels`).
- **HEV e PHEV** sempre pelos fatores LPS (I77); `X37`, `X39`, `X42`, `X44`, `X47` e `X49` são recalculados nos valores efetivos.

