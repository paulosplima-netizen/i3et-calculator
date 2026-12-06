# Roteiro de teste manual do B3 (v0.13)

**Data:** 06/12/2026. Para o autor conferir no navegador antes da tag `v0.13.0`.

**Como rodar:** `streamlit run app.py` na pasta do repositório (Windows: `C:\Users\pspli\Projetos\i3et-calculator`). Os passos 4 a 18 usam um projeto editável, criado no passo 4 como cópia do modelo em Excel; o modelo em Excel (read-only) não aceita análises novas e continua com o dimensionamento gravado na planilha (passo 19).

**O que se testa:** o M3, isto é, ciclos, energia, dimensionamento de potência e de bateria, e a equalização, além das telas T19 a T25 e T44. Os valores esperados vêm da planilha `LCA_LV_i3ET_20261119.xlsx` e de rodadas do núcleo conferidas contra ela (`tests/test_energy.py`, `test_sizing.py`, `test_equalization.py`).

**Configuração comum dos passos 4 a 12** (T03, "New analysis"):
- Mode EC, categoria A0 (Hatch Compact Regular);
- Fuel scenario E27, Test norm NBR, Distance curve Default;
- Emission factors BR23, Mass parameters 1, Assembly A-EF;
- Parameter profile Expert.

Os outros campos e o ICEV de referência mudam conforme o passo. Cada análise é congelada e executada na T41 ("Freeze and run"). A execução leva poucos segundos a mais que antes, por causa da equalização.

| # | Tela | O que fazer | O que deve acontecer |
|---|---|---|---|
| 1 | T01 | Abrir o aplicativo e ver "Reference base" | "Parameter hash" `83a6b8cda3bae104` e "Program version" 0.13.0. No menu: Results com T22, T23, T24, T25 e T44; Auxiliary Data com T19, T20 e T21 |
| 2 | T19 | Abrir **sem projeto** (antes de abrir um projeto) e depois com um projeto. Na aba "Statistics", ver a tabela. Na aba "Cycle profile", escolher NBR 6601 e baixar o CSV | A tela abre nos dois casos. Seis ciclos: NBR 6601 17,768 km, 1.880 s, 363 s parado, máx. 91,2 km/h; NBR 7024 16,506 km, 766 s, 6 s, 96,4 km/h; FTP-75 17,768 km, 1.880 s; HWFET 16,455 km, 766 s; NEDC 11,223 km, 1.180 s, 278 s, 120 km/h; WLTC Class 3b 23,266 km, 1.800 s, 234 s, 131,3 km/h. O CSV tem 1.880 linhas |
| 3 | T19 e T21 | T19, aba "Norms and weights". T21: as três abas, escolhendo cada motorização | T19: NBR = NBR 6601 (0,55) + NBR 7024 (0,45), parâmetro M3E47; EPA = FTP-75 (0,55) + HWFET (0,45), parâmetro M3E48; NEDC e WLTC com peso 1. T21: caminho da energia e fórmula da eficiência por motorização. Na matriz: o BEV não tem motor a combustão nem tanque; o ICEV não tem bateria de tração nem frenagem regenerativa. Nas regras: HEV e SHEV com bateria "Parameter" (M4W73); PHEV, SPHEV e BEV com "Range" |
| 4 | T01 e T03 | **Antes, na T01, criar um projeto editável**: abrir o "Excel Model … (read-only)", escrever um nome em "Name for the copy" (por exemplo "Teste B3") e clicar "Save a copy" — a cópia já abre como editável ("editable" no cabeçalho das telas). O modelo em Excel é só leitura e não aceita análises novas. Depois, na T03, criar a análise **"S1"**: configuração comum, ICEV de referência = SELEÇÃO HATCH C (padrão), Combined power rule "Default factors", Sizing "Calculated by the energy module (M3)" | Em "Cases": A01 ICEV ExcelReference; A02 a A06 Calculated |
| 5 | T41 | Congelar e executar a S1 | A rodada termina sem erro |
| 6 | T25 | Escolher a S1 | Status Converged, 7 passadas, tolerância 1e-06. Massa em operação (kg): ICEV 1.219,0; HEV 1.381,3; SHEV 1.411,8; PHEV 1.611,7; SPHEV 1.524,9; BEV 1.518,1. Abas "Iteration log" e "Convergence": uma linha por passada; a maior variação cai até abaixo de 1e-6 |
| 7 | T23 | S1 | Folga do ICEV de referência 1,1818. Potências em kW (motor a combustão / motor elétrico / gerador): ICEV 70,5 / 0 / 0; HEV 78,5 / 39,3 / 39,3; SHEV 109,6 / 78,4 / 109,6; PHEV 90,1 / 90,1 / 0; SPHEV 117,4 / 84,0 / 117,4; BEV 0 / 83,6 / 0. Em "Compare with the sizing recorded in the Excel model", o HEV difere (Excel 76,9 / 38,5): divergência A2 da regra de potência combinada; os demais coincidem |
| 8 | T24 | S1 | Bateria (kWh): HEV 2,3 e SHEV 2,3 (Parameter); PHEV 22,889 e SPHEV 21,439 (autonomia de 100 km); BEV 68,421 (autonomia de 400 km) |
| 9 | T22 | S1, abas "Energy intensity" (EID e PD), "Energy by force" e "Second-by-second" (HEV, PD, NBR6601) | EID, intensidade no eixo (MJ/km): ICEV 0,411; HEV 0,382; SHEV 0,375; PHEV 0,419; SPHEV 0,392; BEV 0,391. Energia ponderada (MJ/km): ICEV 1,761; BEV 0,532. PD: a potência máxima é a potência exigida da T23 (ICEV 59,7 kW). O gráfico segundo a segundo mostra velocidade, potência e energia acumulada; o CSV baixa |
| 10 | T03, T41, T23 | Criar **"S2"** igual à S1, mas com Combined power rule "Excel parity"; congelar, executar e abrir a T23 e a T25 | T25: Converged em **1 passada**. As cinco calculadas ficam iguais às da planilha (HEV 76,9 / 38,5 kW; massa em operação do HEV 1.349,3 kg) |
| 11 | T03, T41, T23 | Criar **"S3"** com ICEV de referência **CITROEN C3** (configuração comum, regra "Default factors", Sizing Calculated); congelar e executar | Em "Cases": A01 Manufacturer e A02 a A06 Calculated (antes da 0.13 ficavam Pending). T25: Converged em 9 passadas. T23: folga 0,9173 (o C3 tem 55 kW, menos que os 60 kW exigidos na rampa); BEV com 67,3 kW. T24: BEV 74,149 kWh |
| 12 | T03 | Criar uma análise com ICEV de referência CITROEN C3 e Sizing "Recorded in the Excel model" | A01 Manufacturer; A02 a A06 **Pending** (comportamento anterior, mantido como opção) |
| 13 | T04, T41, T24, T25 | Na S1, buscar "M4W73" (HEV and SHEV Energy Battery) e mudar de 2,3 para 1,5; Save; congelar e executar de novo | T24: HEV e SHEV com 1,5 kWh; os demais iguais. As massas não mudam: a bateria genérica do HEV e do SHEV tem massa proporcional à potência, não à energia (P58) |
| 14 | T04, T41, T25 | Na S1, buscar "AM_METHOD" e trocar Standard por **Separate** (a lista só oferece as duas opções); Save; congelar e executar | T25: Converged em 9 passadas. Massa em operação: ICEV 1.194,4 kg (1.083,0 + motorista 75 + 50 L × 0,9 × 0,809); BEV 1.441,0 kg (sem combustível). T23: folga 1,2028. Voltar a Standard ao terminar ("Restore") |
| 15 | T03, T41, T22 | Criar **"S4"** igual à S1, mas com Test norm **WLTC**; congelar e executar | T23: folga 0,8912; T24: PHEV 27,239 e BEV 83,885 kWh; T25: Converged em 10 passadas |
| 16 | T44 | Escolher a S1, "BEV range (X23)", From 300, To 500, Step 100; "Run sweep" | Três linhas: 300 km → 48,64 kWh, 1.386,4 kg, GHG 7.012,8 kg CO₂e; 400 km → 68,42 kWh, 1.518,1 kg, 8.223,8; 500 km → 90,51 kWh, 1.664,9 kg, 9.576,2. Os gráficos crescem com a autonomia; nada é gravado na rodada |
| 17 | T20 | Abrir com a S1 escolhida; abrir os grupos | Sete grupos (Road load, Combustion, Electric drive, Charging and battery, Auxiliaries, Operating mass, Cycles). Os parâmetros novos do M3 aparecem com a célula de origem (por exemplo M4W73, M4!W73, 2,3) e os de motorista e combustível como "Aplicativo (B3)". O adotado do M4W73 mostra 1,5 se o passo 13 ficou gravado |
| 18 | T05 e T18 | Abrir com a S1 | O berço ao portão das cinco motorizações calculadas é o da equalização (GHG, kg CO₂e: ICEV 4.511,6; HEV 5.328,9; SHEV 5.717,2; PHEV 7.129,2; SPHEV 6.751,4; BEV 8.223,8) |
| 19 | T01, exemplo | Abrir o projeto de exemplo ("Open Excel Model … (read-only)") e a T23 | A T23 explica que a análise não tem rodada com o M3 (o exemplo usa o dimensionamento gravado). Os resultados do exemplo não mudam em relação à 0.12 |
| 20 | Base | `python tools/load_b3.py` e conferir o final | P37 6, P38 8.272, P39 6, P40 6 e P30 (M3) 20 linhas; `foreign_key_check: 0 violacoes`, `integrity: ok`, ParamBaseHash `83a6b8cd…`. Depois `git restore data/base_referencia.sqlite` |

Se algo falhar, anote o número do passo e a mensagem na tela.
