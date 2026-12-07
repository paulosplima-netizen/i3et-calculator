# Relatório de Divergências — anexo do bloco B6 (M6, custo de ciclo de vida)

**Data:** 07/12/2026 · **Fonte:** `LCA_LV_i3ET_20261207.xlsx` (M6 corrigido pelo autor; `docs/21`, seção 3) e cópias recalculadas no LibreOffice com outro combustível da análise (`tools/recalc_workbook.py`, Control Panel Z19) · Complementa `05g-divergencias-b5.md`

A planilha não é alterada e prevalece. Com os padrões do aplicativo e o momento do carbono "tudo na compra" (`LCC_CARBON_TIMING = AtPurchase`), o núcleo reproduz o M6 a 1e-9 com as entradas da planilha (`tests/test_lcc.py`) e a rodada completa a 1e-5 no custo nivelado (`tests/test_lcc_run.py`). Valores abaixo: categoria A0 (Hatch), E100.

## B6-DIV-00 — Gabaritos dos outros combustíveis (não é divergência de cálculo)

A planilha só calcula o custo do combustível da análise. Os gabaritos de gasolina E30 e diesel B15 vêm de cópias recalculadas no LibreOffice com o Control Panel Z19 trocado. A cópia recalculada com E100 reproduz os valores gravados no Excel a 2,5e-9, o que confirma que o LibreOffice calcula as mesmas fórmulas. A gasolina A não é cenário da planilha (só do aplicativo, B4).

## B6-DIV-01 — Momento do carbono valorado (padrão `ByEvent`)

A planilha (R11) cobra no ano 0 todo o carbono da vida do veículo (produção, reposições e fim de vida). O aplicativo, por padrão, cobra a produção no ano 0, cada reposição no ano em que ocorre (pelo km, C15) e o fim de vida no último ano; o desconto de 5% a.a. reduz o valor presente das parcelas tardias. O total de emissões é o mesmo.

| | ICEV | HEV | SHEV | PHEV | SPHEV | BEV |
|---|---|---|---|---|---|---|
| Custo nivelado, planilha (US$/km) | 0,33623 | 0,37723 | 0,39561 | 0,45714 | 0,43899 | 0,43094 |
| Aplicativo, `ByEvent` | 0,33606 | 0,37704 | 0,39540 | 0,45677 | 0,43864 | 0,43036 |
| Diferença | −0,05% | −0,05% | −0,05% | −0,08% | −0,08% | −0,14% |

Com `AtPurchase`, o aplicativo dá o valor da planilha. **Sugestão para o i3ET:** distribuir o carbono das reposições e do fim de vida pelos anos.

## B6-DIV-02 — Emissões da manutenção corretiva (extensão, desligada por padrão)

O i3ET valora a corretiva só no custo (fator de reparo 1,5 sobre a manutenção programada). Com `CM_EMISSIONS = Yes`, o aplicativo soma, em cada ano, a taxa de manutenção do M6 × a pegada de produção sem a bateria de tração × `CM_SERVICE_FACTOR` (1,0). A soma da taxa em 14 anos é 28% no ICEV e 18,8% no BEV. Ligada:

| | ICEV | HEV | SHEV | PHEV | SPHEV | BEV |
|---|---|---|---|---|---|---|
| Berço ao túmulo (g CO₂e/km), desligada → ligada | 65,96 → 72,28 | 60,76 → 67,06 | 62,56 → 69,09 | 61,34 → 68,38 | 58,08 → 64,77 | 63,43 → 67,56 |
| Custo nivelado | +0,17% | +0,15% | +0,15% | +0,14% | +0,13% | +0,08% |
| Abatimento sem carbono (US$/t) | — | 7.961 → 7.926 | 17.456 → 18.638 | 26.100 → 30.986 | 13.066 → 13.712 | 37.164 → 19.939 |

O BEV ganha porque a sua manutenção é 67% da do ICEV e a bateria de tração fica fora da base. Sem equivalente no i3ET; a referência para o valor ainda falta (decisão do autor de 07/12/2026).

## B6-DIV-03 — Preço do metano veicular (VMB)

A tabela de preços do M6 (E164:G169) não tem o VMB: com o combustível da análise em "Gas VMB B0", o custo de todas as motorizações dá `#N/A`. O aplicativo aplica a mesma paridade energética dos outros combustíveis (X120 × MJ/Nm³). **Sugestão para o i3ET:** incluir a linha do VMB na tabela de preços.

## B6-DIV-04 — Custo de abatimento sem a parcela de carbono (padrão) e comparador escolhível

A planilha calcula o abatimento com o custo nivelado inteiro, que inclui o carbono valorado; o aplicativo grava os dois (`C31.AbatementUSDt` sem carbono, padrão; `AbatementCarbonUSDt` como a planilha). A diferença é de 0,1% a 1%: HEV 7.961 sem carbono, 7.886 com carbono (planilha 7.892). A T45 permite outro comparador (motorização e combustível); a planilha compara sempre com o ICEV do mesmo combustível.

## B6-DIV-05 — Custo de carroceria e chassi com a redução de massa

Com a redução ligada, a planilha usa para todas as motorizações o custo por kg do M5 calculado na coluna do BEV (M6 K156 = M5 AD14). O aplicativo usa a razão de custo de matéria-prima do próprio caso (C28). Com a redução desligada (padrão da planilha gravada), não há diferença.

## B6-DIV-06 — Horizonte diferente de 14 anos (sem referência)

A planilha tem 14 linhas fixas. O aplicativo segue a vida em anos (`F91`, de 5 a 25, regra I85): depreciação geométrica contínua, manutenção com a mesma inclinação anual (acima de 14 anos passa dos 4% do 14º ano), destino final e troca de bateria nos anos correspondentes. Com 14 anos, o resultado é o da planilha.

## B6-DIV-07 — Herdada do B4: fabricação por km

A fabricação por km da rodada (C26) difere da planilha em até 0,02 g/km (ICEV 25,939 contra 25,950), pela calibração de massa (B1-DIV-01). No custo nivelado o efeito fica abaixo de 1e-5; no abatimento, que divide por diferenças de poucos g/km, chega a 1% (BEV com carbono: 37.292 contra 37.533 na planilha).
