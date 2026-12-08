# Roteiro de teste manual do B6 (v0.16)

**Data:** 07/12/2026. Para o autor conferir no navegador antes da tag `v0.16.0`.

**Como rodar:** `streamlit run app.py` na pasta do repositório (Windows: `C:\Users\pspli\Projetos\i3et-calculator`). Os passos 2 a 14 usam um projeto editável, criado no passo 2 como cópia do modelo em Excel.

**O que se testa:** o M6 (custo de ciclo de vida): parâmetros (T34), custo nivelado, composição, preço, fluxo anual e custo acumulado (T35), custo de abatimento (T45) e a opção de emissões da manutenção corretiva. Os valores esperados vêm da planilha corrigida `LCA_LV_i3ET_20261207.xlsx` e de rodadas conferidas contra ela (`tests/test_lcc.py`, `tests/test_lcc_run.py`). Números com vírgula decimal; a tela mostra conforme a T47. Categoria A0 (Hatch).

| # | Tela | O que fazer | O que deve acontecer |
|---|---|---|---|
| 1 | T01 | Abrir o aplicativo e ver "Reference base" e o menu | "Program version" 0.16.0 e "Parameter hash" `d9b3fdcdc9d3e4a3`. Menu: Analysis Parameters Setup com T34; Results com T35 e T45. No diagrama, o bloco "Life-cycle cost" abre a T35 (antes: "M6, planned") |
| 2 | T01 e T03 | Abrir o "Excel Model … (read-only)", "Save a copy" com o nome "Teste B6". Na T03, "New analysis": Mode **EC**; Analysis name **S1**; Category **A0**; Reference ICEV **SELEÇÃO HATCH C**; Sizing **Calculated by the energy module (M3)**; Mass parameters **1**; Assembly **A-EF**; Combined power rule **Excel parity**; Fuel **Ethanol E100**; Norm **NBR**; Curve **SAE_J2841_EPA_USA**; Emission factors **BR23**; Lightweighting desmarcado; "Create analysis" e "Freeze and run" | A rodada termina sem erro |
| 3 | T34 | Escolher a S1; abrir os grupos | Financing: F166 0,05; F91 14; F174 0,2; F175 0,06; F176 5; F192 0,05; F177 Discard. Vehicle price: X111 20,43; X112 27,63; X113 46,37; X106 187,5; X114 0,95. Carbon: X121 100; LCC_CARBON_TIMING ByEvent; CM_EMISSIONS No; CM_SERVICE_FACTOR 1 |
| 4 | T34 | Aba "Energy prices that follow" | Paridade energética (0,035 US$/MJ): Ethanol E100 0,7469 US$/L; Gasoline E30 1,0264; Diesel B15 1,2308; electricity home 0,1260, companies 0,1500, electrostation 0,1800 US$/kWh. VMB também por paridade (a planilha não tem preço: B6-DIV-03) |
| 5 | T35 | S1, E100, "per km", US$; aba "Comparison" | Preço (US$): ICEV 21.500,64; HEV 26.607,91; SHEV 28.287,83; PHEV 34.871,51; SPHEV 33.531,83; BEV 32.272,12 (iguais à planilha, M6 linha 202). Custo nivelado (US$/km): ICEV 0,3361; HEV 0,3770; SHEV 0,3954; PHEV 0,4568; SPHEV 0,4386; BEV 0,4304. Planilha: 0,3362 … 0,4309 (a diferença é o carbono por evento, passo 10) |
| 6 | T35 | Aba "Cost breakdown" | Barras empilhadas 16:9, legenda embaixo. ICEV: Purchase & disposal 0,1559; Financing 0,0034; Energy 0,0616; Insurance & license 0,0348; Maintenance & repair 0,0397; Taxes & fees 0,0332; Carbon 0,0075. BEV: Chargers & battery 0,0334 |
| 7 | T35 | Aba "Vehicle price"; abrir "Quantities and unit costs" | BEV: Body + Chassis 16.300,1; Powertrain + Transmission 1.323,3; Electric 2.461,3; Battery 12.187,4; total 32.272,1. Fator Brasil/EUA 0,95 |
| 8 | T35 | Aba "Annual cash flow", A01-ICEV | 15 linhas (ano 0 a 14). Ano 0: Financing −17.200,5 (entrada − preço), Total 6.491,3. Anos 1 a 5: Financing 4.083,3 (Tabela Price). Ano 2: Maintenance 99,2; ano 14: 1.290,0 e Purchase & disposal 1.075,0 (5% do preço) |
| 9 | T35 | Aba "Cumulative cost"; trocar "Currency" para R$ | Curvas tracejadas, um ponto por ano, 16:9. Cruzamentos: A04-PHEV × A06-BEV em ~4,7 anos e A05-SPHEV × A06-BEV em ~10,2 anos (BEV fica mais barato). Em R$, os valores multiplicam por 5 |
| 10 | T34, T03 e T35 | Mudar LCC_CARBON_TIMING para **AtPurchase**, "Save parameters", "Freeze and run"; T35 com a rodada nova | Custo nivelado igual ao da planilha: ICEV 0,3362; HEV 0,3772; SHEV 0,3956; PHEV 0,4571; SPHEV 0,4390; BEV 0,4309. Voltar a ByEvent e salvar |
| 11 | T35 | Rodada do passo 2; trocar o combustível para **Gasoline E30** | ICEV 0,3448; BEV 0,4304 (não muda). A planilha recalculada com gasolina: ICEV 0,3450 |
| 12 | T45 | Comparador A01-ICEV, Ethanol E100; alternativas E100; carbono desligado | Abatimento (US$/t): HEV 7.961; SHEV 17.456; PHEV 26.100; SPHEV 13.066; BEV 37.164. Ligar "Include the valued carbon": HEV 7.886 … BEV 37.292 (planilha com carbono: 7.892 … 37.533, B6-DIV-07). Curva de custo marginal 16:9 |
| 13 | T45 | Comparador A01-ICEV com **Gasoline E30**; alternativas E100 | O ICEV a gasolina emite 153,6 g/km: com etanol todas reduzem cerca de 90 g/km e o custo cai para centenas de US$/t: HEV 445; SHEV 654; PHEV 1.318; SPHEV 1.082; BEV 1.017. O A01-ICEV com E100 aparece como "cheaper and cleaner (double gain)" (custo praticamente igual pela paridade energética) |
| 14 | T34, T03, T18, T31 e T45 | Mudar CM_EMISSIONS para **Yes**, salvar, "Freeze and run" | T31 (E100, g/km): ICEV 65,96 → 72,28; HEV 60,76 → 67,06; BEV 63,43 → 67,56. T18: em "Lifetime replacements" aparece a sub-etapa CORRECTIVE (ICEV 1.263,3 kg CO₂e). T45: BEV 37.164 → 19.939 US$/t. Voltar a No |
| 15 | T34 | No bloco "Financing, horizon and end of life", mudar o F91 ("Vehicle lifespam", horizonte do custo em anos) para **30** e salvar | Mensagem da regra I85 ("between 5 and 25 years"); o valor não muda. Com **20**: grava; na rodada seguinte o fluxo anual da T35 tem 21 linhas. Voltar a 14 |
| 16 | Base | No PowerShell, numa cópia: `Copy-Item data\base_referencia.sqlite $env:TEMP\base_teste_b6.sqlite` e `.\.venv\Scripts\python.exe tools\load_b6.py $env:TEMP\base_teste_b6.sqlite` | P30 (M6) 17, P45 4, P46 6; `foreign_key_check: 0 violacoes`, `integrity: ok`, ParamBaseHash `d9b3fdcdc9d3e4a3` |

## Reteste dos ajustes (08/12/2026)

| Passo | Tela | Ação | Esperado |
|---|---|---|---|
| 17 | T34 | Bloco "Financing, horizon and end of life" | Participações em % (F166 5; F174 20; F175 6; F192 5), como nas demais telas; gravar 6 no F166 grava 0,06 (conferir na T04, Expanded, F166) e voltar a 5 |
| 18 | T35 e T45 | Linha de resumo, textos e dicas dos gráficos | Números no formato do projeto (T47): mudar o separador decimal na T47 para vírgula muda também o resumo ("discount rate 5,00 %") e os eixos dos gráficos; voltar ao padrão |
| 19 | T03 | "New analysis", lista "Mass parameters" | "1 · Original (2025-08-18)", com ajuda explicando o que é; versões próprias criadas na T13 aparecem com "(yours)" |
| 20 | T04 | Lista "Module" ao lado da busca; escolher **M6** | Só os parâmetros do custo (AUC e os do B6); cada linha diz em que outras telas também aparece ("also on T34"); X53 mostra "also on T30" |
| 21 | T04 | Fim da tela, "Other inputs of this analysis" | Tabela com as entradas em forma de tabela (fatores de emissão BR23 na T15, parâmetros de massa "1 · Original" na T13, montagem A-EF na T46, norma NBR na T19, curva na T28, materiais leves na T33…) e o que o usuário criou; "Open the screen of an input" leva a cada tela |

Se algo falhar, anote o número do passo e a mensagem na tela.
