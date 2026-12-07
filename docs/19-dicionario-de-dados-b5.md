# Dicionário de Dados — Bloco B5 (esquema 0.15)
## Passos 1 e 2 do método para o B5: especificação, base e esquema

07/12/2026 · versão a · Complementa `17-dicionario-de-dados-b4.md`. A definição normativa é o DDL de `core/schema.py` (blocos S23 a S25); este documento explica cada tabela e cada coluna e registra as decisões do autor.

Referência de validação: `LCA_LV_i3ET_20261119.xlsx` (abas `M5 Lightweighting`, `3-LWP Lightweighting`, `i3ET Control Panel` linhas 9 e 122 a 144, `M4 GHG CTG Module` linhas 79, 80, 145 e 146). Fixtures: `tools/import_lightweighting.py`. Carga numa base pronta: `tools/load_b5.py`.

---

## 1. O que a planilha faz

A redução de massa (M5) troca parte do **aço comum** (material 1 da lista de fatores) de **carroceria e chassi** (grupos A e B, sem bateria) por materiais mais leves. São seis substitutos, cada um com o teor do aço que substitui e a razão de substituição (MSR, kg do material por kg de aço retirado):

| Substituto | Material da lista | Teor | MSR | Custo (US$/kg) | Fator de emissão |
|---|---|---|---|---|---|
| HSLA (aço de alta resistência) | — | `X132` (0) | `X139` (0,9) | `X123` (0,95) | aço × `LW_HSLA_EFR` (1,2) |
| Alumínio em chapa | 4a | `X133` (1/3) | `X140` (0,5) | `X124` (3,20) | da lista |
| Alumínio extrudado | 4b | `X134` (1/6) | `X141` (0,3) | `X125` (5,80) | da lista |
| CFRP | 12 | `X135` (0) | `X142` (0,2) | `X126` (60) | da lista |
| GFRP | 14 | `X136` (0) | `X143` (0,6) | `X127` (25) | da lista |
| Magnésio | 8 | `X137` (0) | `X144` (0,4) | `X128` (4,5) | da lista |

Com a redução ligada (`Z9 = Yes`), M5 calcula, para cada motorização (colunas P a U, antes; X a AC, depois):

```
aço restante          = aço × (1 − Σ teores)                         (M5 X18)
substituto i          = massa original de i + aço × teor_i × MSR_i  (M5 X20 a X32)
Δ massa               = Σ massas depois − Σ massas antes             (M5 X15)
Δ GEE                 = Σ massa × fator (depois − antes)             (M5 X16 = X6 − P6)
Δ custo               = Σ massa × custo (depois − antes)             (M5 linha 5)
```

O Δ massa soma-se à massa em operação (M4 linha 145 → linha 79) e o Δ GEE, à fabricação (linha 146 → linha 80). Como a equalização da planilha é circular, **motor, gerador e bateria são redimensionados** com o veículo mais leve: na A0, a bateria do BEV cai de 68,4 para cerca de 64 kWh. Com o padrão (metade do aço trocada por alumínio), o ICEV fica 148 kg mais leve e a sua fabricação emite 95 kg CO₂e a mais.

## 2. Decisões do autor (07/12/2026)

1. **Efeito:** a redução refaz a equalização com o veículo mais leve, como a planilha. A opção de manter o dimensionamento original ("Direct") foi descartada pelo autor.
2. **Escolha:** por análise. A chave é `D06.LightweightingOn` (espelhada em `X130`); teores, razões e custos são parâmetros de `P30`, todos editáveis na T04 e na T32. `X133`, `X134` (teores de alumínio, fórmulas na planilha), `X124`, `X125` (custos do alumínio) e `X130` passam a aceitar valor do usuário; o valor da fórmula fica como padrão. A tabela `D11` do plano (escolha por caso) não foi criada.
3. **Alcance:** igual à planilha: só o aço comum de carroceria e chassi. O 1,2 do HSLA vira o parâmetro `LW_HSLA_EFR`.
4. **Telas:** biblioteca dos 45 materiais da aba 3-LWP na T33 (consulta, com os seis substitutos ligados aos parâmetros); varredura do teor de aço substituído na T32, como o relatório R11; custo de matéria-prima calculado no B5, para uso no B6.

## 3. O que o B5 acrescenta

| Bloco | Tabelas | Entram no `ParamBaseHash` |
|---|---|---|
| S23 parâmetros | `P44`, `P76`, 1 linha nova em `P30` (`LW_HSLA_EFR`) e 5 linhas de `P30` que deixam de ser calculadas | Sim |
| S24 resultados | `C28`, por rodada congelada | Não |

Próximos números livres depois do B5: P77, D23, C36, R54, I85.

## 4. `P44_LightweightMaterial` (biblioteca de materiais leves)

Uma linha por material da aba `3-LWP Lightweighting` (linhas 3 a 47). Só consulta: o cálculo usa os parâmetros de `P30` e o custo dos materiais não substituídos.

| Coluna | Tipo | Chave | Obr. | Descrição | Un. |
|---|---|---|---|---|---|
| `IDLM` | TEXT | PK | S | Código LM01 a LM45, na ordem da planilha | |
| `SeqLM` | INTEGER | — | S | Ordem | |
| `MaterialType` | TEXT | — | S | Família (Steel, Aluminium, Magnesium, Composite, Polymer, Battery…) | |
| `DsLM` | TEXT | — | S | Material / designação (único) | |
| `MaterialClass` | TEXT | — | N | Classe do material | |
| `Applications` | TEXT | — | N | Aplicações automotivas típicas | |
| `YoungModulusGPa` | REAL | — | N | Módulo de elasticidade | GPa |
| `YieldStrengthMPa` | REAL | — | N | Limite de escoamento | MPa |
| `UTSMPa` | REAL | — | N | Limite de resistência | MPa |
| `DensityGcm3` | REAL | — | N | Densidade | g/cm³ |
| `MSRDesign` | REAL | — | N | MSR de projeto equivalente ao aço comum | kg/kg |
| `ReplacementPotential` | REAL | — | N | Potencial de substituição num veículo médio | fração |
| `AreaRatio` | REAL | — | N | Razão de área (base resistência) | |
| `WeightRatio` | REAL | — | N | Razão de peso (base resistência) | |
| `MSRStrength` | REAL | — | N | MSR pela resistência | kg/kg |
| `MSRChosen` | REAL | — | N | MSR escolhido na biblioteca | kg/kg |
| `RecycledContent` | TEXT | — | N | Conteúdo reciclado | |
| `CO2ePrimary` | REAL | — | N | Pegada do material primário | kg CO₂e/kg |
| `CO2eRecycled` | REAL | — | N | Pegada do material reciclado | kg CO₂e/kg |
| `EnergyPrimaryMJkg` | REAL | — | N | Energia incorporada, primário | MJ/kg |
| `EnergyRecycledMJkg` | REAL | — | N | Energia incorporada, reciclado | MJ/kg |
| `CostUSDkg` | REAL | — | N | Custo indicativo | US$/kg |
| `PriceRange` | TEXT | — | N | Faixa de preço | US$/kg |
| `Composition` | TEXT | — | N | Composição química e, nas baterias, densidade de energia, ciclos, vantagens e limitações | |
| `RefIDs` | TEXT | — | N | Identificadores das referências | |
| `Authors` | TEXT | — | N | Autores | |
| `Title` | TEXT | — | N | Título | |
| `Source` | TEXT | — | N | Periódico ou fonte | |
| `SourceYear` | TEXT | — | N | Ano | |
| `DOI` | TEXT | — | N | DOI ou URL | |
| `ReviewStatus` | TEXT | — | N | Situação da revisão (GREEN, YELLOW, RED) | |
| `ValidationNotes` | TEXT | — | N | Notas da validação | |
| `RecommendedUse` | TEXT | — | N | Uso recomendado | |
| `SourceCells` | TEXT | — | N | Células da planilha | |

## 5. `P76_LightweightMaterialMap` (materiais de carroceria e chassi no M5)

Uma linha por material da aba M5 (linhas 18 a 32): o material da lista de fatores, o material da biblioteca a que a planilha o associa (coluna F) e os parâmetros que o M5 usa.

| Coluna | Tipo | Chave | Obr. | Descrição | Un. |
|---|---|---|---|---|---|
| `IDM` | TEXT | PK | S | Material da lista de fatores (P09); `HSLA` não está na lista | |
| `SeqLMM` | INTEGER | — | S | Ordem (a da aba M5) | |
| `IDLM` | TEXT | FK→P44 | S | Material da biblioteca associado | |
| `Role` | TEXT | — | S | Replaced (o aço comum), Substitute (um dos seis) ou Unchanged | |
| `ShareIDCP` | TEXT | FK→P30 | N | Parâmetro do teor de aço substituído (só Substitute) | |
| `MSRIDCP` | TEXT | FK→P30 | N | Parâmetro da razão de substituição (só Substitute) | |
| `CostIDCP` | TEXT | FK→P30 | N | Parâmetro do custo; vazio = custo da biblioteca (`P44.CostUSDkg`) | |
| `EFBaseIDM` | TEXT | — | N | Material cujo fator é a base (1 no HSLA) | |
| `EFRatioIDCP` | TEXT | FK→P30 | N | Parâmetro da razão sobre o fator da base (`LW_HSLA_EFR`) | |
| `SourceCells` | TEXT | — | N | Células da planilha | |
| `NotesLMM` | TEXT | — | N | Observações | |

## 6. Parâmetros em `P30_ControlParam`

| IDCP | Mudança | Padrão |
|---|---|---|
| `X130` Is Lightweighting on? | deixa de ser calculado; espelha `D06.LightweightingOn` (T03, T04, T32) | No |
| `X131` Regular steel replacement | calculado: soma de `X132` a `X137` | 0,5 |
| `X133`, `X134` teores do alumínio | deixam de ser calculados | 1/3, 1/6 |
| `X124`, `X125` custos do alumínio | deixam de ser calculados | 3,2018; 5,8033 |
| `LW_HSLA_EFR` (novo) | fator do HSLA / fator do aço comum (M5 D32) | 1,2 |

## 7. Resultados: `C28_LightweightingEffect`

Uma linha por rodada, caso e material do mapa, somando carroceria e chassi. Só existe com a redução ligada.

| Coluna | Tipo | Chave | Obr. | Descrição | Un. |
|---|---|---|---|---|---|
| `RunID` | TEXT | PK, FK→D09 | S | Rodada | |
| `IDA` | INTEGER | — | S | Análise | |
| `IDCase` | INTEGER | PK | S | Caso | |
| `IDM` | TEXT | PK | S | Material | |
| `OriginalKg` | REAL | — | S | Massa em carroceria e chassi sem a redução (M5 P:U) | kg |
| `ReducedKg` | REAL | — | S | Massa com a redução (M5 X:AC) | kg |
| `EF` | REAL | — | N | Fator de emissão da lista da análise | kg CO₂e/kg |
| `OriginalGHGKg` | REAL | — | N | GEE do material sem a redução | kg CO₂e |
| `ReducedGHGKg` | REAL | — | N | GEE com a redução | kg CO₂e |
| `CostUSDkg` | REAL | — | N | Custo de matéria-prima | US$/kg |
| `OriginalCostUSD` | REAL | — | N | Custo sem a redução (M5 linha 5) | US$ |
| `ReducedCostUSD` | REAL | — | N | Custo com a redução | US$ |

Os totais (Δ massa, Δ GEE, Δ custo) são somas de `C28`; os efeitos na energia, no dimensionamento, no uso e no berço ao túmulo estão nas tabelas do B3 e do B4 da mesma rodada.

## 8. Regras de integridade

- **I79** Só o aço comum (material 1) de carroceria e chassi (A e B) é substituído. A soma dos teores (`X131`) fica entre 0 e 1; teores e razões não podem ser negativos.
- **I80** Massa de cada substituto = aço × teor × MSR; o aço que fica = aço × (1 − Σ teores).
- **I81** GEE de cada material = massa × fator da lista da análise; o do HSLA = fator do aço comum × `LW_HSLA_EFR`.
- **I82** A troca é feita no veículo (`C02`, `C03`) depois da calibração de massa (T38) e antes dos totais. O berço ao portão (T05, T18) e a massa em operação passam a ser os do veículo mais leve; numa comparação equalizada calculada pelo M3, a equalização é refeita (motor, gerador e bateria). Com o dimensionamento gravado na planilha ou na escolha livre, só a massa e a energia mudam.
- **I83** Custo de matéria-prima = Σ massa × custo: o de `P30` para o aço e os substitutos e o da biblioteca para os demais, como a planilha (M5 K18:K32).
- **I84** `X130` é o espelho de `D06.LightweightingOn`; mudar um muda o outro.
