# Especificação — Etapa E1: Sensibilidade (T36, v0.17)

08/12/2026 · versão b (passo 2: pendências técnicas resolvidas, tabelas e tela) · Primeira das etapas finais, depois da Fase B (B0 a B6, v0.16.0). O Monte Carlo (T37) é a etapa E2 e reaproveita a mesma máquina de execução e as mesmas faixas.

---

## 1. O que a planilha faz

A planilha não calcula a sensibilidade: ela guarda resultados colados de rodadas feitas à mão.

| Aba | Conteúdo | Situação dos números |
|---|---|---|
| `R10 GHG LCC Sensitivity` | Um a um: ±10% em fator de emissão do combustível, eficiência do veículo, massa do veículo e fator de utilização, por motorização (GEE do berço ao túmulo); e tornado com mín./máx. do Control Panel para fator da eletricidade (I96:K96), do etanol (I98:K98), eficiência, fator de utilização (I30:K30), vida da bateria (I90:K90) e pegada da bateria | Colados de uma versão anterior da planilha |
| `R12 Scenarios Sensitivity` e `Monte Carlo Model` Z:AI | Cenários combinados: NL (nominal), FCUE, FCNE, NCUE, UCFE, NCFE, UCNE (F = favorável, N = nominal, U = desfavorável; C = combustão, E = elétrico) e NL com fator de utilização de 75%, 50% e 25%. Variam fatores de emissão, eficiências do motor e da cadeia elétrica e o fator de utilização. Saídas: GEE e custo por motorização | Colados (o ICEV nominal dá 92,05 g/km, contra 65,96 na planilha atual): não servem de gabarito |

Por isso a paridade da E1 é interna (seção 7): cada ponto é uma rodada completa do aplicativo, já conferida contra a planilha nos blocos B1 a B6.

## 2. Decisões do autor (08/12/2026)

1. **Métodos:** os quatro.
   - tornado com os extremos mín./máx. da P30;
   - um a um com ±x% (padrão 10%);
   - cenários combinados, como a R12;
   - varredura de um parâmetro ao longo da faixa.
2. **Saídas:** GEE do berço ao túmulo (g/km), custo nivelado (US$/km), berço ao portão e massa, custo de abatimento.
3. **Cálculo:** rodada completa por ponto. O parâmetro é alterado e massa, dimensionamento, energia, uso e custo são recalculados.
4. **Parâmetros:** padrão = os da R10 mais os de custo; alternativa = escolha livre entre os que têm faixa (101 na P30) ou, no ±x%, qualquer parâmetro numérico.

## 3. Parâmetros do conjunto padrão

| Parâmetro | IDCP | Faixa da P30 (mín. · mais frequente · máx.) | Observação |
|---|---|---|---|
| Fator de emissão da eletricidade da rede | `X79` | 19,13 · 25,64 · 39,26 g CO₂e/MJ | R10 |
| Fator de emissão do etanol hidratado | `X80` | 21,08 · 22,73 · 35,73 g CO₂e/MJ | R10 |
| Eficiência do motor a combustão (compacto) | `X35` | 0,22 · 0,24 · 0,26 | R10 "eficiência do veículo" (combustão) |
| Eficiência do motor elétrico de tração | `X61` | 0,88 · 0,93 · 0,96 | R10 "eficiência do veículo" (elétrico) |
| Fator de utilização | `X30` | 0,25 · 0,76 · 0,85 | É calculado: a sensibilidade usa `UF_METHOD = Entered` com `UF_ENTERED` no valor do ponto |
| Vida da bateria | `X75` | 100 · 200 · 300 mil km | R10. No aplicativo muda só o custo (seção 8.2) |
| Pegada da bateria (intensidade de carbono) | `X83` | 3,22 · 9,60 · 12,55 kg CO₂e/kg | R10 |
| Preço da energia | `X120` | 0 · 0,035 · 0,2 US$/MJ | Custo |
| Preço do carbono | `X121` | 10 · 100 · 200 US$/t | Custo |
| Taxa de desconto | `F166` | sem faixa (0,05) | Custo; só no ±x% até ter faixa |
| Preço da bateria do BEV | `X106` | 150 · 187,5 · 206,25 US$/kWh | Custo |

A "massa do veículo" da R10 (±10%) não é parâmetro da P30. É a massa de cada caso, e entra no ±x% como parâmetro especial "Vehicle mass (all cases)" pela regra do ajuste manual da T38 (seção 8.1).

Parâmetros calculados (IsCalculated) não são variados diretamente. Varia-se a entrada de que dependem ou, como no fator de utilização, a opção de valor informado.

## 4. Execução

- **Base:** uma rodada congelada da análise (D09), escolhida na T36.
- **Ponto:** cópia do instantâneo (`InputSnapshot`) com o parâmetro alterado, seguida de `control_params.derive` (as eficiências da cadeia elétrica e as demais grandezas derivadas são recalculadas como numa rodada da T04).
- **Onde roda:** numa cópia temporária do projeto (`sqlite3.backup` para um arquivo temporário). Cada ponto é uma rodada completa (`run.execute`: B1, B3, uso, B5, B6) nessa cópia. O projeto do usuário recebe só o resumo em `C36`; as rodadas de sensibilidade não aparecem em D09 nem nas listas de rodadas. A cópia é apagada no fim.
- **Ponto base:** todo cálculo inclui o ponto sem alteração, que reproduz a rodada base (diferença 0,0 nos testes).
- **Tempo:** cerca de 1 s por ponto. O tornado padrão (12 parâmetros × 2) leva perto de 30 s. Barra de progresso na T36.
- **Cache:** chave `PointHash` = SHA-256 de (rodada base, alterações ordenadas). Um ponto já calculado não é refeito.
- **Domínio:** um valor fora do domínio físico é cortado no limite antes do cálculo (`sensitivity.clip_points`). Parâmetros em `%` (participações e eficiências) ficam em [0, 1]; os demais e o fator de massa, ≥ 0. Exemplo: X62 = 0,97 com +10% fica 1,0, não 1,067.

## 5. Tabelas (esquema 0.17)

O que mudou em relação à versão a: o estudo não é gravado (a configuração fica na tela); os cenários do usuário ficam em D23 e D24; C36 é indexada pela rodada base e pelo hash do ponto.

### 5.1 `P77_SensitivityScenario` (cenários de referência da R12)

| Coluna | Tipo | Chave | Obr. | Descrição | Un. |
|---|---|---|---|---|---|
| `IDSS` | TEXT | PK | S | Código do cenário (NL, FCUE, FCNE, NCUE, UCFE, NCFE, UCNE, NL_UF75, NL_UF50, NL_UF25) | |
| `SeqSS` | INTEGER | — | S | Ordem de exibição | |
| `DsSS` | TEXT | — | S | Nome do cenário (F favorável, N nominal, U desfavorável; C combustão, E elétrico) | |
| `SourceCells` | TEXT | — | N | Células da planilha (Monte Carlo Model e R12) | |
| `NotesSS` | TEXT | — | N | Observações | |

### 5.2 `P78_SensitivityScenarioValue` (valores de cada cenário)

| Coluna | Tipo | Chave | Obr. | Descrição | Un. |
|---|---|---|---|---|---|
| `IDSS` | TEXT | PK, FK P77 | S | Cenário | |
| `IDCP` | TEXT | PK, FK P30 | S | Parâmetro variado | |
| `Value` | REAL | — | S | Valor: razão ao nominal da planilha (Mode = Ratio) ou valor absoluto (Mode = Absolute) | |
| `Mode` | TEXT | — | S | `Ratio` = multiplica o valor da rodada base; `Absolute` = substitui (só o fator de utilização) | |
| `SourceCells` | TEXT | — | N | Células do Monte Carlo Model de onde vem o valor | |

### 5.3 `P79_SensitivityDefault` (conjunto padrão de parâmetros)

| Coluna | Tipo | Chave | Obr. | Descrição | Un. |
|---|---|---|---|---|---|
| `IDCP` | TEXT | PK | S | Parâmetro da P30, ou `VEHICLE_MASS` (massa de todos os casos) | |
| `SeqSD` | INTEGER | — | S | Ordem na tela | |
| `Topic` | TEXT | — | S | `GHG` (muda o GEE) ou `Cost` (muda só o custo) | |
| `Handling` | TEXT | — | S | `Value` = valor no instantâneo; `UF` = fator de utilização pelo valor informado; `Mass` = ajuste manual de massa | |
| `NotesSD` | TEXT | — | N | Origem na R10 e observações | |

### 5.4 `D23_UserScenario` (cenários combinados do usuário)

| Coluna | Tipo | Chave | Obr. | Descrição | Un. |
|---|---|---|---|---|---|
| `IDUS` | TEXT | PK | S | Código do cenário do usuário (US-n) | |
| `IDA` | INTEGER | FK D06 | S | Análise a que o cenário pertence | |
| `DsUS` | TEXT | — | S | Nome dado pelo usuário | |
| `CreatedAt` | TEXT | — | N | Data e hora da criação (ISO 8601) | |
| `NotesUS` | TEXT | — | N | Observações do usuário | |

### 5.5 `D24_UserScenarioValue` (valores dos cenários do usuário)

| Coluna | Tipo | Chave | Obr. | Descrição | Un. |
|---|---|---|---|---|---|
| `IDUS` | TEXT | PK, FK D23 | S | Cenário do usuário | |
| `IDCP` | TEXT | PK | S | Parâmetro da P30 ou `VEHICLE_MASS` | |
| `Value` | REAL | — | S | Razão ou valor absoluto, conforme `Mode` | |
| `Mode` | TEXT | — | S | `Ratio` (multiplica a base) ou `Absolute` (substitui) | |

### 5.6 `C36_SensitivityPoint` (resultados resumidos de cada ponto)

| Coluna | Tipo | Chave | Obr. | Descrição | Un. |
|---|---|---|---|---|---|
| `BaseRunID` | TEXT | PK, FK D09 | S | Rodada base | |
| `PointHash` | TEXT | PK | S | Impressão do ponto: SHA-256 (16 caracteres) da rodada base e das alterações | |
| `IDA` | INTEGER | — | S | Análise da rodada base | |
| `Changes` | TEXT | — | S | Alterações do ponto, em JSON: lista de [IDCP, valor]; vazia no ponto base | |
| `IDCase` | INTEGER | PK | S | Caso da EC | |
| `IDVF` | TEXT | PK | S | Combustível | |
| `GHGgkm` | REAL | — | N | GEE do berço ao túmulo (C26.TotalGkm) | g CO₂e/km |
| `CradleToGateKg` | REAL | — | N | GEE do berço ao portão (C26.ProductionKg) | kg CO₂e |
| `MassKg` | REAL | — | N | Massa do veículo (soma de C10.FinalMassKg) | kg |
| `LCCUSDkm` | REAL | — | N | Custo nivelado (C31.LCCUSDkm) | US$/km |
| `AbatementUSDt` | REAL | — | N | Custo de abatimento em relação ao caso de comparação (C31) | US$/t CO₂e |

## 6. Tela T36 · Sensitivity

- **Configuração:** análise, rodada base, combustível, saída e parâmetros (padrão ou escolha livre). As faixas mín./máx. podem ser editadas no estudo; a P30 não muda.
- **Tornado:** barras horizontais por parâmetro, do de maior efeito para o de menor, uma motorização por vez ou todas lado a lado. Linha da base e valores nos extremos. Gráficos 16:9, legenda embaixo.
- **±x%:** a mesma figura com a variação percentual escolhida, mais a elasticidade (Δ% saída ÷ Δ% entrada), que compara parâmetros de unidades diferentes.
- **Cenários:**
  - os 10 da R12 e os do usuário;
  - tabela e barras por motorização;
  - mostra que motorização vence em cada cenário.
- **Varredura:** um parâmetro, de 5 a 10 pontos da faixa, com uma curva por motorização. Marca o valor em que duas motorizações se cruzam (por exemplo, o fator da rede em que o BEV passa a emitir mais que o HEV).
- **Exportação:** CSV e Excel de cada vista.

## 7. Testes e paridade

1. O ponto base reproduz a rodada base (GEE, custo e massa idênticos).
2. Um ponto do tornado é igual a uma rodada feita à mão com o mesmo parâmetro alterado na análise (T04).
3. Propriedades:
   - GEE crescente no fator da rede para as motorizações com recarga e crescente no fator do etanol para as que queimam etanol;
   - o preço do carbono e o preço da energia não mudam o GEE nem a massa;
   - a vida da bateria (`X75`) não muda o GEE e muda o custo só de PHEV, SPHEV e BEV;
   - +10% de massa aumenta a massa de todos os casos em pelo menos 10% e aumenta o GEE;
   - nenhum ponto sai do domínio (eficiências ≤ 1).
4. Os cenários da R12 são carregados com os valores da planilha (Monte Carlo Model Z:AI). Os resultados não são comparados com os números colados, que são de uma versão anterior (divergência E1-DIV-01).

## 8. Pendências técnicas resolvidas (08/12/2026)

Critério do autor: os valores devem respeitar as regras de cálculo dos módulos já elaborados.

### 8.1 Massa do veículo

Na versão a a massa variava `D07.DeclaredMassKg`. Essa massa só vale com dimensionamento Manufacturer ou calibração ligada, e nos demais casos o ponto não mudava nada. Agora a massa entra pela regra já existente do ajuste manual da T38: `MassAdjustmentKg = ajuste atual + (fator − 1) × massa do caso na rodada base`. A calibração reparte o ajuste entre carroceria e chassi (B1), e o ajuste prevalece sobre a calibração automática.

Correção ligada a isso: a equalização do B3 (`core/equalization.case_result`) refazia os casos calculados sem o ajuste manual e sem a calibração do caso. Agora usa os mesmos argumentos de `run._compute_cases`. Sem ajuste (o padrão), o resultado é o mesmo de antes: os testes de paridade do B3 não mudaram. Com +10% de massa, a massa do ICEV sobe 10,0% e a do BEV 12,2%, porque a bateria e o motor são redimensionados para o veículo mais pesado.

### 8.2 Vida da bateria (`X75`)

No aplicativo, como na planilha, `X75` só entra no custo (troca da bateria no M6, `lcc.cost_params`). O GEE da troca da bateria de tração vem do M2, que usa o intervalo de manutenção `P31 BATT_TRAC` (150 mil km, escolhido pelo autor na planilha) e não `X75`. Para respeitar as regras dos módulos, `X75` fica no conjunto padrão como parâmetro de custo (`Topic = Cost`) e não muda o GEE. Se o autor quiser ligar as duas coisas, a mudança é no M2 (o intervalo `BATT_TRAC` passar a ser `X75`), não na sensibilidade.

### 8.3 Eficiências da cadeia elétrica e pegada da bateria

Conferidas com −10% em cada uma (E100, EC A0):

| Parâmetro | Afeta |
|---|---|
| `X83` pegada da bateria | HEV, SHEV, PHEV, SPHEV, BEV |
| `X58` recarga | PHEV, SPHEV, BEV |
| `X59` bateria, `X60` eletrônica, `X61` motor | HEV, SHEV, PHEV, SPHEV, BEV |
| `X62` transmissão elétrica | SHEV, SPHEV, BEV |
| `X50` transmissão mecânica | todas; com −10%, o GEE de SHEV, SPHEV e BEV cai, porque a equalização do B3 iguala o desempenho ao do ICEV, que fica menor |
| `X52` gerador, `X63` regeneração | HEV, SHEV, PHEV, SPHEV, BEV |

Todas têm efeito; nenhuma sai do conjunto.

### 8.4 Cenários da R12

As linhas do Monte Carlo Model foram mapeadas para os IDCP: 5→`X79`, 6→`X80`, 8→`X35`, 11→`X51`, 12→`X50`, 13→`X62`, 14→`X61`, 15→`X58`, 16→`X59`, 17→`X60`, 18→`X52`, 19→`X63`, 27→`X30`. `X58` é calculado e não é variado. Nos cenários, só as linhas que diferem do nominal entram em `P78`, como razão ao nominal: X79, X80, X35, X51, X61, X59, X60 e, nos NL_UF, o fator de utilização absoluto.
