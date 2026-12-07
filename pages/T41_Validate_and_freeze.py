"""T41 · Validate and Freeze Inputs — checklist, then a frozen, hashed run."""

from __future__ import annotations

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
        st.dataframe(previous, hide_index=True, use_container_width=True)
