# Roteiro de teste manual do B4 (v0.14)

**Data:** 06/12/2026. Para o autor conferir no navegador antes da tag `v0.14.0`.

**Como rodar:** `streamlit run app.py` na pasta do repositório (Windows: `C:\Users\pspli\Projetos\i3et-calculator`). Os passos 7 a 17 usam um projeto editável, criado no passo 7 como cópia do modelo em Excel; o modelo em Excel (read-only) não aceita análises novas (passo 18).

**O que se testa:** o M4, isto é, os energéticos e as misturas, os fatores do poço à roda, o fator de utilização, a fase de uso e o berço ao túmulo, além das telas T26 a T31. Os valores esperados vêm da planilha `LCA_LV_i3ET_20261119.xlsx` e de rodadas do núcleo conferidas contra ela (`tests/test_use_phase.py`). Números com vírgula decimal; a tela mostra com ponto, conforme a T47, e os g CO₂e/km com três casas (o roteiro arredonda para duas).

**Configuração da análise "S1"** (T03, "New analysis"): Mode EC, categoria A0 (Hatch Compact Regular), ICEV de referência SELEÇÃO HATCH C, Fuel scenario Ethanol E100, Test norm NBR, Distance curve SAE_J2841_EPA_USA, Emission factors BR23, Mass parameters 1, Assembly A-EF, Parameter profile Expert, Combined power rule "Default factors", Sizing "Calculated by the energy module (M3)". É a mesma S1 do roteiro do B3.

| # | Tela | O que fazer | O que deve acontecer |
|---|---|---|---|
| 1 | T01 | Abrir o aplicativo e ver "Reference base" e o menu | "Program version" 0.14.0 e "Parameter hash" `9cf0528f47f070ac`. No menu: Analysis Parameters Setup com T28; Results com T31; Auxiliary Data com T26, T27, T29 e T30. No diagrama "How i3ET works", "Real-world use" leva à T28 e "GHG emissions" e "Energy use" levam à T31 |
| 2 | T26 | Abrir **sem projeto**, aba "Catalogue" | Onze energéticos. Gasoline C (blend): 29,325 MJ/L, 72,529 g CO₂e/MJ, 2.126,912 g/L, bio share 30%. Diesel B (blend): 35,166 MJ/L, 78,282 g/MJ, bio share 15%. Gas VMB: 36,6 MJ/Nm³ e 76,85 g/MJ (0% de biometano). Anhydrous ethanol: 22,389 g/MJ (= 22,73 × 0,985) |
| 3 | T26 | Aba "Blend builder": Gasoline C, mover o teor para 0,27; aba "Use-phase contribution": E100 com 1,5 MJ/km | O MJ/L e o g/MJ da mistura mudam e a nota diz que é só prévia (a análise usa 30%, editado em X20 na T04). Contribuição: 34,1 g CO₂e/km (1,5 × 22,73) |
| 4 | T27 | Abrir sem projeto; abas "WTW factors" e "Source comparison" | Reference = Adopted em todas as linhas. Comparação com a série 'FE Fuels': eletricidade 25,64 × 26,5; E100 22,73 × 28,52; anidro 22,389 × 26,88; gasolina C 72,529 × 75,1; gasolina A 87,4 × 87,4 (diferença 0). Aba "Accounting boundaries": cinco linhas |
| 5 | T28 | Abrir sem projeto | Perfil SAE J2841 (USA), autonomia 100 km, falha de recarga 15%, distância anual 14.285,7 km. UF com falha de recarga **74,18%**; com recarga total 87,27%; 336,8 dias dentro da autonomia. Trocar o perfil: NBR 16567 dá 84,79%, WLTC 73,83%. Voltar ao SAE e pôr 50 km: 58,61%. A aba "Annual distance allocation" soma a distância anual |
| 6 | T29 e T30 | Abrir sem projeto | T29: LPS_METHOD FromLPS. GE Compact: ICEV 24%, HEV 27,6%, PHEV 28,98%; GE: 22%, 26,4%, 29,04%; Diesel: 29%, 31,9%, 33,495%. Aba "BSFC equivalence": E100, GE Compact, ICEV: LHV 26,378 MJ/kg e BSFC 568,7 g/kWh. T30: 0,75, 0,60, 200 e 200; razão vida da bateria ÷ vida do veículo 1,00; o cenário de SOH desenha a reta 100% → 80% e diz que não muda resultado |
| 7 | T01 e T03 | Na T01, abrir o "Excel Model … (read-only)", escrever "Teste B4" em "Name for the copy" e clicar "Save a copy" (a cópia abre como editável). Na T03, "New analysis": Mode **EC**; Analysis name **S1**; Category **A0** (Hatch Compact Regular); Reference ICEV **SELEÇÃO HATCH C**; Fuel scenario **Ethanol E100**; Test norm **NBR**; Distance curve **SAE_J2841_EPA_USA**; Emission factors **BR23**; Mass parameters **1**; Assembly **A-EF**; SPHEV Eco desmarcado; Parameter profile **Expert**; Combined power rule **Default factors**; Sizing **Calculated by the energy module (M3)**; "Create analysis" | A análise é criada, com A01 ExcelReference e A02 a A06 Calculated |
| 8 | T41 | Congelar e executar a S1 | A rodada termina sem erro |
| 9 | T31 | Escolher a S1; cenário Ethanol E100; unidade g CO₂e/km; aba "Contribution by life stage" | Coluna Total (g CO₂e/km): ICEV 65,96; HEV 61,90; SHEV 62,56; PHEV 61,34; SPHEV 58,08; BEV 63,43. Coluna Use · WTW: 40,02; 31,56; 29,78; 19,32; 18,20; 13,64. A legenda mostra a vida de 200.000 km em 14 anos e o UF de 74,18% (Calculated) |
| 10 | T31 | Mudar a unidade para kg CO₂e/vehicle | Total (kg CO₂e): ICEV 13.192,3; HEV 12.379,6; SHEV 12.511,3; PHEV 12.267,4; SPHEV 11.616,2; BEV 12.686,6. Production = berço ao portão da T05 (ICEV 4.511,6; BEV 8.223,8); Use do ICEV 8.004,5 |
| 11 | T31 | Aba "Use phase" (E100) | km por litro: ICEV 12,120; HEV 15,367; SHEV 16,287; PHEV 14,761; SPHEV 15,558. kWh por ano: PHEV 1.676,6; SPHEV 1.570,4; BEV 2.111,3. Eficiência do motor: ICEV 24%, HEV 27,6%, PHEV 28,98% |
| 12 | T31 | Aba "Fuel scenarios", veículo A01 ICEV | Cradle to grave (g CO₂e/km): Ethanol E100 65,96; Gasoline E30 153,65; Gasoline A 179,83; Diesel B15 140,67; Gas VMB B0 161,25. O diesel usa a eficiência do motor diesel (na planilha: 163,79; divergência B4-DIV-01). No A06 BEV, os cinco cenários dão 63,43 |
| 13 | T31 | Aba "Cumulative emissions" (E100) | Uma curva por motorização, começando no berço ao portão. Cruzamentos: HEV × ICEV por volta de 95.400 km; BEV × ICEV por volta de 133.100 km (o BEV fica abaixo depois) |
| 14 | T04, T41, T31 | Na S1, buscar "UF_METHOD" e escolher **Entered**; buscar "UF_ENTERED" e pôr **0,5**; Save; congelar e executar; T31 | Legenda com UF 50,00% (Entered). Use (g/km) do PHEV 23,73 e do SPHEV 22,43; Total 65,75 e 62,31. As outras motorizações não mudam, nem as massas (T25). Voltar UF_METHOD a Calculated ("Restore") |
| 15 | T04, T41, T31, T28 e T03 | Na S1, buscar "X27" e escolher **NBR_16567** na lista; Save; congelar e executar | T31: UF 84,79% (Calculated); Use do PHEV 17,38 e do SPHEV 16,34; Total 59,40 e 56,22. T28 com a S1 escolhida mostra o mesmo UF. Voltar a SAE_J2841_EPA_USA na mesma lista e salvar |
| 16 | T04, T29, T41, T31 | Na S1, buscar "X35" e pôr **0,25**; Save. Abrir a T29 com a S1; congelar e executar; T31, aba "Use phase" | T04: X37 (HEV) mostra 0,2875 e X39 (PHEV) 0,301875, calculados. T29, GE Compact: ICEV 25%, HEV 28,75%, PHEV 30,19%. Na T31 o uso do ICEV, do HEV e do PHEV cai. Voltar X35 ("Restore") |
| 17 | T03, T41, T31 | Criar uma análise **Free choice** com três veículos: SELEÇÃO HATCH C, HONDA CITY e BYD DOLPHIN MINI; congelar e executar; T31 | Três linhas, cenário E100, g CO₂e/km: BYD DOLPHIN MINI uso 12,22, total 52,56; HONDA CITY 31,88 e 66,68; SELEÇÃO HATCH C 40,14 e 67,61. Antes da 0.14, a comparação livre não tinha fase de uso |
| 18 | T01, exemplo | Abrir o modelo em Excel (read-only) e a T31 | A rodada do exemplo já tem a fase de uso (dimensionamento gravado): Total E100 (g/km) ICEV 65,96; HEV 61,69; SHEV 62,56; PHEV 61,34; SPHEV 58,08; BEV 63,43. A planilha dá 65,97; 60,78; 62,57; 61,35; 58,10; 63,45: a diferença vem do fim de vida e das reposições do B1 (B4-DIV-05) e, no HEV, da regra de potência combinada (B4-DIV-07) |
| 19 | T05 e T18 | Abrir com a S1 | O berço ao portão não mudou em relação à 0.13 (ICEV 4.511,6 … BEV 8.223,8) |
| 20 | Base | No PowerShell, numa cópia: `Copy-Item data\base_referencia.sqlite $env:TEMP\base_teste_b4.sqlite` e `.\.venv\Scripts\python.exe tools\load_b4.py $env:TEMP\base_teste_b4.sqlite` | P30 (M4) 4, P41 11, P42 9, P75 5; `foreign_key_check: 0 violacoes`, `integrity: ok`, ParamBaseHash `5bc38911f108b6b7` |

### Reteste dos ajustes de 07/12/2026

Com o patch dos ajustes aplicado e o Streamlit reiniciado. Os passos 1 a 20 acima já incorporam as mudanças; abaixo, só o que mudou na tela.

| # | Tela | O que fazer | O que deve acontecer |
|---|---|---|---|
| 21 | T01 | Abrir o aplicativo | "Parameter hash" `5bc38911f108b6b7` (era `9cf0528f…`; mudou só pela retirada do LPS_METHOD) |
| 22 | T26 | Aba "Catalogue", sem projeto | As onze linhas aparecem sem barra de rolagem, com o Gas VMB por último. Coluna Scenario: Ethanol E100, Gasoline E30, Gasoline A, Diesel B15, Gas VMB B0. Na T04 da S1, X20 = **0,27**, Save; T26 com a S1 escolhida: "Gasoline E27". Voltar X20 |
| 23 | T29 | Abrir sem projeto | Figura "BSFC map and load point shifting (LPS) — illustrative" no alto, com a explicação; a frase sobre LPS_METHOD não aparece mais |
| 24 | T03 | Escolher a S1 | Abaixo da tabela "Cases", o botão "Freeze and run": executa ali mesmo, mostra "Run … frozen and calculated" e o atalho para a T05 |
| 25 | T03 | "New analysis" em Free choice; abrir "Vehicles (FC)" e digitar "dolphin" | Veículos em ordem alfabética, com a motorização no nome ("BYD DOLPHIN MINI · BEV"); a lista filtra ao digitar. A T02 também em ordem alfabética |
| 26 | T04 | Na S1, buscar "Test Cycle", "Emission Factors List", "Fuel considered" e "Daily Distance" | Os quatro têm lista e "Save" (não há mais "Set in Project Configuration"). Trocar "Fuel considered in Graphs" para **Gasoline E30** e salvar: o título da análise (T03, T41) passa a "… Gasoline E30 & Electricity …" e a T31 abre no cenário Gasoline E30 depois de executar. Voltar a Ethanol E100 |
| 27 | T31 | Unidade kg CO₂e/vehicle; aba "Cumulative emissions" | Totais com separador de milhares (12.379,6 ou 12,379.6, conforme a T47). Curva acumulada com linha tracejada e um ponto por ano (0 a 14), título "GHG cumulative emissions per year"; ao passar o mouse, ano, km e kg CO₂e |

Se algo falhar, anote o número do passo e a mensagem na tela.
