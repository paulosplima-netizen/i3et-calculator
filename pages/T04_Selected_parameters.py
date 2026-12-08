"""T04 · Selected Parameters — P30 in three depths, with D08 (docs/06, T04)."""

from __future__ import annotations

import json

import streamlit as st

from core import control_params as cp
from core import formatting as fm
from ui import flow, navigation, state
from ui import param_index as pi

ctx = flow.begin("Selected Parameters", edit=True)
LEVELS = {"Basic": ("B",), "Expert": ("B", "E"), "Expanded": ("B", "E", "X")}
CONFIG_LINKED = cp.CONFIG_LINKED      # parametros que a T03 define


def _inconsistent(lo, mf, hi) -> bool:
    """Faixa de referencia incoerente: minimo acima do maximo, ou tipico fora dela."""
    if lo is None or hi is None:
        return False
    a, b = min(lo, hi), max(lo, hi)
    return lo > hi or (mf is not None and not a <= mf <= b)


with flow.connect(ctx.path) as conn:
    ida = flow.pick_analysis(conn)
    if ida is None:
        st.stop()
    if flow.selected_count() > 1:
        st.warning("Blocked: more than one project is selected.")
        st.stop()
    # Logo abaixo da análise, como na T31: valores atuais (editáveis) ou os congelados
    # numa rodada (só consulta)
    rodadas = [r["RunID"] for r in flow.runs(conn, ida)]
    rot = flow.run_format(conn, ida)
    fonte = st.selectbox(
        "Run", ["__current__"] + rodadas[::-1],
        format_func=lambda x: "None · current values of the analysis (editable)"
        if x == "__current__" else f"{rot(x)} · frozen values (read only)",
        help="The analysis keeps the current values, which the next run freezes. Each run "
             "keeps its own frozen copy: choose a run to see the values it was calculated "
             "with.")
    profile = st.radio("Depth", list(LEVELS), horizontal=True,
                       index=list(LEVELS).index(
                           conn.execute("SELECT ParamProfile FROM D06_Analysis WHERE IDA=?",
                                        (ida,)).fetchone()[0]))
    eff = cp.effective_values(conn, ida, profile)
    fmt = flow.display_format(conn)
    rows = conn.execute(
        "SELECT IDCP, Section, Level, DsCP, utCP, IsCalculated, MinValue, MostFrequent, "
        "MaxValue, Reference, UsedByModule, Cell FROM P30_ControlParam "
        "ORDER BY Section, Cell").fetchall()

    if fonte != "__current__":
        snap = json.loads(conn.execute("SELECT InputSnapshot FROM D09_Run WHERE RunID = ?",
                                       (fonte,)).fetchone()[0])["control_params"]
        f1, f2 = st.columns([3, 1.5])
        termo = f1.text_input("Search parameter", placeholder="id, name or unit",
                              key="t04_term_run").strip().lower()
        so_dif = f2.checkbox("Different from current only", key="t04_dif")

        def _txt(v, t):
            return t if v is None else f"{v:.6g}"

        linhas = []
        for idcp, sec, lvl, ds, ut, *_ in rows:
            if idcp not in snap or lvl not in LEVELS[profile]:
                continue
            if termo not in " ".join([idcp, ds or "", ut or ""]).lower():
                continue
            v, t, src = snap[idcp]
            atual = eff.get(idcp)
            agora = _txt(atual.value, atual.text) if atual else "—"
            congelado = _txt(v, t)
            difere = atual is not None and (
                (v is not None and atual.value is not None and abs(v - atual.value) >
                 1e-12 * max(1.0, abs(v))) or (v is None and t != atual.text))
            if so_dif and not difere:
                continue
            linhas.append(dict(Section=sec, IDCP=idcp, Parameter=ds, Unit=ut,
                               Frozen=congelado, Current=agora,
                               Changed="≠" if difere else "", Source=src))
        st.caption(f"{len(linhas)} shown · {sum(1 for x in linhas if x['Changed'])} differ "
                   "from the current values · read only")
        st.dataframe(linhas, hide_index=True, use_container_width=True,
                     column_config={"Frozen": f"Frozen in {fonte}",
                                    "Current": "Current (analysis)",
                                    "Changed": st.column_config.TextColumn("≠", width="small")})
        st.stop()

    t1, t0, t2, t3 = st.columns([2.6, 1.6, 1.3, 1.8])
    if "t04_prefill" in st.session_state:       # vindo da T48 (Parameter review)
        st.session_state["t04_term"] = st.session_state.pop("t04_prefill")
    term = t1.text_input("Search parameter", placeholder="id, name or unit",
                         key="t04_term").strip().lower()
    modulos = sorted({r[10] for r in rows if r[10]})
    modulo = t0.selectbox("Module", ["All", *modulos], key="t04_mod",
                          help="M1M2 mass and manufacturing · M3 energy and sizing · M4 use "
                               "phase · M5 lightweighting · M6 life-cycle cost · UI display")
    only_changed = t2.checkbox("Changed only")
    tambem = pi.also_on(conn, state.REPO)
    n_over = sum(1 for e in eff.values() if e.source == "User")
    if t3.button("Restore all changes", disabled=not (ctx.can_edit and n_over),
                 help="Depths are linked: this returns every parameter of the analysis to "
                      "the workbook value."):
        cp.restore_all(conn, ida)
        st.rerun()

    def _shown(r):
        idcp, _, lvl, ds, ut = r[0], r[1], r[2], r[3], r[4]
        if idcp not in eff or lvl not in LEVELS[profile]:
            return False
        if only_changed and eff[idcp].source != "User":
            return False
        if modulo != "All" and r[10] != modulo:
            return False
        return term in " ".join([idcp, ds or "", ut or ""]).lower()

    visible = [r for r in rows if _shown(r)]
    st.caption(f"{len(visible)} shown · {n_over} overrides · "
               "fuel, test cycle, distance curve and emission factor list also change the "
               "analysis configuration (T03)")
    for section in sorted({r[1] for r in visible}):
        subset = [r for r in visible if r[1] == section]
        with st.expander(f"{section} · {len(subset)}", expanded=True):
            for idcp, sec, lvl, ds, ut, calc, lo, mf, hi, ref, mod, cell in subset:
                e = eff[idcp]
                a, b, c, d = st.columns([3, 1.4, 2.4, 1])
                outras = " · also on " + ", ".join(tambem[idcp]) if idcp in tambem else ""
                a.write(f"**{ds}**  \n`{idcp}` · {ut or '—'} · module {mod or '—'}{outras}")
                if calc:
                    if e.value is not None:
                        q = "share" if idcp == "X131" else "generic"
                        b.write(f"{fm.fmt(e.value, q, fmt)} %" if q == "share"
                                else f"{e.value:.6g}")
                    else:
                        b.write(e.text)
                    c.caption("Calculated")
                    continue
                if idcp in cp.CONFIG_PARAMS:
                    # configuracao da analise: grava no mesmo lugar que a T03
                    opcoes = cp.config_options(conn, idcp)
                    atual = e.text if e.text in opcoes else (opcoes[0] if opcoes else None)
                    new = b.selectbox("Value", opcoes, index=opcoes.index(atual) if atual
                                      in opcoes else 0, key=f"v{idcp}",
                                      label_visibility="collapsed", disabled=not ctx.can_edit)
                    c.caption("analysis configuration · also shown on T03 · the next run "
                              "freezes the new value")
                    if ctx.can_edit and new != atual and d.button("Save", key=f"s{idcp}"):
                        cp.set_config(conn, ida, idcp, new)
                        st.rerun()
                    continue
                opcoes = [o.strip() for o in (ut or "").split("," if "," in (ut or "") else None)
                          if o.strip()]
                if e.text is not None and e.value is None and e.text in opcoes:
                    # parametro de escolha (ex.: AM_METHOD "Standard Separate"): so as opcoes
                    new = b.selectbox("Value", opcoes, index=opcoes.index(e.text),
                                      key=f"v{idcp}", label_visibility="collapsed",
                                      disabled=not ctx.can_edit)
                    val, txt = None, new
                elif e.text is not None and e.value is None:
                    new = b.text_input("Value", e.text, key=f"v{idcp}",
                                       label_visibility="collapsed", disabled=not ctx.can_edit)
                    val, txt = None, new
                else:
                    new = b.number_input("Value", value=float(e.value or 0.0), key=f"v{idcp}",
                                         label_visibility="collapsed",
                                         disabled=not ctx.can_edit, format="%g")
                    val, txt = new, None
                c.caption(f"range {lo if lo is not None else '—'} · typical "
                          f"{mf if mf is not None else '—'} · {hi if hi is not None else '—'} · "
                          f"{'edited' if e.source == 'User' else 'default'} · "
                          f"source {' · '.join(x for x in (cell, ref) if x) or '—'}")
                if e.out_of_range:
                    c.warning("outside the usual range")
                if _inconsistent(lo, mf, hi):
                    c.warning("inconsistent reference range")
                if ctx.can_edit:
                    changed = (val is not None and e.value is not None and val != e.value) or \
                              (txt is not None and txt != e.text)
                    try:
                        if changed and d.button("Save", key=f"s{idcp}"):
                            cp.set_value(conn, ida, idcp, profile, value=val, text=txt,
                                         source=ref or "User, T04")
                            st.rerun()
                        if e.source == "User" and d.button("Restore", key=f"r{idcp}"):
                            cp.restore(conn, ida, idcp, profile)
                            st.rerun()
                    except ValueError as erro:
                        c.error(str(erro))

    # Entradas em forma de tabela: editor próprio; aqui só o índice (ajuste do B6, 08/12/2026)
    st.markdown("**Other inputs of this analysis**")
    st.caption("Inputs that are tables rather than single values. They are edited on their own "
               "screens; the run freezes them together with the parameters above.")
    outros = pi.other_inputs(conn, ida)
    st.dataframe(outros, hide_index=True, use_container_width=True)
    with st.expander("Open the screen of an input"):
        for code in dict.fromkeys(outros["Screen"]):
            navigation.link(code)

