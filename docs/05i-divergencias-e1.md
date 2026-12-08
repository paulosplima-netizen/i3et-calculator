# Relatório de Divergências — anexo da etapa E1 (sensibilidade e bateria pela vida)

**Data:** 08/12/2026 · **Fonte:** `LCA_LV_i3ET_20261207.xlsx` · Complementa `05h-divergencias-b6.md`

A planilha não é alterada e prevalece. Valores abaixo: categoria A0 (Hatch), E100, padrões do aplicativo.

## E1-DIV-01 — Números colados da R10 e da R12 (não comparados)

As tabelas das abas R10 (tornado) e R12 (cenários do Monte Carlo) são valores colados de uma versão anterior da planilha. A sensibilidade do aplicativo (T36) usa os parâmetros e as faixas da planilha (P30, Monte Carlo Model Z:AI), mas os resultados não são comparados com esses números. A paridade é interna: o ponto base reproduz a rodada base e um ponto é igual a uma rodada feita à mão (`tests/test_e1_sensitivity.py`, `docs/23` seção 7).

## E1-DIV-02 — Trocas da bateria de tração no M2 (P495 e R500)

Na planilha, a troca da bateria de tração só entra com o modo "Sim Bat" (M2 P495), e o número de trocas é digitado (R500 = 1). Ele não depende da vida da bateria (`X75`) nem da vida do veículo; cada troca lança só a produção da bateria nova, e o fim de vida da retirada não entra. `X75` só é usado no custo (M6), como fração (Lv/Lb − 1) paga no meio do horizonte. O autor considerou essa opção inadequada (08/12/2026).

O aplicativo mantém o método da planilha como padrão (`BATT_METHOD = Workbook`) e acrescenta `BatteryLife` (`docs/23` seção 9): trocas a cada `X75`, com produção e fim de vida no ano da troca, e crédito da vida não usada da última bateria quando há segunda vida (`BATT_SECOND_LIFE`, padrão 1). Não há equivalente na planilha.

Berço ao túmulo (g CO₂e/km) e custo nivelado (US$/km):

| Método | HEV | PHEV | BEV | Custo BEV |
|---|---|---|---|---|
| Planilha, modo "Sim" (padrão; sem troca) | 60,76 | 61,34 | 63,43 | 0,4304 |
| Planilha, modo "Sim Bat" (uma troca, intervalo 150 mil km) | 61,48 | 67,72 | 82,53 | 0,4319 |
| BatteryLife, X75 = 100 mil km | 61,71 | 70,01 | 89,37 | 0,4942 |
| BatteryLife, X75 = 150 mil km | 61,08 | 64,23 | 72,08 | 0,4526 |
| BatteryLife, X75 = 200 mil km (= vida do veículo) | 60,76 | 61,34 | 63,43 | 0,4304 |
| BatteryLife, X75 = 300 mil km | 60,45 | 58,44 | 54,79 | 0,4152 |
| BatteryLife, X75 = 400 mil km | 60,29 | 57,00 | 50,46 | 0,4077 |
| BatteryLife, X75 = 300 mil km, sem segunda vida | 60,76 | 61,34 | 63,43 | 0,4304 |

O ICEV não muda (65,96; 0,3361). Com a vida da bateria igual à do veículo, os dois métodos coincidem. **Sugestão para o i3ET:** calcular o número de trocas pela razão entre as vidas e incluir o fim de vida da bateria retirada e, havendo segunda vida, o crédito da vida não usada.
