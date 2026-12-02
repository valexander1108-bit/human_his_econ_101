import numpy as np
import pandas as pd
import streamlit as st


def bundle_schedule(points, max_y, classify, *, key, x_label, y_label):
    """Let students enter a bundle or calculate its frontier Y from X."""
    x_heading = f"X · {x_label}"
    y_heading = f"Y · {y_label}"
    y_input = "Enter Y (optional)"
    seed = pd.DataFrame(points, columns=[x_heading, y_input], dtype=float)
    seed.index = pd.RangeIndex(1, len(seed) + 1, name="Point")
    with st.expander("Bundle table and inputs", expanded=True):
        st.caption("Edit or add a row. Leave Y blank to use its frontier value, or zero when X exceeds the frontier.")
        edited = st.data_editor(
            seed, num_rows="dynamic", key=key, use_container_width=True,
            column_config={
                x_heading: st.column_config.NumberColumn(min_value=0.0, required=True),
                y_input: st.column_config.NumberColumn(min_value=0.0),
            },
        )
        rows = []
        for point, (x, y) in enumerate(edited.itertuples(index=False, name=None), 1):
            if not np.isfinite(x):
                continue
            frontier_y = max_y(x)
            if not np.isfinite(y):
                y = max(0.0, frontier_y)
            rows.append((str(point), x, y, classify(x, y)))
        bundles = pd.DataFrame(rows, columns=["Point", x_heading, y_heading, "Classification"])
        st.dataframe(bundles.round(3), hide_index=True, use_container_width=True)
    return bundles


def add_bundle_points(fig, bundles):
    if bundles.empty:
        return
    point, x, y, classification = bundles.columns
    plotted = bundles.groupby([x, y], sort=False, as_index=False).agg(
        {point: ", ".join, classification: "first"}
    )
    fig.add_scatter(
        x=plotted[x], y=plotted[y], text=plotted[point], customdata=plotted[classification],
        name="Table points", mode="markers+text", textposition="top right", cliponaxis=False,
        marker=dict(size=10, color="#B38210", line=dict(width=1, color="white")),
        hovertemplate="Point %{text}<br>X = %{x:,.3f}<br>Y = %{y:,.3f}<br>%{customdata}<extra></extra>",
    )
