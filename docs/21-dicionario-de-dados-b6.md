# Dicionário de Dados — Bloco B6 (esquema 0.16)
## Passos 1 e 2 do método para o B6: especificação, base e esquema

07/12/2026 · versão b · Complementa `19-dicionario-de-dados-b5.md`. A definição normativa é o DDL de `core/schema.py` (blocos S26 a S28); este documento explica cada tabela e cada coluna e registra as decisões do autor. Carga numa base pronta: `tools/load_b6.py`.

Referência de validação: **`LCA_LV_i3ET_20261207.xlsx`** (aba `M6 TCO and LCC Module`; `i3ET Control Panel` linhas 138 a 204). É a planilha de 19/11/2026 com as correções do M6 feitas pelo autor em 07/12/2026 (seção 3). O gabarito do B6 é extraído dessa versão.

---

## 1. O que a planilha faz

O M6 calcula o **custo de ciclo de vida** (LCC) de cada motorização da categoria da análise, em US$, ano a ano por 14 anos, e o leva a valor presente com a taxa de desconto (`P166`, 5% a.a.). São seis blocos iguais (ICEV linhas 8 a 25, HEV 33 a 50, SHEV 58 a 75, PHEV 83 a 100, SPHEV 108 a 125, BEV 133 a 150), alimentados pela tabela de entradas G188:L242, que lê massas e baterias do M2, consumos e emissões do M4 e a redução de massa do M5.

### 1.1 Preço do veículo (linhas 153 a 158 e 202)

```
preço (US$) = Σ_g massa_g × custo_g × fator_BR/EUA + kWh × preço_kWh(motorização) × fator_BR/EUA
```

| Grupo de custo | Grupos de massa | Custo base | Parâmetro |
|---|---|---|---|
| Carroceria + chassi | A + B (+ Δ massa do M5) | 20,43 US$/kg | `X111` |
| Motor a combustão + transmissão | D + E | 27,63 US$/kg | `X112` |
| Tração elétrica + gerador + controlador | C + F + G | 46,37 US$/kg | `X113` |
| Bateria do BEV | kWh | 187,5 US$/kWh | `X106` |
| Bateria do PHEV e do SPHEV | kWh | `X106` × `X107` (1,5) | `X108` |
| Bateria do HEV e do SHEV | kWh | `X106` × `X109` (3,0) | `X110` |

O fator Brasil/EUA é o do ICEV de referência da categoria (`X114` a `X119`: Hatch 0,95 … Strada 1,1564). Com a redução de massa ligada, o custo por kg de carroceria e chassi passa a ser o do M5 (`M5 AD14`, custo de matéria-prima por kg depois da substituição). Os grupos H (célula a combustível), Iaux (bateria de chumbo), J (carregador de bordo) e K (fluidos) não entram no preço.

### 1.2 Fluxo de caixa anual (colunas G a S de cada bloco)

| Coluna | Categoria | Ano 0 | Anos 1 a 14 |
|---|---|---|---|
| G | Uso (km) | — | km de vida ÷ anos de vida (14.285,7) |
| H | Valor residual | preço | preço × curva de depreciação (1ª queda + taxa anual geométrica) |
| I | Compra e destino final | preço − subsídio | no 14º ano: custo de descarte (5% do preço) ou venda (−valor residual) |
| J | Financiamento | entrada (20%) | **Tabela Price**: 5 prestações iguais (`PGTO`, 6% a.a.); a categoria vale VP(prestações) + entrada − preço |
| K, L, M | Energia | — | litros/ano × preço do combustível + kWh/ano × preço da eletricidade |
| N | Seguro e licença | licença + 4% do preço | licença (100 R$/ano) + 4% do valor residual |
| O | Manutenção e reparo | — | preço × curva de manutenção × fator de reparo (1,5) |
| P | Impostos e taxas | 4% do preço | 4% do valor residual |
| Q | Carregadores e baterias extras | carregadores do BEV (doméstico × 0,6 + público × 1/12) | troca de bateria (baterias extras × kWh × US$/kWh) no 7º ano |
| R | Carbono | **fabricação**: g/km da linha 213 × km de vida × 100 US$/t | uso: km × g/km da linha 214 × 100 US$/t |

- **Preço dos combustíveis:** paridade energética, o mesmo R$/MJ do Control Panel (`P156` = 0,175) × MJ/L de cada combustível ÷ câmbio (`P153` = 5).
- **Preço da eletricidade:** mistura casa / empresa / eletroposto (BEV 50% / 0% / 50%; PHEV e SPHEV 100% em casa), com preços relativos `P162` e `P164`.
- **Curva de manutenção:** 0 nos anos 0 e 1, crescendo linearmente até 4% do preço no 14º ano no ICEV (`P201`); as outras motorizações usam a proporção `P202` a `P204` (HEV 0,89; PHEV e SHEV 0,86; BEV 0,67).
- **Custo nivelado:** custo por veículo = Σ VP das categorias; custo por km = VP ÷ VP dos km (`−S10/PV(taxa; 14; km/ano)`).
- **Custo de abatimento** (linha 216): −Δ custo por km ÷ Δ GEE por km em relação ao ICEV, em US$/t CO₂e; o GEE é o do berço ao túmulo (fabricação + uso, linha 215).

Valores do gabarito (Hatch, E100): custo nivelado ICEV 0,3362 · HEV 0,3772 · SHEV 0,3956 · PHEV 0,4571 · SPHEV 0,4390 · BEV 0,4309 US$/km; abatimento HEV 7.892 · SHEV 17.450 · PHEV 26.168 · SPHEV 13.046 · BEV 37.533 US$/t.

## 2. Decisões do autor (07/12/2026)

1. **Correções na própria planilha.** Os erros encontrados no M6 foram corrigidos pelo autor na versão `20261207`, que passa a ser a referência (seção 3). A opção ExcelParity deixa de ser necessária para eles.
2. **Manutenção corretiva.** No custo vale o fator de reparo (`P167`, 1,5). Nas emissões, opção nova **"Corrective maintenance emissions"**, desligada por padrão (paridade com o i3ET):
   `GEE corretiva(t) = taxa de manutenção(t) × pegada de fabricação sem a bateria de tração × fator de serviços`.
   A taxa é a curva da seção 1.2 (F270:M286); o fator de serviços é parâmetro novo, padrão 1,0, separado do 1,5 do custo. A curva é tratada como **só corretiva**: a manutenção programada (pneus, fluidos, bateria de chumbo) já está no B1. Ligada, a corretiva entra na pegada (T18, T31), no custo do carbono (T35) e no denominador do abatimento (T45). Extensão do aplicativo, sem equivalente no i3ET. A chave é o parâmetro `CM_EMISSIONS` de `P30` (com `CM_SERVICE_FACTOR`); a `P32` do B1 continua em 0% e é substituída pela curva do M6 quando a chave está ligada.
3. **Carbono do ciclo de vida.** O carbono valorado cobre fabricação, manutenção programada, fim de vida e uso, como o R11 do autor. No aplicativo, cada parcela entra no ano em que ocorre: produção no ano 0, reposições no ano da troca, fim de vida no último ano. A alternativa "tudo na compra (como o i3ET)" fica como parâmetro, usado no teste de paridade.
4. **Custo de abatimento (T45).**
   - **Comparador escolhível.** Padrão: ICEV da mesma categoria com o combustível da análise, como a planilha. Opção: qualquer motorização com qualquer combustível como base.
   - **Custo sem a parcela de carbono como padrão**, mostrando também o valor com carbono.
   - **Casos sinalizados:** alternativa que emite mais ("não se aplica"); mais barata e mais limpa ("ganho duplo", valor negativo); Δ GEE menor que 1 g/km (alerta de instabilidade).
   - **Gráfico:** curva de custo marginal de abatimento.
5. **Preço do combustível:** paridade energética como padrão (igual à planilha), com preço próprio opcional por combustível (R$/L ou R$/m³) na T34.
6. **Escopo:**
   - a) custo para os 5 combustíveis do B4;
   - b) horizonte igual à vida em anos, limitado a **5 a 25 anos**: depreciação geométrica contínua, curva de manutenção com a mesma inclinação anual (aviso acima de 20 anos), descarte ou venda no último ano, aviso se a vida for menor que o prazo do financiamento;
   - c) fluxo de caixa anual e custo acumulado descontado na T35, com o ano em que uma motorização passa a compensar;
   - d) exibição em US$ ou R$ (cálculo em US$, câmbio `P153`).
7. **Detalhes que seguem a planilha:**
   - fator Brasil/EUA da categoria do ICEV de referência (veículos de escolha livre: o da categoria deles);
   - subsídio do governo por motorização, padrão 0 (hoje só o BEV tem parâmetro, `P191`);
   - troca de bateria pela vida da bateria × vida do veículo (`J190`, admite fração), no ano da troca;
   - custo por kg de carroceria e chassi do B5 (`C28`) com a redução de massa ligada.
8. **Fica para depois:** a matriz categorias × combustíveis da R6 (cabe na T06, comparação de projetos).

## 3. Correções feitas na planilha (`20261119` → `20261207`)

Registro histórico; a referência já as contém.

| # | Ponto | Células | Correção |
|---|---|---|---|
| 1 | Fator Brasil/EUA: só a bateria do BEV usava o fator do ICEV de referência; os demais itens do Hatch caíam no 1,1564 | G154:G158 | Todos os testes passam a usar `$G$187` |
| 2 | Abatimento dividido pelo câmbio | H216:L216 | Retirado o `$F$202` |
| 3 | Subsídio só no bloco do ICEV | I35, I60, I85, I110, I135 | `−I30*H35` e equivalentes |
| 4 | Licença em duas categorias | P11:P150 | Licença só em Insurance & License |
| 5 | Preço da energia digitado (0,1925 R$/MJ) | D164 | `= 'i3ET Control Panel'!P156` (0,175) |
| 6 | Financiamento com n−1 parcelas crescentes | J12:J25 e equivalentes | Tabela Price: `=SE(F12<=$G$178;PGTO($G$177;$G$178;-($H$11-$J$11));0)` |
| 7 | Carbono só do uso | R11, R36, R61, R86, R111, R136 | Fabricação (linha 213 × km de vida × preço do carbono) no ano 0 |

A troca de bateria (Q18, Q43, Q68 × Q93, Q118, Q143) foi conferida e não tinha erro.

## 4. O que o B6 acrescenta

| Bloco | Tabelas | Entram no `ParamBaseHash` |
|---|---|---|
| S26 parâmetros | `P45`, `P46`, 17 linhas novas em `P30` (`P30_ControlParam.custo.csv`) e `X121` (preço do carbono), que deixa de ser calculado | Sim |
| S27 resultados | `C29`, `C30`, `C31`, por rodada congelada | Não |

A tabela `R52` do plano não é criada: como `R47` a `R51`, o resultado é lido das tabelas C pelas telas, pelo relatório e pela exportação. Os 67 parâmetros do M6 que já estavam em `P30` (seção AUC, `UsedByModule = 'M6'`) não mudam. Próximos números livres depois do B6: P77, D23, C36, R54, I85.

## 5. `P45_CostGroup` (grupos de custo do preço do veículo)

Uma linha por parcela do preço (M6 linhas 153 a 158 e 230 a 234).

| Coluna | Tipo | Chave | Obr. | Descrição | Un. |
|---|---|---|---|---|---|
| `IDCG` | TEXT | PK | S | Código do grupo de custo (BODY_CHASSIS, POWERTRAIN, ELECTRIC, BATTERY) | |
| `SeqCG` | INTEGER | — | S | Ordem de exibição | |
| `DsCG` | TEXT | — | S | Nome do grupo, como na planilha | |
| `MassGroups` | TEXT | — | N | Grupos de massa do B1 somados no grupo, separados por vírgula (A,B; D,E; C,F,G); vazio na bateria | |
| `Basis` | TEXT | — | S | Base do custo: `kg` (massa) ou `kWh` (energia da bateria de tração) | |
| `CostIDCP` | TEXT | FK P30 | N | Parâmetro do custo unitário (`X111` a `X113`); vazio na bateria, cujo preço por kWh vem de `P46.BatteryPriceIDCP` | |
| `UsesLW` | INTEGER | — | S | 1 = com a redução de massa ligada, a massa inclui o Δ do M5 e o custo por kg passa a ser o do B5 (`C28`) | |
| `SourceCells` | TEXT | — | N | Células da planilha | |
| `NotesCG` | TEXT | — | N | Observações | |

## 6. `P46_CostRule` (regras de custo por motorização)

Uma linha por motorização. Substitui o que a planilha digita nas colunas G:L de G188:L242 e escolhe os parâmetros de `P30` de cada uma.

| Coluna | Tipo | Chave | Obr. | Descrição | Un. |
|---|---|---|---|---|---|
| `IDVPT` | TEXT | PK, FK P12 | S | Motorização | |
| `SeqCR` | INTEGER | — | S | Ordem, a dos blocos do M6 | |
| `DepFirstIDCP` | TEXT | FK P30 | S | Depreciação do 1º ano (`F193`, `F195`, `F197`, `F199`) | |
| `DepRateIDCP` | TEXT | FK P30 | S | Taxa anual de depreciação, geométrica (`F194`, `F196`, `F198`, `F200`) | |
| `MaintRatioIDCP` | TEXT | FK P30 | N | Razão da manutenção em relação ao ICEV (`F202` a `F204`); vazio = 1 (o ICEV) | |
| `BatteryPriceIDCP` | TEXT | FK P30 | N | Preço da bateria de tração por kWh (`X106`, `X108`, `X110`); vazio = sem bateria de tração | |
| `ElecHomeIDCP` | TEXT | FK P30 | N | Parcela da eletricidade carregada em casa (`F185`; `LCC_PHEV_HOME`); vazio = não usa eletricidade da rede | |
| `ElecCompanyIDCP` | TEXT | FK P30 | N | Parcela carregada em empresas; o eletroposto é o restante | |
| `HomeChargerIDCP` | TEXT | FK P30 | N | Parâmetro "yes/no" dos carregadores domésticos (`F188`); vazio = não | |
| `PublicChargerIDCP` | TEXT | FK P30 | N | Parâmetro "yes/no" dos carregadores públicos (`F189`); vazio = não | |
| `SubsidyIDCP` | TEXT | FK P30 | S | Subsídio do governo, % do preço (`LCC_SUBSIDY_*`, `F191`) | |
| `ReplaceBattery` | INTEGER | — | S | 1 = troca de bateria de tração pela vida da bateria (`X75`) × vida do veículo (`X74`), como `J190` | |
| `SourceCells` | TEXT | — | N | Células da planilha | |
| `NotesCR` | TEXT | — | N | Observações | |

O SHEV e o SPHEV usam a depreciação e a manutenção do PHEV (J251 = K251, J271 = K271, L251 = K251); o SHEV usa o preço da bateria do HEV (I202 usa G155).

## 7. Parâmetros novos em `P30_ControlParam`

| IDCP | Padrão | O que é |
|---|---|---|
| `LCC_LICENSE` | 100 R$/ano | Licença (M6 G161, constante da fórmula) |
| `LCC_CARBON_TIMING` | ByEvent | Momento do carbono valorado: por evento ou tudo na compra (como o i3ET) |
| `LCC_SUBSIDY_ICEV` a `LCC_SUBSIDY_SPHEV` | 0 | Subsídio por motorização (M6 G241:K241, digitados); o do BEV continua `F191` |
| `LCC_PHEV_HOME`, `LCC_PHEV_COMPANY` | 1 e 0 | Mistura da eletricidade do PHEV e do SPHEV (M6 J235:K236, digitados) |
| `LCC_PRICE_E100`, `_GASC`, `_GASA`, `_DSLB`, `_VMB`, `_ELEC` | 0 | Preço próprio do combustível em R$/L, R$/Nm³ ou R$/kWh; 0 = paridade energética |
| `CM_EMISSIONS` | No | Emissões da manutenção corretiva (extensão; seção 2, item 2) |
| `CM_SERVICE_FACTOR` | 1,0 | Fator de serviços e transporte da corretiva |

O horizonte do custo é a vida em anos (`F91`), aceita de 5 a 25 anos.

## 8. Resultados: `C29_VehiclePrice`

Uma linha por rodada, caso e grupo de custo.

| Coluna | Tipo | Chave | Obr. | Descrição | Un. |
|---|---|---|---|---|---|
| `RunID` | TEXT | PK, FK D09 | S | Rodada | |
| `IDA` | INTEGER | — | S | Análise | |
| `IDCase` | INTEGER | PK | S | Caso | |
| `IDCG` | TEXT | PK | S | Grupo de custo (`P45`) | |
| `Quantity` | REAL | — | S | Massa do grupo ou energia da bateria | kg ou kWh |
| `UnitCostUSD` | REAL | — | S | Custo unitário antes do fator Brasil/EUA | US$/kg ou US$/kWh |
| `PriceFactor` | REAL | — | S | Fator Brasil/EUA da categoria | |
| `CostUSD` | REAL | — | S | Quantidade × custo unitário × fator | US$ |

## 9. Resultados: `C30_CostCashFlow`

Uma linha por rodada, caso, combustível e ano (0 ao último ano da vida). As categorias são as da seção 1.2, em US$ nominais do ano (sem desconto).

| Coluna | Tipo | Chave | Obr. | Descrição | Un. |
|---|---|---|---|---|---|
| `RunID` | TEXT | PK, FK D09 | S | Rodada | |
| `IDA` | INTEGER | — | S | Análise | |
| `IDCase` | INTEGER | PK | S | Caso | |
| `IDVF` | TEXT | PK | S | Cenário de combustível (`P41`) | |
| `Year` | INTEGER | PK | S | Ano, de 0 à vida em anos | |
| `Km` | REAL | — | S | Distância rodada no ano | km |
| `ResidualUSD` | REAL | — | S | Valor residual do veículo no fim do ano | US$ |
| `PurchaseUSD` | REAL | — | S | Compra (ano 0, menos o subsídio) e destino final (último ano: descarte ou −valor residual na venda) | US$ |
| `LoanUSD` | REAL | — | S | Entrada (ano 0) e prestações (Tabela Price) | US$ |
| `FuelUSD` | REAL | — | S | Combustível líquido ou gasoso | US$ |
| `ElectricityUSD` | REAL | — | S | Eletricidade (mistura casa, empresa, eletroposto) | US$ |
| `InsuranceUSD` | REAL | — | S | Seguro e licença | US$ |
| `MaintenanceUSD` | REAL | — | S | Manutenção e reparo | US$ |
| `TaxesUSD` | REAL | — | S | Impostos e taxas | US$ |
| `ChargersUSD` | REAL | — | S | Carregadores (ano 0) e troca de bateria de tração (ano da troca) | US$ |
| `CarbonUSD` | REAL | — | S | Carbono valorado do ano | US$ |
| `TotalUSD` | REAL | — | S | Soma das categorias do ano (o financiamento entra pela diferença em relação à compra à vista, como a planilha) | US$ |
| `GHGKg` | REAL | — | S | Emissões valoradas no ano | kg CO₂e |

## 10. Resultados: `C31_LifeCycleCost`

Uma linha por rodada, caso e combustível. Valores presentes à taxa de desconto (`F166`).

| Coluna | Tipo | Chave | Obr. | Descrição | Un. |
|---|---|---|---|---|---|
| `RunID` | TEXT | PK, FK D09 | S | Rodada | |
| `IDA` | INTEGER | — | S | Análise | |
| `IDCase` | INTEGER | PK | S | Caso | |
| `IDVF` | TEXT | PK | S | Cenário de combustível (`P41`) | |
| `IsAnalysisFuel` | INTEGER | — | S | 1 = combustível da análise | |
| `Years` | INTEGER | — | S | Horizonte (vida em anos) | ano |
| `PriceUSD` | REAL | — | S | Preço do veículo (soma de `C29`) | US$ |
| `PVKm` | REAL | — | S | Valor presente dos km anuais (denominador do custo por km) | km |
| `PurchasePV` | REAL | — | S | VP da compra e do destino final | US$ |
| `LoanPV` | REAL | — | S | Custo do financiamento: VP(prestações) + entrada − preço | US$ |
| `EnergyPV` | REAL | — | S | VP do combustível e da eletricidade | US$ |
| `InsurancePV` | REAL | — | S | VP do seguro e licença | US$ |
| `MaintenancePV` | REAL | — | S | VP da manutenção e reparo | US$ |
| `TaxesPV` | REAL | — | S | VP dos impostos e taxas | US$ |
| `ChargersPV` | REAL | — | S | VP dos carregadores e da troca de bateria | US$ |
| `CarbonPV` | REAL | — | S | VP do carbono valorado | US$ |
| `LCCUSD` | REAL | — | S | Custo de ciclo de vida por veículo (soma dos VP) | US$ |
| `LCCUSDkm` | REAL | — | S | Custo nivelado por km (`LCCUSD` ÷ `PVKm`) | US$/km |
| `GHGgkm` | REAL | — | S | Emissões do berço ao túmulo por km usadas no abatimento | g CO₂e/km |
| `BaseIDCase` | INTEGER | — | N | Caso comparador padrão (ICEV da mesma categoria, mesmo combustível) | |
| `AbatementUSDt` | REAL | — | N | Custo de abatimento sem a parcela de carbono | US$/t CO₂e |
| `AbatementCarbonUSDt` | REAL | — | N | Custo de abatimento com a parcela de carbono (definição da planilha) | US$/t CO₂e |
| `AbatementFlag` | TEXT | — | N | Base, EmitsMore, DoubleGain, Unstable ou Ok (seção 2, item 4) | |

## 10a. Coluna nova em `C26_CradleToGrave` (B4)

| Coluna | Tipo | Chave | Obr. | Descrição | Un. |
|---|---|---|---|---|---|
| `CorrectiveKg` | REAL | — | N | Emissões da manutenção corretiva na vida (`CM_EMISSIONS` ligada; 0 = como o i3ET); já somadas em `VehicleKg` e `TotalKg`. Também gravadas em `C35` (etapa LIFETIME_REPLACEMENTS, sub-etapa CORRECTIVE) e distribuídas ano a ano em `C27` | kg CO₂e |

## 11. Regras de integridade

| Regra | Onde | O que verifica |
|---|---|---|
| I85 | `core/control_params.check_horizon` (T04, T34, T48) | A vida em anos (`F91`), horizonte do custo, fica entre 5 e 25 anos |

As demais restrições estão no DDL: `P45` (grupo por massa tem grupos de massa; grupo por kg tem custo), `P46` (casa e empresa preenchidas juntas), `C31.AbatementFlag` (lista fechada).

## 12. Telas

| Tela | Conteúdo |
|---|---|
| **T34 · Life-cycle cost parameters** | Parâmetros do M6 por grupo (câmbio e preços, financiamento, seguro e impostos, depreciação e manutenção, carregadores, carbono, custos unitários), editáveis como na T04; preços próprios por combustível; horizonte (5 a 25 anos); momento do carbono; opção da corretiva |
| **T35 · Life-cycle cost** | Combustível (5), unidade (US$/km ou US$/veículo), moeda (US$ ou R$); custo nivelado por motorização e diferença para o ICEV; composição por categoria (barras empilhadas); tabela ano a ano; custo acumulado descontado com o ano de compensação (estilo da T31, 16:9) |
| **T45 · Abatement cost** | Comparador (motorização e combustível), com ou sem carbono; tabela com Δ custo, Δ GEE e US$/t; casos sinalizados; curva de custo marginal de abatimento |

## 13. Paridade com a planilha

1. **Módulo (1e-12):** o núcleo de custo, alimentado com as entradas exatas de G188:L242, reproduz as seis tabelas anuais (H11:S25 e equivalentes) e as linhas 202 a 216.
2. **Rodada completa:** a rodada do aplicativo contra a planilha, com a tolerância herdada da equalização (5e-4, B1-DIV-01).
3. **Momento do carbono:** o teste usa `LCC_CARBON_TIMING = AtPurchase`; o padrão `ByEvent` fica medido e registrado como divergência.
4. **Cinco combustíveis:** a planilha só calcula o combustível da análise; os gabaritos dos outros quatro vêm da planilha recalculada no LibreOffice com o combustível do Control Panel trocado (`tools/recalc_workbook.py`).
5. **Horizonte diferente de 14 anos:** sem referência no Excel; testes de propriedade (14 anos reproduz a planilha; descarte ou venda no último ano; Σ km anuais = vida em km).
6. **R$, preço próprio, corretiva:** com os padrões, o resultado é o da planilha.

Divergências previstas (`docs/05h`): B6-DIV-01 momento do carbono das reposições e do fim de vida; B6-DIV-02 emissões da manutenção corretiva (extensão); B6-DIV-03 horizonte variável e extrapolação da curva de manutenção; B6-DIV-04 abatimento sem carbono como padrão e comparador escolhível.
