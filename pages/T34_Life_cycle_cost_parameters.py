"""T34 · Life-cycle cost parameters — the M6 assumptions of the analysis (B6).

The same P30 parameters as T04 (section AUC and the B6 additions), grouped as in the i3ET
Control Panel (rows 138 to 204), with the energy prices that follow from them. Edits go to
the analysis (D08) and the next run freezes them. Results on T35 and T45.
"""

from __future__ import annotations

import pandas as pd
import streamlit as st

from core import control_params as cp
from core import formatting as fm
from core import fuels as fu
from core import lcc
from core import sizing as sz
from ui import flow, navigation, use

#: (grupo, [parâmetros]) — só os que aceitam valor do usuário
GROUPS = [
    ("Prices, taxes and insurance", ["F153", "X120", "F162", "F164", "LCC_LICENSE", "F154",
                                     "F155"]),
    ("Own energy prices (0 = energy parity)", ["LCC_PRICE_E100", "LCC_PRICE_GASC",
                                               "LCC_PRICE_GASA", "LCC_PRICE_DSLB",
                                               "LCC_PRICE_VMB", "LCC_PRICE_ELEC"]),
    ("Financing, horizon and end of life", ["F166", "F91", "F174", "F175", "F176", "F177",
                                            "F192"]),
    ("Depreciation", ["F193", "F194", "F195", "F196", "F197", "F198", "F199", "F200"]),
    ("Maintenance and repair", ["F201", "F202", "F203", "F204", "F167"]),
    ("Vehicle price (cost per kg and per kWh, Brazil/USA factors)",
     ["X111", "X112", "X113", "X106", "X107", "X109", "X114", "X115", "X116", "X117", "X118",
      "X119"]),
    ("Charging, subsidies and battery replacement",
     ["F185", "F186", "LCC_PHEV_HOME", "LCC_PHEV_COMPANY", "F188", "F189", "F168", "F170",
      "F171", "F173", "LCC_SUBSIDY_ICEV", "LCC_SUBSIDY_HEV", "LCC_SUBSIDY_SHEV",
      "LCC_SUBSIDY_PHEV", "LCC_SUBSIDY_SPHEV", "F191", "X75", "BATT_METHOD",
      "BATT_SECOND_LIFE"]),
    ("Carbon and emissions", ["X121", "LCC_CARBON_TIMING", "CM_EMISSIONS",
                              "CM_SERVICE_FACTOR"]),
]
#: opções dos parâmetros de escolha que não as trazem na unidade (utCP)
CHOICES = {"F177": ["Discard", "Sell"], "F188": ["yes", "no"], "F189": ["yes", "no"]}

ctx = flow.begin("Life-cycle cost parameters", edit=True)
with flow.connect(ctx.path) as conn:
    ida = flow.pick_analysis(conn)
    if ida is None:
        st.stop()
    prof = conn.execute("SELECT ParamProfile FROM D06_Analysis WHERE IDA = ?",
                        (ida,)).fetchone()[0]
    eff = cp.effective_values(conn, ida, prof)
    meta = {r[0]: r[1:] for r in conn.execute(
        "SELECT IDCP, DsCP, utCP, DefaultValue, DefaultText, Cell, Reference "
        "FROM P30_ControlParam")}
    p = sz.Params({k: (e.value if e.value is not None else e.text) for k, e in eff.items()})
    props = fu.properties(fu.load_rules(conn), p)
    nomes = use.fuel_names(conn, p=p)
    fmt = flow.display_format(conn)
    st.caption(flow.summary_phrase(conn, ida))

st.caption("Assumptions of the life-cycle cost (M6). Edits apply to this analysis and are "
           "frozen by the next run (T41 or T03). The same parameters are on T04.")

custo = lcc.cost_params(p)
tab_e, tab_p = st.tabs(["Parameters", "Energy prices that follow"])
with tab_e:
    mudancas: list[tuple[str, float | None, str | None]] = []
    for titulo, ids in GROUPS:
        ids = [i for i in ids if i in eff]
        with st.expander(titulo, expanded=titulo.startswith("Financing")):
            numeros = [i for i in ids if eff[i].value is not None
                       or (meta[i][3] is not None and eff[i].text is None)]
            escolhas = [i for i in ids if i not in numeros]
            if numeros:
                # participações (unidade "%…", guardadas como fração) em %, como nas demais
                # telas com o formato do projeto (T47); a gravação volta à fração
                k = {i: (100.0 if fmt.share_as == "percent"
                         and (meta[i][1] or "").startswith("%") else 1.0) for i in numeros}
                t = pd.DataFrame([dict(IDCP=i, Parameter=meta[i][0], Unit=meta[i][1] or "",
                                       Value=float(eff[i].value or 0.0) * k[i],
                                       Default=None if meta[i][2] is None
                                       else meta[i][2] * k[i],
                                       Origin="edited" if eff[i].source == "User" else
                                       "default") for i in numeros])
                ed = st.data_editor(
                    t, hide_index=True, use_container_width=True, key=f"t34_{titulo}_{ida}",
                    disabled=["IDCP", "Parameter", "Unit", "Default", "Origin"]
                    if ctx.can_edit else True,
                    column_config={"Value": st.column_config.NumberColumn(format="%g"),
                                   "Default": st.column_config.NumberColumn(format="%g")})
                for i, novo in zip(numeros, ed["Value"]):
                    novo = float(novo) / k[i]
                    if abs(novo - float(eff[i].value or 0.0)) > 1e-12 * max(1.0, abs(novo)):
                        mudancas.append((i, novo, None))
            for i in escolhas:
                ut = meta[i][1] or ""
                opcoes = CHOICES.get(i) or [o.strip() for o in ut.split(",") if o.strip()]
                atual = eff[i].text or ""
                if atual not in opcoes:
                    opcoes = [atual, *opcoes]
                novo = st.selectbox(f"{meta[i][0]} ({i})", opcoes, index=opcoes.index(atual),
                                    key=f"t34_{i}_{ida}", disabled=not ctx.can_edit)
                if novo != atual:
                    mudancas.append((i, None, novo))
    if mudancas:
        st.caption(f"{len(mudancas)} change(s) not saved.")
    if ctx.can_edit and mudancas and st.button("Save parameters", type="primary"):
        erros = []
        with flow.connect(ctx.path) as conn:
            for idcp, val, txt in mudancas:
                try:
                    cp.set_value(conn, ida, idcp, prof, value=val, text=txt, source="User, T34")
                except ValueError as e:
                    erros.append(f"{idcp}: {e}")
            conn.commit()
        if erros:
            for e in erros:
                st.error(e)
        else:
            st.rerun()
    st.caption("Horizon = vehicle lifespan in years (F91, 5 to 25, rule I85). Corrective "
               "maintenance emissions (CM_EMISSIONS) also change the cradle-to-grave results "
               "(T18, T31). Carbon timing: ByEvent (default) or AtPurchase (as the i3ET).")

with tab_p:
    linhas = []
    for k in ("E100", "GASC", "GASA", "DSLB", "VMB"):
        if k in props:
            us = lcc.fuel_price(custo, k, props[k].mj_per_unit)
            linhas.append(dict(Fuel=nomes.get(k, k), Unit=props[k].unit,
                               USD=us, BRL=us * custo.exchange,
                               Origin="own price" if custo.own_price_brl.get(k) else
                               "energy parity"))
    casa = (custo.own_price_brl["ELEC"] / custo.exchange if custo.own_price_brl.get("ELEC")
            else custo.energy_usd_mj * 3.6)
    for nome, f in (("Electricity · home", 1.0), ("Electricity · companies",
                                                   custo.company_factor),
                    ("Electricity · electrostation", custo.station_factor)):
        linhas.append(dict(Fuel=nome, Unit="kWh", USD=casa * f, BRL=casa * f * custo.exchange,
                           Origin="own price" if custo.own_price_brl.get("ELEC") else
                           "energy parity"))
    use.show(pd.DataFrame(linhas), {"USD": "factor", "BRL": "factor"}, fmt,
             {"USD": "US$ per unit", "BRL": "R$ per unit"})
    st.caption(f"Energy parity: US$ {fm.fmt(custo.energy_usd_mj, 'factor', fmt)}/MJ (X120) × "
               f"MJ per unit of each "
               f"fuel, as the i3ET (M6 G164:G169). The i3ET has no price for the vehicular "
               f"methane blend (B6-DIV-03); the app applies the same parity.")

navigation.link("T35")
navigation.link("T45")
navigation.link("T04")
