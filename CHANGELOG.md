# Changelog

## 0.17.0 - Etapa E1 (sensitivity) — 08/12/2026

Summary: the sensitivity of the results to the parameters enters the calculator (T36). Four methods, as decided by the author: tornado with the P30 min./max. range; one at a time ±x% with elasticity (Δ% output ÷ Δ% parameter); combined scenarios, the ten of the workbook's R12 sheet (Monte Carlo Model Z:AI, mapped to P30 and stored as ratios to the nominal; the utility factor absolute) plus the user's own, saved by name with the lowest powertrain in each; and a sweep of one parameter with the crossings between powertrains. Five outputs: cradle-to-grave GHG, levelized cost, cradle to gate, mass and abatement cost. Each point is a complete run (mass, sizing, energy, use, cost) of a copy of the base run's frozen snapshot with the parameters changed and the derived ones recomputed, executed in a temporary copy of the project; only the summary stays (`C36`, keyed by base run and point hash, so a point is never calculated twice). Default set: the R10 parameters plus the cost ones (`P79`); free choice among the non-calculated parameters. Rules kept from the modules: the utility factor is varied as an entered value (`UF_METHOD = Entered`); the vehicle mass as the manual mass adjustment of T38 (`MassAdjustmentKg`), so the calibration and the equalization apply; the battery lifespan (`X75`) changes only the cost, as in the i3ET (the GHG of the replacement uses the M2 interval); shares and efficiencies are cut at [0, 1]. Fix found on the way: the B3 equalization rebuilt the calculated cases without the case's manual mass adjustment and calibration (`core/equalization.case_result`); no result changes without an adjustment. Parity is internal: the base point reproduces the base run, a point equals a run made by hand on T04, plus sign and scope properties (`tests/test_e1_sensitivity.py`). Traction battery over the vehicle life (author's decision of 08/12/2026): new option `BATT_METHOD = BatteryLife` (T16, T34, T04), off by default (`Workbook`, as the i3ET M2 P495/R500, whose manual count of replacements the author found inadequate). A replacement at each battery lifespan (`X75`) within the vehicle life, with the production of the new battery and the end of life of the removed one in its year; at the vehicle end of life, allocation by use: the vehicle bears the used share of the last battery's end of life and receives a credit for the unused share of its production when it has a second life (`BATT_SECOND_LIFE`, 0 to 1, default 1). The battery then weighs vehicle life ÷ battery life cycles. The credit is a column of its own in T31 (`C26.SecondLifeCreditKg`) and a sub-stage in T18; the life-cycle cost follows (replacements paid in their year, the unused share returned as residual value). Divergence E1-DIV-02 (`docs/05i`). Runs can be named (`D09_Run.RunName`): when freezing (T41, T03) or later on T41; unique within the analysis, not part of the frozen inputs or the InputHash; run selectors show "S3 · name". Schema 0.17 (S29, S30): `P77`, `P78`, `P79`, `D23`, `D24`, `C36`; new columns `C16.BatteryEoLShare`, `C16.SecondLifeCreditKg`, `C26.SecondLifeCreditKg`, `D09_Run.RunName`; P30 `BATT_METHOD`, `BATT_SECOND_LIFE`; `ParamBaseHash` `d9b3fdcd…` → `3167188e…` (no result changes with the defaults). Documentation: `docs/23` (version d, sections 9 and 10), `docs/24`, `docs/05i`. The Monte Carlo (T37) is stage E2.

## 0.16.0 - Bloco B6 (life-cycle cost, module M6) — 07/12/2026

DOI: [10.5281/zenodo.24971959](https://doi.org/10.5281/zenodo.24971959)

Summary: the life-cycle cost enters the calculator. Vehicle price from the cost per kg of three mass groups and the cost per kWh of the traction battery, times the Brazil/USA factor of the category; yearly cash flow over the vehicle life (purchase and disposal or resale, Price-table financing, energy at energy parity or own prices, insurance and license, maintenance and repair, taxes, chargers and battery replacement, valued carbon of the whole life); present values, levelized cost per km and per vehicle, and abatement cost against a chosen comparator, by default without the carbon cost. Reference: `LCA_LV_i3ET_20261207.xlsx`, the workbook with the M6 corrections made by the author on 07/12/2026 (Brazil/USA factor, abatement, subsidy, license, energy price, Price table, carbon of production). Author decisions: corrective maintenance emissions as an option, off by default (`CM_EMISSIONS`); carbon of replacements and end of life in the year they happen (`LCC_CARBON_TIMING = ByEvent`; `AtPurchase` reproduces the workbook); cost for the five fuel scenarios; horizon = vehicle life in years, 5 to 25 (rule I85); display in US$ or R$. Parity: M6 tables and results at 1e-9 with the workbook inputs; full run at 1e-5 on the levelized cost (E100, gasoline E30 and diesel B15, the last two from copies recalculated in LibreOffice). Screens T34 (parameters), T35 (life-cycle cost) and T45 (abatement cost); T01 diagram linked to T35. Schema 0.16 (S26 to S28: `P45`, `P46`, `C29` to `C31`, `C26.CorrectiveKg`); `ParamBaseHash` `8afc1d63…` → `d9b3fdcd…` (no result changes with the defaults). Documentation: `docs/21`, `docs/05h`, `docs/22`.

- **Adjustments from the author's test (08/12/2026).** T34, T35, T45: numbers in the project display format (T47): shares in % in the T34 editor, summaries, captions and chart axes and tooltips. T03: "Mass parameters" shows "1 · Original (2025-08-18)" with help. T04: "Module" filter, "also on" with the other screens that show each parameter, and the table "Other inputs of this analysis" (inputs that are tables, with the choice of the analysis and a shortcut to their screens; `ui/param_index.py`). Test script `docs/22`, steps 17 to 21.


- **B6, passos 3 e 4: gabaritos e núcleo (07/12/2026).** Gabaritos da gasolina E30 e do diesel B15 de cópias da planilha recalculadas no LibreOffice com o combustível da análise trocado (`tools/recalc_workbook.py` aceita atribuições "CÉLULA=valor"; `tools/extract_b6_reference.py`, chave `fuels`). Núcleo `core/lcc.py` (preço do veículo, curvas de depreciação e de manutenção, preços da energia, emissões valoradas por ano, fluxo de caixa com Tabela Price, valores presentes, custo nivelado e abatimento) e rodada `core/lcc_run.py` (C29 a C31 para os 5 combustíveis; comparador padrão = ICEV do mesmo combustível). Paridade: as seis tabelas anuais e os resultados do M6 a 1e-9 com as entradas da planilha; a rodada completa a 1e-5 no custo nivelado (E100, E30, B15). Emissões da manutenção corretiva com `CM_EMISSIONS` ligada: C26 ganha `CorrectiveKg`, a curva C27 e a T18 (C35, sub-etapa CORRECTIVE) passam a incluí-la. Divergências em `docs/05h` (B6-DIV-00 a 07). Ainda sem telas.
- **B6, passos 1 e 2: especificação, base e esquema (07/12/2026).** Referência: `LCA_LV_i3ET_20261207.xlsx`, com o M6 corrigido pelo autor (fator Brasil/EUA, abatimento, subsídio, licença, preço da energia, Tabela Price e carbono da fabricação; `docs/21`, seção 3). Decisões do autor: emissões da manutenção corretiva como opção desligada (`CM_EMISSIONS`, `CM_SERVICE_FACTOR`); carbono do ciclo de vida por evento (`LCC_CARBON_TIMING`); abatimento com comparador escolhível e sem a parcela de carbono por padrão; paridade energética com preço próprio opcional; custo para os 5 combustíveis; horizonte = vida em anos, de 5 a 25 (regra I85); fluxo de caixa anual; exibição em R$. Esquema 0.16 (S26 a S28): `P45_CostGroup`, `P46_CostRule`, `C29` a `C31`; 17 parâmetros novos em `P30`; `X121` (preço do carbono) passa a aceitar valor do usuário. Carga: `tools/load_b6.py`. Gabarito: `tools/extract_b6_reference.py` → `tests/fixtures/b6_reference.json`. `ParamBaseHash` `8afc1d63…` → `d9b3fdcd…` (nenhum resultado muda). Ainda sem núcleo nem telas.

## 0.15.0 - Bloco B5 (lightweighting, module M5) — 07/12/2026

DOI: [10.5281/zenodo.24945954](https://doi.org/10.5281/zenodo.24945954)

Summary: lightweighting enters the calculator. Part of the mild steel of body and chassis (groups A and B) is replaced by six substitutes (HSLA steel, aluminium sheet and extrusion, CFRP, GFRP, magnesium), each with the share of steel it replaces and its substitution ratio; the HSLA factor is mild steel's × `LW_HSLA_EFR` (1.2, M5 D32). The scenario is set per analysis (`D06.LightweightingOn`, mirrored by `X130`; shares, ratios and costs in P30, all editable: `X124`, `X125`, `X133` and `X134` stop being calculated). The run lightens the vehicle after the mass calibration and before the totals, so cradle to gate, operating mass, energy and cradle to grave are those of the lighter vehicle, and the equalization resizes motor, generator and battery, as the workbook's circular equalization does (rules I79 to I84; the fixed-sizing option was dropped by the author). Effect per case and material in `C28` (mass, GHG and raw-material cost). Library of the 45 materials of the 3-LWP sheet (`P44`) and the M5 material map (`P76`). Screens T32 (scenario, material balance, before and after, sweep of the steel share replaced, as the workbook's R11) and T33 (library). Parity with a copy of the workbook recalculated in LibreOffice with lightweighting on (`tools/recalc_workbook.py`, `tools/extract_b5_reference.py`): M5 formulas 1e-12; fixed point of the equalization 5e-4 (B5-DIV-02). Schema 0.15 (S23 to S25); `ParamBaseHash` `5bc38911…` → `8afc1d63…` (no result changes with lightweighting off). Documentation: `docs/19`, `docs/05g`, `docs/20`.

- **Ajustes do teste do autor (07/12/2026).** T31: gráfico acumulado com área 16:9 e legenda numa linha. T03: sai o "Parameter profile" (a profundidade fica na T04) e a criação se divide em "Fixed for this analysis" e "Starting values". Teores de aço substituído (X132 a X137): a soma não pode passar de 100% na T04, T32 e T48 (`core/control_params.check_steel_shares`, regra I79); X131 formatado em %. Gráficos das telas de resultados (T05, T22 a T25, T31, T32) com o rótulo CaseKey-Powertrain. T32 "Before and after": rodadas com o estado da redução, padrão sem → com e aviso quando as duas estão no mesmo estado. T04: lista "Run", logo abaixo de "Analysis", para consultar os valores congelados de cada rodada, com as diferenças em relação aos atuais. Roteiro `docs/20`, passos 17 a 23.

## 0.14.0 - Bloco B4 (use phase and life cycle, module M4) — 07/12/2026

DOI: [10.5281/zenodo.24931589](https://doi.org/10.5281/zenodo.24931589)

Summary: the use phase enters the calculator. Vehicle fuels and blends (P41): energy content by volume and well-to-wheel factor by energy of the components, never stored for a blend; the anhydrous ethanol factor is the hydrated one × `F100R`. Daily-distance curves (P42: SAE J2841, NBR 16567, WLTC) scaled to the annual distance of the project; the utility factor of the plug-ins is computed in each run (`UF_METHOD = Calculated`, or `Entered` with `UF_ENTERED`) and the same value replaces `X30` in the M3. Consumption and emissions for five fuel scenarios (E100, gasoline C, gasoline A, diesel B, vehicular methane), each with the engine efficiency of its own family; HEV and PHEV engine efficiencies always from the ICEV efficiency × LPS factors, as in the workbook. Cradle to grave = vehicle life of the B1 (C35: production, replacements, end of life) + use, per km and per vehicle, with the cumulative curve by year and the crossings between powertrains (C23 to C27). Cases outside the equalization (recorded sizing, free choice) get the energy of the M3 without sizing. Screens T26 to T31; T01 diagram linked to T22, T23, T28 and T31. Schema 0.14 (S20 to S22); `ParamBaseHash` `83a6b8cd…` → `5bc38911…` (no M1–M3 result changes). Documentation: `docs/17`, `docs/05f`, `docs/18`. P24 and P25 are unchanged: they remain the energy carriers of the assembly.

- **Ajustes do teste do autor (07/12/2026).** T04: combustível (X19), ciclo (X31), curva de distância (X27) e lista de fatores (X90) passam a ser editáveis, gravando no mesmo lugar que a T03 (`core/control_params.set_config`); a T03 troca os campos livres "Fuel scenario" e "Distance curve" por listas. T03: botão "Freeze and run" com a mesma validação da T41 (`ui/flow.freeze_and_run`). Retirado o `LPS_METHOD`: HEV e PHEV sempre ICEV × fatores LPS, e X37, X39, X42, X44, X47 e X49 são recalculados nos valores efetivos (o hash da base muda de `9cf0528f…` para `5bc38911…`; nenhum resultado muda). T29: figura ilustrativa do mapa de BSFC e do LPS, no espírito da Figura 2.2 da tese (`tools/make_lps_figure.py`). Rótulos dos cenários de combustível acompanham os teores X20, X21 e X22 ("Gasoline E27"). Tabelas das telas do B3 e do B4 com separador de milhares da T47, mantendo os valores numéricos para ordenar. T26: catálogo sem barra de rolagem. T31: curva acumulada como o gráfico do Control Panel, tracejada e com um ponto por ano. T02 e T03: veículos em ordem alfabética, com a motorização no nome. Roteiro `docs/18`: configuração da S1 no passo 7, passos 15, 16 e 20 revistos e reteste (21 a 27).

## 0.13.0 - Bloco B3 (energy and sizing, module M3) — 06/12/2026

DOI: [10.5281/zenodo.24903251](https://doi.org/10.5281/zenodo.24903251)

Summary: the energy module (M3) enters the calculator. Six test cycles second by second and four norms (P37 to P39); rules of each powertrain (P40); forces, power and energy in each second with regenerative braking; energy intensity at the wheel, from the tank and from the plug; power sizing with the margin of the reference ICEV computed in each run; battery sizing by range or by a chosen parameter; and the equalization of mass, power and battery. The equalized comparison is calculated by default for any reference ICEV (T03 now offers the reference ICEV and the sizing source); the example project keeps the sizing recorded in the workbook. Twenty typed values of the workbook become parameters of P30, among them the HEV/SHEV battery and the operating mass, now split into driver and fuel as an option. Screens T19 to T25 and T44; T04 offers option lists for choice parameters. Parity with the workbook: 48 M3 columns (1e-12), M4 sizing rows (1e-13), equalization fixed point (1e-6). Schema 0.13; `ParamBaseHash` `54738fcc…` → `83a6b8cd…` (no M1–M2 result changes). Documentation: `docs/15`, `docs/05e`, `docs/16`; The tables of T19 and T22 to T25 and T44 follow the project's display format (T47). T01 shows the hash of the reference base even with no project open, and flags a project built on an earlier base; screen catalog `docs/14` regenerated with the B3 screens (menus now read from `ui/navigation.py`). The blocks below are the history of the development.

- **B3, passo 5: telas (06/12/2026).** T19 Test cycles, T20 Performance parameters e T21 Powertrain architecture (Auxiliary Data; T19 e T21 abrem sem projeto); T22 Energy results, T23 Power sizing, T24 Battery sizing, T25 Equalization e T44 Autonomy sweep (Results). Apoio comum em `ui/energy.py`. Testes em `tests/test_telas_013.py`. `docs/15`, §10.
- **B3, passo 4c: equalização na rodada (06/12/2026).** Comparação equalizada calculada pelo M3, padrão da 0.13 (decisão 2 do autor): `analysis.create_ec` com `cfg['sizing']` `Calculated` (padrão) ou `ExcelReference`; escolha na T03 ("Sizing of the equalized powertrains"). Com outro ICEV de referência, as cinco motorizações deixam de ficar `Pending` e são calculadas: motorização da configuração gravada da categoria e carroceria do veículo de referência (IDVP 6 a 14, 27, 28). `core/b3_run.py` congela as entradas do M3 no instantâneo (norma, coeficientes de estrada, cilindrada, potência do ICEV de referência), equaliza na execução e grava `C17` a `C22`. O projeto de exemplo continua com o dimensionamento gravado na planilha. Documentação: `docs/15`, §9.
- **B3, passo 4 (núcleo), 06/12/2026.** `core/cycles.py` (CY1 a CY4: ciclos, normas com os pesos do projeto, estatísticas, agregação), `core/energy.py` (EN1 a EN5: forças, potência e energia segundo a segundo, frenagem regenerativa, resumo por ciclo e por norma), `core/sizing.py` (SZ1 a SZ5: eficiência do caminho, energia do tanque e da tomada, potência com a folga do ICEV de referência calculada a cada rodada, bateria pela autonomia ou pelo parâmetro, massa adicional Standard ou Separate e o laço de equalização) e `core/equalization.py` (liga o dimensionamento ao cálculo de massa da Fase A). Paridade com a planilha: as 48 colunas do M3, linhas 15 a 45 (diferença máxima 1e-12); o M4, linhas 52 a 90 e 160, nas seis motorizações (1e-13); e a equalização da categoria A0, que, partindo de massas 15% abaixo, converge em 10 passadas para o ponto fixo gravado pela planilha (1e-6). Com a regra de potência combinada padrão do aplicativo, o HEV equalizado fica 32 kg mais pesado que na planilha: herda a divergência A2 da Fase A (`docs/05a`); com a regra de paridade (`ExcelParity`), é igual. Parâmetro novo `M4P160` (auxiliares do híbrido série, 0,8; 20 parâmetros do M3 ao todo). `ParamBaseHash` → `83a6b8cd…`; regressão recongelada difere só no hash. Ainda sem gravação em `C17`–`C22` nem telas.
- **B3 (M3, energia e dimensionamento), passos 2 e 3 (06/12/2026).** Esquema 0.13 (`core/schema.py`, blocos S17 a S19): `P37_TestCycle`, `P38_TestCyclePoint`, `P39_TestNorm`, `P40_PowertrainSystem` (parâmetros, no `ParamBaseHash`) e `C17` a `C22` (resultados por rodada). Dezenove parâmetros novos em `P30` (vinte com o `M4P160` do passo 4) (decisões do autor de 06/12/2026): doze fatores que estavam digitados no M3, no M4 e no Control Panel (entre eles `M4W73`, bateria de HEV e SHEV, 2,3 kWh, e `M4U75` a `M4Y75`, tanque por motorização) e sete da massa adicional separada em motorista e combustível (`AM_METHOD`, padrão `Standard` = 136 kg da NBR 6601 para todas as motorizações, como na planilha; `Separate` = `AM_DRIVER` 75 kg + tanque × enchimento × densidade, BEV sem combustível). Fixtures: `tools/import_cycles.py` (6 ciclos, 8.272 pontos; 4 normas; regras das 6 motorizações) e gabarito `tests/fixtures/b3_reference.json` (`tools/extract_b3_reference.py`, planilha `LCA_LV_i3ET_20261119.xlsx`). Carga numa base pronta: `tools/load_b3.py`. Dicionário: `docs/15-dicionario-de-dados-b3.md`; inventário regerado. O `ParamBaseHash` muda (`54738fcc…` → `859d2838…`) e nenhum resultado muda: a regressão recongelada difere só no hash. Ainda sem núcleo nem telas do B3.
- Regras de integridade: o par do modelo de bateria do usuário passa de I44 e I45 para I61 e I62 (`docs/09`, `core/user_assets.py`, T46). I44 e I45 ficam só com a calibração de massa, como no código, nos testes e no Manual do motor de cálculo. Nenhum resultado muda.
- Documentação: o README e o resumo da 0.12.0 diziam que o master importa as séries do Anuário ANFAVEA no aplicativo. Não importa: P60, P71 e P72 entram por `tools/import_anfavea.py`, `tools/import_fleet_characteristics.py` e `tools/load_b2.py` e só aparecem na T42. A tela de importação (T49) fica planejada para o módulo de frota.

## 0.12.0 - Bloco B2 (imports, market data and reference vehicles) — 06/12/2026

DOI: [10.5281/zenodo.24892740](https://doi.org/10.5281/zenodo.24892740).

Summary: the master imports the PBEV INMETRO tables (T39) and the FENABRAVE bulletins (T40),
keeps each of these two sources as a library with one table adopted in the application (the
ANFAVEA yearbook series are loaded by scripts and only shown in T42; corrected on 06/12/2026), associates every market vehicle with a PBEV INMETRO record and computes the
weighted reference vehicles (T42). Local accounts with Master and User roles (T01). The data
dictionary inside the base (P01) is complete and, with the market-data tables, outside the
`ParamBaseHash`: the hash changes once from 0.11.0 (`c972269f…` → `54738fcc…`) and no result
changes. Schema 0.12. The blocks below are the history of the development (B2a to B2f).

### B2f (03/12/2026)

- T39 (PBEV import) reformulada: a tabela de uma edição abre com Category, Brand, Model, Version, Engine e Propulsion type, e "Show all columns" mostra as 24 colunas do PBEV; filtro por marca ou modelo. As abas da importação (arquivo, adicionados, removidos, alterados) usam as mesmas colunas; "Changed" mostra o consumo da base e o do arquivo.
- Associação de cada veículo de mercado a um registro de cada edição do PBEV (`P73_PBEVAssociation`; decisão de 03/12/2026): a importação sugere pela semelhança de marca e modelo, só entre registros de propulsão compatível com a motorização, e o master escolhe o registro de cada veículo na T39 (origens Workbook, Suggested, Master). As 92 associações da planilha entram como Workbook (a sugestão reproduz 87; das outras 5, 3 são associações da planilha a registros de outra propulsão, para revisão do autor).
- Gravação de edições novas do PBEV pela T39 (todos os registros, inclusive repetidos; decisões 6 a 8 do `docs/11` resolvidas).
- `P36`, `P28`, `P55`, `P50` e `P73` passam a editoriais (fora do `ParamBaseHash`), como as da FENABRAVE: nenhuma conta as lê.
- Biblioteca do PBEV na T39: toda tabela importada é gravada com título editável (`P36.TitlePBE`) e aparece na biblioteca mesmo com as associações incompletas; a associação da tabela anterior vale como recomendação para a nova (origem `Previous`), com alerta quando a versão ou o modelo sumiu ou a propulsão não serve (`P73.AlertLink`).
- Tabela adotada no aplicativo, explícita, em cada biblioteca (FENABRAVE e PBEV INMETRO; nova `P74_AdoptedEdition`, decisão de 06/12/2026): as da planilha começam adotadas (FEN2025, PBEV2026); tabela importada entra sem ser adotada; botões de adoção na T40 e na T39. Na FENABRAVE, a adotada no aplicativo é sempre a série do seu ano. T39 passa a "PBEV INMETRO import".
- Núcleo `core/market_data.py`, blocos MD12 e MD13; testes `tests/test_pbev_link.py`.

### B2e (03/12/2026)

- P01 (dicionário de dados dentro da base) passa a ser editorial: sai do `ParamBaseHash` e é regenerada por `tools/load_dictionary.py` da mesma fonte do inventário de tabelas (`docs/13`). Agora cobre todas as tabelas (805 colunas de 105 tabelas depois do B2f; antes, 54 tabelas e 358 colunas), e a R44 das exportações sai completa. Com a saída das tabelas do PBEV (B2f), o `ParamBaseHash` da 0.12.0 muda uma única vez em relação à 0.11.0, de `c972269f…` para `54738fcc…`; nenhum resultado mudou (regressão recongelada: só o hash difere; o projeto de exemplo foi refeito e o `R45` é idêntico, 263 valores). Atualizações futuras da P01 não mudam o hash.
- CSV com fim de linha `\n` em qualquer sistema (`core/formatting.py`, `core/export.py`): no Windows o pandas gravava `\r\n` e o mesmo projeto exportava arquivos diferentes conforme a máquina (falha de `test_csv_nao_arredonda_salvo_pedido` no Windows).

### B2d (23/11/2026)

- T40: seletor "Select a bulletin to view or adjust" (qualquer edicao gravada, a adotada ou so da biblioteca); as abas "All models" e "Adjusted by the author" passam a mostrar a edicao escolhida; nova aba "Adjust the units of this bulletin" para redistribuir unidades entre as motorizacoes de um modelo (o total do modelo nao muda; grava como `Master`); botao "Adopt ... as the weighting of its year" para adotar uma edicao guardada (as outras do mesmo ano viram historico).
- T40: veiculos do boletim que nao estao na Lista de Veiculos de Mercado aparecem numa lista com caixa por linha ("Select all"), com motorizacao, carroceria e porte para o Master escolher; o botao "Include in the Market Vehicle list" cria cada um como **pendente** (`P26.IsPending = 1`): pareia com o boletim, mas fica fora das listas do usuario (T02, T03), da ponderacao (T42) e do `ParamBaseHash` ate ter parametros (T09-T11). O que ficar de fora nao e gravado com a edicao (importacao parcial); ao reabrir o boletim a mesma lista reaparece. `schema.apply_012` acrescenta a coluna e a linha no dicionario; o `ParamBaseHash` nao muda.
- T40: caixa "Adopt this edition" ao salvar a edicao; desmarcada, a edicao fica so como historico e a adotada do ano continua valendo.
- Contas locais e papéis na T01 (antecipado da Fase C): e-mail e senha (PBEV, FENABRAVE e ANFAVEA só para o Master), cadastro como User, Master promove, rebaixa e transfere o papel, o último Master é protegido, bloqueio após 5 erros; senha em PBKDF2 no arquivo local `local_accounts.sqlite` (fora do git). A senha de instalação (`I3ET_MASTER_PASSWORD`) só cria o primeiro Master. T39, T40, T42 e T48 não têm mais campo de senha.

- T40: o topo mostra, por edição, o semitotal do informativo (V, CL, V+CL; novas colunas `BulletinUnitsV` e `BulletinUnitsCL` na P48) × o adotado. Conferência dos totais do boletim × adotado (V, CL, V+CL, mais os modelos fora do catálogo) e por modelo, que reage ao que o Master digita; as motorizações de cada modelo ficam uma embaixo da outra; a edição gravada mostra os totais adotados por classe. A senha de instalação é lida do `secrets.toml` mesmo com BOM (PowerShell 5).

### B2c (23/11/2026)

- Decisão 18: o fator da área frontal (0,85) é o parâmetro `FRONTAL_AREA_FACTOR` da P59; o `ParamBaseHash` mudou para `c972269f…` e a regressão congelada foi atualizada.
- Decisão 17: os segmentos da P70 são editáveis pelo Master na T42 (coluna `Origin`); o padrão é o do Excel e pode ser restaurado.
- Decisão 19: a T42 calcula a referência de qualquer motorização e mostra os veículos de mercado mais próximos da referência ponderada (a título de ilustração).
- Decisão 11: uma série FENABRAVE por ano (`save_edition` só aceita acumulado de janeiro, adota a edição mais recente de cada ano e marca parcial); a T42 escolhe o ano.
- Decisão 24: P72 recebe a série 1957–2025 da aba Fleet Characteristics do i3EF (`SourceName = 'i3EF'`; antes de 2016 vale o i3EF, de 2016 em diante fica só para comparação); `tools/import_fleet_characteristics.py`.

### B2b (22/11/2026): divisao por motorizacao, ANFAVEA e FENABRAVE

- P72_FleetLicensingByPowertrain (330 linhas): emplacamento ANFAVEA 2016-2025 por combustivel/tecnologia (2.2.8, 4 classes), eletrificados por tecnologia (2.2.9, automoveis e comerciais leves) e cilindrada (2.2.10, automoveis, sem eletricos); importada por `tools/import_anfavea.py`; formato longo, cada linha confere o total da fonte.
- Decisoes do autor: 4 (leitura direta do PDF; `pdfplumber==0.11.9` entra em `requirements.txt`; a 0.11.10 exige Pillow>=12.2, incompativel com o Streamlit 1.41.1, que pede Pillow<12), 5 (edicoes do master na base de referencia, publicadas por commit; edicoes do usuario por arquivo, Google Drive/OneDrive na Fase C), 9 (uma linha por modelo e motorizacao; candidatas: informativo → edicao anterior → PBEV → master), 13 (recalculo da C33 opcional e exportavel para Excel), 14 (Anuario ANFAVEA 2026; vale a edicao mais recente).
- Esquema: `P47` ganha `UnitsReported`, `UnitsPrevious`, `UnitsPBEV`, `SplitMethod`, `SplitBasis`; `P60` passa a ter `SourceEdition` e `IsAdopted` (ANFAVEA 1957-2025 e total FENABRAVE 2025); nova `P71_FleetEstimate` (frota estimada 2000-2025). `ParamBaseHash` inalterado.
- `core/market_data.py`: MD8 (tabelas do Anuario), MD9 (candidatas de divisao, gravacao da edicao), MD10 (quadro design x motorizacao), MD11 (comparacao e exportacao Excel). `tools/import_anfavea.py`.
- T40: candidatas lado a lado, digitacao do master, gravacao e exportacao; T42: tres niveis de cobertura (6 referencias, 50+50, total FENABRAVE), quadro design x motorizacao e exportacao Excel.
- Correcao: o 2.424.281 e a soma dos rankings 50+50 (inclui van e chassi), nao um total; o total de mercado e 2.549.462 (FENABRAVE Ed. 276).
- 496 testes passam.

Added (21/11/2026)
- Schema 0.12, block S15: `P48_MarketSalesEdition`, `P47_MarketSales` (FENABRAVE licensing by
  model), `P60_FleetLicensingTotal` (ANFAVEA), `P70_ReferenceSegment`; editorial tables (outside
  `ParamBaseHash`), not copied to project files. Loaded by `tools/load_b2.py` from
  `data/csv/fase_b`, built by `tools/import_fenabrave.py`.
- `core/market_data.py`: name normalisation, FENABRAVE bulletin and PBEV table readers,
  catalogue matching (exact, split by powertrain, differs, none), weighted reference vehicles
  (C33: reproduces the 60 averaged values of the Excel model and the 82.9% coverage), PBEV
  edition comparison.
- T39 PBEV import, T40 FENABRAVE import, T42 Weighted references (Auxiliary Data; master user
  only; compare and show, they do not write). Decisions pending: `docs/11`, section 5.

## 0.11.0 - Bloco B1 (M1 and M2 complete)

Changed (21/11/2026)
- Projects are saved in a fixed folder (`ui/storage.py`: `I3ET_PROJECTS_DIR` or `local_settings.json`),
  listed on Home ("Saved projects") and kept after a restart; without a folder the old temporary
  mode stays (cloud). The storage module is the single door for the future server storage.

Changed (20/11/2026)
- T08 Export: new "Prepare Excel, CSV and report" for a frozen run (tables R00-R15 recalculated
  from the snapshot, validated), following the T47 display format; JSON stays full precision.
  T05 and T06 show indicators in the T47 format (`formatting.indicator`). T16 has no quantities
  of the format classes (km intervals), so it is unchanged.
- T15 Emission factors and T17 End of life now follow the display format of T47 (decimal places
  and units); before, they showed the raw values. History and corrections keep full precision.
- T14 Materials and recipes: new "All groups (vehicle bill of materials)" option in the Group
  list. It sums the mass of each material over all GREET groups of one vehicle of a frozen run,
  with a switch to include or leave out the traction battery (`core.materials.vehicle_bill`).
- Mass calibration follows parameter 25: a known mass (market vehicle) is calibrated
  automatically (gap goes to Body and Chassis by the estimated share); a calculated parameter 25
  (theoretical vehicle) is not allocated. New D07.MassCalibrationMode (ON/OFF) and C34.MassBasis
  values; T38 shows the basis and the automatic switch.
- T18 Vehicle life merges the 0.9 Results screen and the 0.11 Vehicle life screen (tabs: life
  stages, initial production, GREET group, material, battery, assembly); the 0.9 page moved to
  `_superados/`. `core.run.recompute` rebuilds the cradle-to-gate detail of a frozen run.
- Reference fixture regenerated from LCA_LV_i3ET_20261119.xlsx: the six PBP_BISD columns
  (CX:DC) now follow the P495 switch and match the replacements of the app (B1-DIV-03 closed).

Added
- Screens T12 Subsystems, T13 Mass parameters, T14 Materials and recipes,
  T15 Emission factors, T16 Maintenance, T17 End of life, T18 Vehicle life,
  T38 Mass validation, T46 Battery and assembly.
- Results tables C15 (replacements), C16 (end of life), C34 (mass validation),
  C35 (vehicle life by stage) and report tables R12 to R15.
- User copies of recipes (U-), batteries (UB-), assemblies (UA-), emission-factor
  versions and mass-parameter sets (UM-), merged in memory at load time; the
  reference data are never altered. Changes to emission factors are logged (D19).
- Mass calibration with the body share of the adjustment; end-of-life methods
  (glider + battery, aggregate vehicle, excluded); maintenance with replacement
  events counted per interval.
- Schema 0.11: `D06_Analysis.EoLMethod` and `D07_AnalysisVehicle` columns
  `DeclaredMassKg`, `MassAdjustmentKg`, `MassBodyShare`, `DeclaredSource`.
- `docs/05c-lista-de-diferencas-b1.md`: differences from the spreadsheet for the
  author to decide.

- T47 Display format and table `D22_FormatSetting` (`core/formatting.py`): decimals per quantity,
  kg/t, % or fraction, separators, CSV separator, scientific-notation threshold, profiles default,
  article and audit. It changes only the display (screens T13, T14, T18, T38, T46, the HTML report,
  XLSX cell formats and CSV); calculations and frozen results are never rounded, and the CSV is rounded
  only on request. Without a saved format the exports are as before.
- Emission-factor lists of type Typed can be corrected in the project (decision 11): `D05` no longer
  has a foreign key to `D04`; Published lists are locked and can be copied to a Typed version
  (`ef_edit.copy_to_typed`); results show "Typed, altered"; the corrections can be exported (T15).

- Your own mass-parameter sets (UM-) and assembly versions (UA-), and your emission-factor
  lists, can be chosen in an analysis (T03): `D02` and `D06` no longer have a foreign key on
  `IDMPV` and `IDAPV` (rule I60).

Changed
- I53 also covers UA- and UM- versions (`user_versions` in the snapshot).
- I53: a frozen run stores the hash of the effective emission factors of user or altered lists
  (`emission_factors` in the snapshot); executing it after the factors changed is refused.
- T12: the caption on IDSG 43 no longer calls row 37 of M1 a defect: it is the hybrid combination
  module (additional mass), with its own parameters and GREET group D.
- Mass calibration (T38): the difference between declared and estimated mass is split between Body
  and Chassis in proportion to the estimated masses (`s = A_est/(A_est + B_est)`), unless the user sets
  `s`. The GREET Body/Chassis proportion (P63) is only a diagnostic (`C34.BodyShareEstimated`,
  `C34.BodyShareReference`); the T38 warns when the two differ by 5 points or more.
- The 0.9 emission-factor page was superseded by T15 (kept under `_superados/`).
- Runs store the B1 choices and the hashes of user recipes in the snapshot, only
  when they exist, so earlier run hashes do not change.

Known limitations
- UA- and UM- versions cannot yet be chosen in an analysis (foreign keys in D06/D02).
- Frozen emission factors (I53) are not enforced.

## 0.10.0 - Fase A
Project identity, analysis setup, control-panel parameters and frozen runs.
