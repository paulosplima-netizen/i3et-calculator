# i3ET Calculator

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.22867012.svg)](https://doi.org/10.5281/zenodo.22867012)

**Light Vehicle Cradle-to-Gate Carbon Footprint**

A calculator for the mass and the cradle-to-gate greenhouse gas emissions of light
passenger vehicles. It reimplements modules M1 (mass) and M2 (manufacturing GHG) of
the **i3ET** model — *Integrated Economic, Energy and Environment Transport Model* —
as an auditable, testable program.

Developed at **NIPE/UNICAMP**.

---

## ⚠️ Licensing: the code is open, the data is not

This repository carries three different licences. Please read before reusing anything.

| Layer | Path | Licence |
|---|---|---|
| Code | `core/`, `ui/`, `pages/`, `app.py`, `tools/`, `tests/` | **MIT** — see `LICENSE` |
| Documentation | `docs/` | **CC BY 4.0** — see `docs/LICENSE` |
| Data | `data/` | **Not open.** GREET-derived factors are restricted to **non-commercial use** — see `data/NOTICE.md` |

A single `LICENSE` file at the root would suggest MIT covers everything. It does not.
The emission factors derived from GREET (UChicago Argonne, LLC) may be redistributed
for non-commercial use only, and carry attribution requirements. If you need
commercial use, replace the emission factor version — the architecture makes that a
parameter choice, not a rewrite.

---

## What it calculates

For a given vehicle and scenario:

- **Mass**, broken down by subgroup, by GREET group and by material (kg);
- **Cradle-to-gate GHG emissions**, broken down the same way (kg CO₂e, GWP-100, IPCC AR6);
- **Vehicle assembly** emissions, either read from the emission factor table or
  computed process by process;
- A **coverage figure**: how much of the vehicle's mass has no published emission
  factor in the chosen version. A missing factor is absence of data, not zero
  emissions, and every result says so.

System boundary: raw material extraction through the factory gate. The use phase,
end-of-life and lifetime replacements are out of scope — they belong to modules M3
to M6 of the i3ET and to later versions of this tool.

---

## Design principles

**The core is pure.** `core/` never imports the user interface, never reads files on
its own and never prints. Tables in, tables out. The same code runs in the web app,
in a notebook and in the test suite.

**Every join is declared.** No positional matching. Every relationship between tables
goes through an explicit foreign key that the database enforces.

**Version is a key, not a footnote.** The mass parameter version, material recipe,
emission factor version and assembly parameter version are part of the key of every
result. Two results are comparable only if the versions are stated.

**The reference base is immutable.** Users create scenarios and vehicles, and may add
their own emission factor versions in their project file. The reference parameters are
never modified — which is what makes results reproducible.

**Nothing is presented that cannot be reconciled.** Mass and emissions must close
across subgroups, groups, materials and totals to within 1e-9 relative. A failed
invariant blocks export.

---

## Status

Under development. The reference database is built and validated, the calculation
core reproduces the i3ET — mass on all 72 configurations of the spreadsheet (39 exact,
33 explained by a module that is out of scope) and cradle-to-gate emissions on the
twelve project vehicles — and the seven screens of the web interface run. Version
0.9.0 is published.

**Version 0.11.0 ("Bloco B1") completes modules M1 and M2**: subsystems and mass
parameters (T12, T13), materials and recipes (T14), emission factors (T15),
maintenance (T16), end of life (T17), vehicle life by stage (T18), mass validation
(T38) and battery and assembly models (T46). Users can keep their own copies of
recipes, batteries, assemblies, emission-factor lists and mass-parameter sets without
touching the reference data; every choice is stored in the frozen run. Schema 0.11
adds the end-of-life method and the declared mass to the analysis. Where the
calculator differs from the spreadsheet on purpose, `docs/05c-lista-de-diferencas-b1.md`
lists each case for the author to decide. See `CHANGELOG.md`.

**Version 0.12.0 ("Bloco B2") brings in the market data.** The master user imports the
PBEV INMETRO tables (T39) and the FENABRAVE licensing bulletins (T40); each of these two
sources is a library with one table explicitly adopted in the application. The ANFAVEA
yearbook series (P60, P71, P72) are loaded by scripts (`tools/import_anfavea.py`,
`tools/import_fleet_characteristics.py`, `tools/load_b2.py`) and only shown in T42; an
import screen is planned for the fleet module. Every market vehicle is associated with a PBEV INMETRO record (suggested by
name similarity among records of a fitting propulsion type, then confirmed by the master),
and the weighted reference vehicles are computed from the adopted FENABRAVE edition (T42).
Local accounts with Master and User roles control who may change the reference data
(T01). Schema 0.12; the market-data tables and the data dictionary stay outside the
parameter-base hash, so no result changes.

**Version 0.13.0 ("Bloco B3") adds the energy module (M3).** Six test cycles second by
second (NBR 6601/7024, FTP-75, HWFET, NEDC, WLTC Class 3b) and four norms; forces, power
and energy in each second, with regenerative braking; energy intensity at the wheel, from
the tank and from the plug; power sizing with the margin of the reference ICEV (rated ÷
required on the sizing grade, computed in each run); battery sizing by electric range or
by a chosen parameter; and the equalization of mass, power and battery, which the
workbook solves by Excel's iterative calculation. The equalized comparison (EC) is now
calculated by default, for any reference ICEV; the sizing recorded in the workbook stays
as an option and in the example project. Screens T19 to T25 and T44. Parity: the 48
columns of the M3 (1e-12), the M4 sizing rows (1e-13) and the fixed point of the
equalization (1e-6). Schema 0.13; see `docs/15` and `docs/05e`.

**Version 0.14.0 ("Bloco B4") adds the use phase and the life cycle (M4).** Vehicle fuels
and blends (gasoline C, diesel B and vehicular methane computed from their components);
well-to-wheel factors; the daily-distance profile (SAE J2841, NBR 16567, WLTC) and the
utility factor of the plug-in hybrids, computed in each run and used by the M3 as well;
fuel and electricity consumption and emissions for five fuel scenarios, each with the
engine efficiency of its own family; and the cradle-to-grave total (initial production,
replacements, end of life and use), per km and per vehicle, with the cumulative curve and
the crossings between powertrains. Free-choice comparisons now get a use phase too.
Screens T26 to T31. Parity: fuels and utility factor exact; use rows of the M4 (1e-9).
Schema 0.14; see `docs/17` and `docs/05f`.

**Version 0.15.0 ("Bloco B5") adds lightweighting (M5).** Part of the mild steel of body
and chassis is replaced by HSLA steel, aluminium (sheet and extrusion), CFRP, GFRP or
magnesium, each with its share and substitution ratio; the run lightens the vehicle before
its totals and the equalization resizes motor, generator and battery, as the workbook's
circular equalization does. Material balance, raw-material cost, before/after comparison
of two runs and a sweep of the steel share replaced; a library of 45 lightweight materials
with properties and sources. Screens T32 and T33. Parity: the M5 formulas (1e-12) and the
fixed point of the equalization with lightweighting on (5e-4, a copy of the workbook
recalculated in LibreOffice). Schema 0.15; see `docs/19` and `docs/05g`.

## Running it

```
python -m venv .venv && .venv/bin/pip install -r requirements-dev.txt

streamlit run app.py                 # the web interface, seven screens

python -m pytest -q                  # the test suite
python tools/validate_core.py        # the acceptance table against the i3ET
python tools/report_divergences.py   # regenerates docs/05
python tools/export_results.py       # XLSX, CSV, HTML and PDF into saidas/
python tools/load_fase_a.py          # reloads data/csv/fase_a into the reference base
python tools/load_dictionary.py      # rewrites P01, the data dictionary inside the base (outside the hash)
python tools/doc_inventory.py        # regenerates docs/13 (table inventory)
```

The same three commands run on every push, in `.github/workflows/tests.yml`.
`data/csv/` carries the whole reference base as CSV, and `data/base_referencia.sqlite`
opens in any SQLite viewer — neither needs Python to be read.

## Documentation

Full specification, in Portuguese, in `docs/`:

| File | Contents |
|---|---|
| `01-especificacao-funcional.md` | Scope, glossary, every equation, reconciliation with the i3ET, resolved divergences, validation criteria |
| `02-dicionario-de-dados.md` | Column-by-column dictionary, keys, domains, integrity rules, full SQL DDL |
| `03-ferramentas.md` | Tooling inventory |
| `04-especificacao-tecnica.md` | Architecture, algorithm, interface, output tables, export, tests, publication |
| `05-relatorio-de-divergencias.md` | Where and why the calculator differs from the i3ET spreadsheet, and what to adjust there |
| `05a-divergencias-fase-a.md` | What the survey of the spreadsheet for Fase A found: combined power, default rules, control panel, factors, labels |
| `06-fase-a-navegacao-projeto-e-analise.md` | Fase A specification: navigation, project, analysis, combined-power rule, provenance badge, screens, parity matrix |
| `07-dicionario-de-dados-fase-a.md` | Schema 0.10, column by column, integrity rules I16–I27, migration |
| `08-fase-a-fixtures.md` | Where each Fase A table comes from, how to rebuild it, what the extraction found |
| `09-dicionario-de-dados-b1.md` | Schema 0.11 (Bloco B1): tables, columns, integrity rules |
| `05b-divergencias-b1.md` | Divergences found while building B1 |
| `05c-lista-de-diferencas-b1.md` | Consolidated list of spreadsheet vs calculator differences, with a decision column |
| `11-dicionario-de-dados-b2.md`, `12-roteiro-de-teste-b2.md` | Bloco B2 (market data): specification, decisions and manual test script |
| `15-dicionario-de-dados-b3.md` | Schema 0.13 (Bloco B3, energy and sizing): tables, parameters, rules I63–I70, run integration, screens |
| `05e-divergencias-b3.md` | Parity of the M3 with the workbook and the points found |
| `16-roteiro-de-teste-b3.md` | Manual test script of the B3 |
| `17-dicionario-de-dados-b4.md` | Schema 0.14 (Bloco B4, use phase and life cycle): tables, parameters, rules I71–I78 |
| `05f-divergencias-b4.md` | Parity of the M4 with the workbook and the points found |
| `18-roteiro-de-teste-b4.md` | Manual test script of the B4 |
| `19-dicionario-de-dados-b5.md` | Schema 0.15 (Bloco B5, lightweighting): tables, parameters, decisions, rules I79–I84 |
| `05g-divergencias-b5.md` | Parity of the M5 with the recalculated workbook and the points found |
| `20-roteiro-de-teste-b5.md` | Manual test script of the B5 |
| `21-dicionario-de-dados-b6.md` | Schema 0.16 (Bloco B6, life-cycle cost): tables, parameters, decisions, rule I85 |
| `05h-divergencias-b6.md` | Parity of the M6 with the corrected workbook and the points found |
| `22-roteiro-de-teste-b6.md` | Manual test script of the B6 |
| `23-especificacao-sensibilidade.md` | Stage E1 (sensitivity, T36): methods, default parameters, execution, schema 0.17 tables |
| `24-roteiro-de-teste-e1.md` | Manual test script of the E1 |
| `05i-divergencias-e1.md` | E1: R10/R12 pasted numbers and the traction battery over the vehicle life (BATT_METHOD) |
| `13-inventario-de-tabelas.md` | Every table of the program, column by column, primary key highlighted, origin table of each key; generated by `tools/doc_inventory.py` |
| `14-catalogo-de-telas.md` | Every screen in use: screenshot, blocks and controls, tables read and written, comparison with the revised prototype; generated by `tools/doc_screens/` |

The specification is written to be sufficient on its own: someone should be able to
rebuild this program from `docs/` alone, without reading the source. That claim is
tested, not assumed.

## How to cite

Lima, P. S. P. (2026). *i3ET Calculator: Light Vehicle Cradle-to-Gate Carbon
Footprint* (version 0.16.0) [Software]. Zenodo.
https://doi.org/10.5281/zenodo.24971959

Cite the version you used: each release on GitHub is archived by Zenodo with its
own DOI, so a result can always be traced to the exact code that produced it.
To refer to the calculator in general, whatever the version, use the concept DOI
[10.5281/zenodo.22867012](https://doi.org/10.5281/zenodo.22867012), which always
resolves to the latest release.

The citation metadata live in `CITATION.cff` (GitHub's *Cite this repository*)
and `.zenodo.json` (what Zenodo reads for every release).

## Data sources

- **GREET** (Argonne National Laboratory), versions 2022, 2023 and 2024 — material
  emission factors, battery composition, vehicle assembly energy;
- **Projeto do Berço ao Portão** — FGV/Unicamp for Fundep, under the Programa Move of
  the Brazilian federal government — Brazilian emission factors;
- **i3ET** (`LCA_LV_i3ET`) — the reference model this tool reimplements.
