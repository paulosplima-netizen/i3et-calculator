"""T41 · Validate and Freeze Inputs — checklist, then a frozen, hashed run."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from core import run
from ui import flow

ctx = flow.begin("Validate and Freeze Inputs", edit=True)
with flow.connect(ctx.path) as conn:
    ida = flow.pick_analysis(conn)
    if ida is None:
        st.stop()
    st.info(flow.summary_phrase(conn, ida))
    if not run.precheck(conn, ida):
        st.success("Every check passes. The inputs can be frozen.")
    flow.freeze_and_run(conn, ctx, ida)
    previous = flow.runs(conn, ida)
    if previous:
        st.subheader("Previous runs")
        tab = pd.DataFrame(previous)[["RunSeq", "RunName", "RunID", "FrozenAt", "Status",
                                      "InputHash"]]
        tab["RunName"] = tab["RunName"].fillna("")
        podem = ctx.can_edit and run.has_names(conn)
        ed = st.data_editor(
            tab, hide_index=True, use_container_width=True, key=f"t41_names_{ida}",
            disabled=[c for c in tab.columns if c != "RunName"] if podem else True,
            column_config={"RunSeq": st.column_config.NumberColumn("Run", format="S%d"),
                           "RunName": st.column_config.TextColumn(
                               "Name", max_chars=run.RUN_NAME_MAX,
                               help="A label for the run on every screen; not part of the "
                                    "frozen inputs.")})
        mudou = [(r.RunID, r.RunName) for r, v in zip(ed.itertuples(), tab["RunName"])
                 if (r.RunName or "") != v]
        if mudou and st.button("Save run names", type="primary"):
            erros = []
            for rid_, nome in mudou:
                try:
                    run.set_name(conn, rid_, nome)
                except ValueError as e:
                    erros.append(str(e))
            if erros:
                conn.rollback()
                for e in erros:
                    st.error(e)
            else:
                conn.commit()
                st.rerun()
        st.caption("Name a run to find it on the other screens (shown as S3 · name). Names "
                   "are unique within the analysis and can be changed at any time; the "
                   "frozen inputs and the hashes do not change.")
