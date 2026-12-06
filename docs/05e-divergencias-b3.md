# Divergências B3 — M3 (energia e dimensionamento) × planilha

**Data:** 06/12/2026 · **Fonte:** `LCA_LV_i3ET_20261119.xlsx` (guias `M3 Energy Module`, `M4 GHG CTG Module`, `EID-*`, `PD-*`, `* Test Cycles`, `Test Cycles`). A planilha não foi alterada.

## Paridade alcançada

| O que | Comparação | Diferença máxima | Teste |
|---|---|---|---|
| Cálculo segundo a segundo | 5 guias EID e PD (ICEV, HEV e BEV; NBR e WLTC) | < 1e-9 | `test_energy.py` |
| M3, linhas 15 a 45 | 48 colunas (6 motorizações × 4 normas × EID e PD) | 1e-12 | `test_energy.py` |
| M4, linhas 52 a 90 e 160 | 6 motorizações da rodada gravada | 1e-13 | `test_sizing.py` |
| Equalização | Categoria A0, regra de potência de paridade, partindo de massas 15% abaixo | 1e-6 (10 passadas) | `test_equalization.py` |

## Pontos encontrados

| Código | Onde | O que acontece | Situação |
|---|---|---|---|
| B3-DIV-01 | `M4 X83`, `Y83` | O PHEV e o SPHEV, no modo a combustão, somam os auxiliares do convencional (`V160`) e do híbrido série (`W160`), não os da própria coluna | **Não é erro**: coerente com o caminho da energia de cada modo. O aplicativo faz o mesmo |
| B3-DIV-02 | `M4 W73` (`V73 = W73`) | Bateria de HEV e SHEV digitada (2,3 kWh), sem fórmula | No aplicativo, parâmetro escolhido `M4W73` (decisão do autor de 06/12/2026) |
| B3-DIV-03 | `M3 J10` | A eficiência da frenagem regenerativa inclui a do gerador (0,6795 em vez de 0,772) | Mantida como na planilha (decisão 5 do autor); a revisar com a validação dos fatores de potência combinada |
| B3-DIV-04 | Cálculo iterativo | O Excel itera até 50 vezes, com variação absoluta 0,01, em cálculo manual | Medido: o valor gravado está convergido (o aplicativo, a 1e-6, chega ao mesmo ponto fixo) |
| B3-DIV-05 | `M4 Y71` | Modo "eco" do SPHEV (`N2`) troca a base da potência do motor a combustão | Não usado na rodada gravada; não reproduzido |
| B3-DIV-06 | `M3` linhas 5 e 9 (PD) | Na rodada PD, a frenagem regenerativa do ICEV é 0 digitado | Coerente; só registro |
| B3-DIV-07 | HEV equalizado | Com a regra de potência combinada padrão do aplicativo, o HEV fica 32 kg mais pesado e com 2% mais potência que na planilha | Herda a divergência A2 da Fase A (`05a`); com a regra "Excel parity" é igual |
| B3-DIV-08 | `M4 P78` | Os 136 kg somados à massa são a carga de ensaio da NBR 6601 (300 lb), não motorista e combustível | Padrão `Standard` (igual à planilha); forma `Separate` como opção (pedido do autor) |
| B3-DIV-09 | `Test Cycles` | Guia ilustrativa com massa fixa de 1.121 kg e eficiência própria | Não alimenta o modelo; não reproduzida |
| B3-DIV-10 | `M3` linha 43 | "Fuel Economy (Ethanol E100)" divide pela energia do etanol **anidro** (`M4 P11`, 22,36 MJ/L), não do hidratado (21,34) | Reproduzido no teste de paridade; o consumo por combustível é do B4, que tratará o rótulo |
