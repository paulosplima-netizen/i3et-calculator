# Divergências B4 — M4 (fase de uso e ciclo de vida) × planilha

**Data:** 06/12/2026 · **Fonte:** `LCA_LV_i3ET_20261119.xlsx` (guias `M4 GHG CTG Module`, `14 UPP_Daily Driving Profile`, `13-FEF Fuels Emissions Factors`, `FE Fuels`, `i3ET Control Panel`). A planilha não foi alterada.

## Paridade alcançada

| O que | Comparação | Diferença máxima | Teste |
|---|---|---|---|
| Energéticos e misturas | M4 P4 a P37 (11 energéticos, 3 misturas) | 0 | `test_use_phase.py` |
| Fator de utilização | 14 UPP D15 a D17; Control Panel P20, P28, P29, P31; colunas U a AF das 660 primeiras linhas | 1e-14 | `test_use_phase.py` |
| Energia sem dimensionar | M4 linhas 83 e 84 das seis motorizações, com a massa e a cilindrada gravadas | 1e-12 | `test_use_phase.py` |
| Uso por combustível | M4 linhas 95 a 144 (E100, gasolina C, gasolina A, gás) das seis motorizações | 1e-9 | `test_use_phase.py` |
| Berço ao túmulo | M4 linhas 82 e 104; Control Panel BP35:BU35 | 1e-12 | `test_use_phase.py` |
| UF na equalização | O UF calculado é igual ao X30 gravado: a equalização do B3 não muda | 0 | `test_use_phase.py`, `test_equalization.py` |

## Pontos encontrados

| Código | Onde | O que acontece | Situação |
|---|---|---|---|
| B4-DIV-01 | `M4` linhas 125 a 134 | O cenário diesel usa a mesma energia do tanque do combustível da análise (eficiência do motor flex) | No aplicativo, cada cenário usa a eficiência da sua família (decisão do autor, D4; regra I75). Diesel do ICEV: 114,73 g/km no aplicativo × 137,84 na planilha |
| B4-DIV-02 | `M4 U106`, `U116`, `U126`, `U136` | A autonomia dos cenários que não são o E100 usa `$P$75` (vazio = 0) no lugar do tanque da coluna, e sai sempre igual à autonomia recomendada (400 km) | No aplicativo, o tanque da motorização. Só afeta a coluna de autonomia |
| B4-DIV-03 | `14 UPP` N3 × AA:AB | A distância anual do perfil soma as distâncias até 660 km; as colunas acumuladas vão até 700 km | No aplicativo, as duas até `DDP_MAXKM` (700). Sem efeito nos perfis SAE e WLTC (a curva chega a 1 antes de 540 km); pequeno no NBR 16567, que não chega a 1 |
| B4-DIV-04 | `14 UPP` coluna L | Na distância em que a curva acumulada chega a 1, a fração daquele dia vira 0 (`IF(K=1,0,…)`), e a soma das frações fica 0,99998 | Reproduzido, para a paridade ser exata; só registro |
| B4-DIV-05 | `M4 U80` | O veículo do berço ao túmulo é o total do M2 com fim de vida pelo fator agregado e as contagens de reposição de referência | No aplicativo, a vida do veículo do B1 (`C35`), com as escolhas da T16 e da T17 (decisões de 19/11/2026). ICEV da A0: 5.187,8 kg × 5.190,1 kg |
| B4-DIV-06 | `FE Fuels` | Outra série de fatores (eletricidade 26,5; E100 28,52; gasolina C 75,1 g/MJ) que não alimenta fórmula | Guardada em `P75` só para comparação (T27); não entra em conta |
| B4-DIV-07 | HEV | Com a regra de potência combinada padrão, o HEV tem massa e cilindrada diferentes das gravadas, e o uso muda (31,56 × 31,14 g/km) | Herda a divergência A2 da Fase A; com a regra "Excel parity" é igual |
| B4-DIV-08 | `Control Panel P100` | O fator do etanol anidro é o do hidratado × 0,985, constante dentro da fórmula | Parâmetro `F100R` |
| B4-DIV-09 | `Control Panel Z30` | O UF é um valor fixo copiado do cálculo do perfil | No aplicativo, refeito a cada rodada (`UF_METHOD = Calculated`), com opção de informar (`Entered`). Igual nos valores de referência |
| B4-DIV-10 | `Control Panel F20` a `F31`, `Z25` a `Z30` | Valores calculados guardados como parâmetros | No aplicativo são resultados (`C23`); ficam em `P30` só como referência |
