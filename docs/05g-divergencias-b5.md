# Relatório de Divergências — anexo do bloco B5 (M5, redução de massa)

**Data:** 07/12/2026 · **Fonte:** `LCA_LV_i3ET_20261119.xlsx`, recalculada no LibreOffice com Control Panel Z9 = Yes (`tools/recalc_workbook.py`, 20 recálculos) · Complementa `05f-divergencias-b4.md`

A planilha não é alterada e prevalece. A planilha gravada tem a redução desligada; os valores com ela ligada só existem recalculando, e o gabarito (`tests/fixtures/b5_reference.json`) vem de uma cópia recalculada. Este anexo registra o que o aplicativo faz de diferente e quanto pesa.

## B5-DIV-00 — Como o gabarito foi obtido (não é divergência de cálculo)

A equalização da planilha é circular. Recalculada no LibreOffice com só 2 passadas, a cópia fica fora do ponto fixo: o M3 usa para o BEV uma massa de 1.361,8 kg enquanto o M4 já está em 1.336,9 kg, e a bateria do BEV aparece com 64,18 kWh. Com 20 passadas, M3 e M4 concordam e a bateria do BEV fica em 63,30 kWh. A cópia recalculada sem a redução reproduz os valores gravados no Excel, o que confirma que o LibreOffice calcula as mesmas fórmulas.

## B5-DIV-01 — Berço ao portão do veículo mais leve

Na planilha, o M2 (e o berço ao portão que o Control Panel mostra) não muda com a redução ligada: o Δ GEE do M5 só entra no M4 (linha 146 → linha 80), isto é, no berço ao túmulo. No aplicativo, a troca é feita no veículo antes dos totais (I82): a T05, a T18 e a produção da T31 já são as do veículo mais leve. O berço ao túmulo é o mesmo nos dois; o berço ao portão do aplicativo difere do da planilha pelo Δ GEE do M5 (ICEV da A0: +95,3 kg CO₂e). **Sugestão para o i3ET:** mostrar no Control Panel o berço ao portão com a redução.

## B5-DIV-02 — Aço de carroceria e chassi herda a B1-DIV-01

A planilha reparte a calibração de massa entre carroceria e chassi de outro modo (B1-DIV-01), e o aço comum de A+B do ICEV fica em 523,6 kg na planilha contra 523,3 kg no aplicativo. O Δ massa da redução acompanha: −148,37 kg na planilha, −148,26 kg no aplicativo. Com as massas de A+B da própria planilha, o aplicativo reproduz as fórmulas do M5 a 1e-12 (`tests/test_lightweighting.py`). Na rodada inteira, o ponto fixo da equalização com a redução fica a menos de 5e-4 do da planilha (massa, potências, bateria e energia), e o berço ao túmulo do ICEV dá 63,47 g CO₂e/km contra 63,48.

## B5-DIV-03 — Associações da planilha mantidas (registro)

O M5 associa o GFRP da lista de fatores (material 14) ao "CFRP – Chopped / SMC" da biblioteca (M5 F30) e dá aos materiais não substituídos o custo de um material vizinho da biblioteca (ferro fundido e "Others" com o custo do aço comum). O aplicativo mantém essas associações (`P76`), porque elas afetam o custo de matéria-prima. **Sugestão para o i3ET:** rever a associação do GFRP.

## B5-DIV-04 — Teores do alumínio e custos passam a ser entradas (registro)

Na planilha, Z133 = 2 × Z134 e Z134 = AF131 ÷ 3 (alumínio em chapa 1/3 e extrudado 1/6 do aço), e Z124 e Z125 (custos do alumínio) são fórmulas. Pela decisão do autor de 07/12/2026, no aplicativo esses quatro valores e a chave Z130 são parâmetros editáveis, com o valor da fórmula como padrão. Nenhum número muda com os padrões.
