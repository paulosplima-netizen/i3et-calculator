# Roteiro de teste manual do B5 (v0.15)

**Data:** 07/12/2026. Para o autor conferir no navegador antes da tag `v0.15.0`.

**Como rodar:** `streamlit run app.py` na pasta do repositório (Windows: `C:\Users\pspli\Projetos\i3et-calculator`). Os passos 4 a 15 usam um projeto editável, criado no passo 4 como cópia do modelo em Excel.

**O que se testa:** o M5 (redução de massa): a biblioteca de materiais leves (T33), o cenário de substituição e os resultados (T32), a equalização refeita com o veículo mais leve e o efeito no berço ao túmulo. Os valores esperados vêm da planilha `LCA_LV_i3ET_20261119.xlsx` recalculada com "Turn Lightweighting on? = Yes" e de rodadas do núcleo conferidas contra ela (`tests/test_lightweighting.py`). Números com vírgula decimal; a tela mostra conforme a T47.

| # | Tela | O que fazer | O que deve acontecer |
|---|---|---|---|
| 1 | T01 | Abrir o aplicativo e ver "Reference base" e o menu | "Program version" 0.15.0 e "Parameter hash" `8afc1d63f6f1d0ca`. No menu: Analysis Parameters Setup com T32; Auxiliary Data com T33. Em "Analysis type", "Lightweighting" deixa de dizer "planned" |
| 2 | T33 | Abrir sem projeto; aba "Substitutes used on T32" | 15 linhas, como a aba M5 (linhas 18 a 32). HSLA steel: teor 0%, MSR 0,9, custo 0,95; Aluminium sheet (4a): 33,33%, 0,5, 3,202; Aluminium extrusion (4b): 16,67%, 0,3, 5,803; CFRP 0%, 0,2, 60; GFRP 0%, 0,6, 25; Magnesium 0%, 0,4, 4,5. A legenda cita LW_HSLA_EFR 1,2 |
| 3 | T33 | Aba "Library": tirar o filtro "Battery" e limpar a busca; aba "Sources and review", escolher "Aluminium 6061-T6" | "45 of 45 materials". Gráfico densidade × resistência. Na ficha: situação da revisão, notas de validação, uso recomendado e as referências |
| 4 | T01 e T03 | Abrir o "Excel Model … (read-only)", "Save a copy" com o nome "Teste B5". Na T03, "New analysis": Mode **EC**; Analysis name **S1L**; Category **A0**; Reference ICEV **SELEÇÃO HATCH C**; Fuel scenario **Ethanol E100**; Test norm **NBR**; Distance curve **SAE_J2841_EPA_USA**; Emission factors **BR23**; Mass parameters **1**; Assembly **A-EF**; marcar **Lightweighting**; Parameter profile **Expert**; Combined power rule **Default factors**; Sizing **Calculated by the energy module (M3)**; "Create analysis" | A análise é criada. A frase da análise e a T04 (buscar "Lightweighting") mostram "Is Lightweighting on?" = Yes |
| 5 | T32 | Escolher a S1L; aba "Scenario" | Chave "Lightweighting on" ligada. Tabela dos seis substitutos com os valores do passo 2; "Steel replaced (X131)" 50,0% |
| 6 | T03 | Na S1L, "Freeze and run" | A rodada termina sem erro |
| 7 | T32 | Aba "Material balance" | Por motorização, Δ massa (kg) / Δ GEE de material (kg CO₂e) / Δ custo (US$): ICEV −148,3 / 95,3 / 261; HEV −156,3 / 100,5 / 275; SHEV −155,8 / 100,1 / 274; PHEV −163,9 / 105,4 / 289; SPHEV −156,3 / 100,5 / 275; BEV −156,1 / 100,4 / 275. A planilha dá ICEV −148,4 / 95,4 / 261 (divergência B5-DIV-02). No veículo A01 ICEV: aço 523,3 → 261,6 kg; alumínio em chapa 13,1 → 100,3 kg; extrudado 8,3 → 34,5 kg |
| 8 | T25 e T24 | Abrir com a S1L | Massa em operação (kg): ICEV 1.070,8; HEV 1.226,9; SHEV 1.258,8; PHEV 1.442,4; SPHEV 1.363,4; BEV 1.329,4. Bateria (kWh): PHEV 21,40; SPHEV 20,07; BEV 63,30 (sem a redução: 22,89; 21,44; 68,42) |
| 9 | T05 | Abrir com a S1L | Berço ao portão do ICEV 4.606,9 kg CO₂e (= 4.511,6 da S1 + 95,3 do M5) e do BEV 8.023,6. A planilha mostra o berço ao portão sem a redução (B5-DIV-01) |
| 10 | T31 | S1L, cenário Ethanol E100, g CO₂e/km | Total: ICEV 63,47; HEV 60,41; SHEV 61,26; PHEV 60,14; SPHEV 56,99; BEV 60,90. A planilha recalculada dá ICEV 63,48 e BEV 60,91 |
| 11 | T03 e T32 | Criar a **S1** igual à S1L, mas com Lightweighting **desmarcado**; "Freeze and run". Na T32, escolher a S1 e ver a aba "Scenario"; depois voltar à S1L | Na S1, chave desligada e o aviso "Lightweighting is off". Os totais da S1 na T31 são os do B4: ICEV 65,96 … BEV 63,43 |
| 12 | T32 | Na S1L, ligar e desligar a chave; editar o teor do alumínio em chapa para **0,5** e o extrudado para **0,6** | Com 110%: mensagem "more than 100% of the steel" e sem "Save scenario". Voltar a 0,3333 e 0,1667 (ou "Restore all changes" na T04) e salvar |
| 13 | T32 | Aba "Before and after": como as duas rodadas são de análises diferentes, use a S1L com duas rodadas: desligar a chave, salvar, "Freeze and run" na T03; depois escolher "Run before" = a nova rodada (sem redução) e "Run after" = a primeira (com redução) | Operating mass, Battery e Cradle to grave antes, depois e Δ. BEV: 1.518,1 → 1.329,4 kg; 68,42 → 63,30 kWh; 63,43 → 60,90 g/km. Religar a chave ao fim |
| 14 | T32 | Aba "Steel replacement sweep" com "0, 50" e "Run sweep" | Em 0%, os valores da S1 (ICEV 1.219,0 kg, 1,761 MJ/km, berço ao portão 4.511,6); em 50%, os da S1L (ICEV 1.070,8 kg, 1,630 MJ/km, 4.606,9; BEV bateria 63,30 kWh). Gráficos de energia, berço ao portão e uso |
| 15 | T04 | Na S1L, buscar "LW_HSLA_EFR" e "X131" | LW_HSLA_EFR 1,2, editável; X131 calculado, 0,5. X133, X134, X124 e X125 editáveis |
| 16 | Base | No PowerShell, numa cópia: `Copy-Item data\base_referencia.sqlite $env:TEMP\base_teste_b5.sqlite` e `.\.venv\Scripts\python.exe tools\load_b5.py $env:TEMP\base_teste_b5.sqlite` | P30 (M5) 1, P44 45, P76 15; `foreign_key_check: 0 violacoes`, `integrity: ok`, ParamBaseHash `8afc1d63f6f1d0ca` |

## Reteste dos ajustes (07/12/2026)

| Passo | Tela | Ação | Esperado |
|---|---|---|---|
| 17 | T31 | Aba do gráfico acumulado | Área do gráfico em 16:9 (720 × 405), eixo Y inteiro e legenda embaixo, numa única linha |
| 18 | T03 | "New analysis" | Sem "Parameter profile". Dois blocos: "1 · Fixed for this analysis" (modo, veículos, dimensionamento, parâmetros de massa, montagem, regra da potência combinada, SPHEV Eco) e "2 · Starting values" (combustível, norma, curva, fatores de emissão, lightweighting) |
| 19 | T04 | Na S1L, buscar "X13"; gravar **0,6** em X132 (HSLA) | Mensagem "would add up to 110.0% (above 100%…)" e o valor não muda. X131 aparece como **50,00 %** (antes 1.0999999999999999). O mesmo alerta na T48 |
| 20 | T05 | Gráficos do painel | Barras rotuladas A01-ICEV, A01-HEV… Clicar numa barra continua abrindo a T18 com o caso |
| 21 | T22 a T25, T31, T32 | Gráficos | Veículos rotulados CaseKey-Powertrain (ex.: A01-BEV) |
| 22 | T32 | Aba "Before and after" na S1L, com uma rodada sem e outra com redução | Cada rodada mostra "· lightweighting on/off"; "Run before" vem com a última rodada sem redução e "Run after" com a última com redução. Escolher duas rodadas no mesmo estado: aviso "Both runs were calculated with lightweighting…" |
| 23 | T04 | Abaixo de "Analysis", a lista "Run" (como na T31): escolher uma rodada | Primeira opção "None · current values of the analysis (editable)". Numa rodada: tabela só de consulta com "Frozen in RUN-…", "Current (analysis)" e a marca ≠ nas diferenças; "Different from current only" deixa só as diferenças |

Se algo falhar, anote o número do passo e a mensagem na tela.
