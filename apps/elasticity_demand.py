import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from apps.common import apply_grid, base_fig
from apps.elasticity_common import (
    DEMAND_COLOR,
    POINT_COLOR,
    add_guides,
    add_tangent,
    demand_price,
    elasticity_label,
    linear_demand_elasticity,
)


def app():
    st.subheader("Price Elasticity of Demand")

    xmax = st.sidebar.number_input("Max Q", 20, 1000, 120, 10, key="ed_xmax")
    ymax = st.sidebar.number_input("Max P", 20, 1000, 120, 10, key="ed_ymax")
    st.sidebar.markdown("**Linear demand**")
    alpha = st.sidebar.number_input("Price intercept", min_value=1.0, value=100.0, step=5.0, key="ed_alpha")
    beta = st.sidebar.number_input(
        "Slope magnitude",
        min_value=0.05,
        value=1.0,
        step=0.05,
        format="%.2f",
        help="The linear curve is P = intercept - slope magnitude * Q.",
        key="ed_beta",
    )

    target_elasticity = st.sidebar.slider("Elasticity at highlighted point", 0.20, 5.00, 1.00, 0.05)
    q0 = alpha / (beta * (target_elasticity + 1.0))
    p0 = demand_price(alpha, beta, q0)
    point_elasticity = target_elasticity
    slope_at_point = -beta

    q_min = max(0.01, xmax * 0.01)
    q_values = np.linspace(q_min, xmax, 400)
    linear_p = demand_price(alpha, beta, q_values)
    visible_linear = linear_p >= 0

    fig = base_fig(xmax=xmax, ymax=ymax)
    fig.update_layout(height=560, legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0))
    fig.update_xaxes(range=[0, xmax], title="Quantity (Q)")
    fig.update_yaxes(range=[0, ymax], title="Price (P)")
    apply_grid(fig)

    fig.add_trace(
        go.Scatter(
            x=q_values[visible_linear],
            y=linear_p[visible_linear],
            mode="lines",
            name="Linear demand",
            line=dict(width=3, color=DEMAND_COLOR),
            hovertemplate="Q=%{x:.2f}<br>P=%{y:.2f}<extra></extra>",
        )
    )

    fig.add_trace(
        go.Scatter(
            x=[q0],
            y=[p0],
            mode="markers+text",
            name="Highlighted point",
            text=["a"],
            textposition="top center",
            marker=dict(size=12, color=POINT_COLOR, line=dict(width=1, color="white")),
            hovertemplate="Q=%{x:.2f}<br>P=%{y:.2f}<br>" + f"E={point_elasticity:.2f}<extra>Point a</extra>",
        )
    )
    add_tangent(fig, q0, p0, slope_at_point, xmax, "Slope segment")
    add_guides(fig, q0, p0)

    left, right = st.columns([2, 1])
    with left:
        st.plotly_chart(fig, use_container_width=True, key="elasticity_demand_chart")

    with right:
        st.metric("Point elasticity", f"{point_elasticity:.2f}", elasticity_label(point_elasticity))
        st.metric("Slope at point", f"{slope_at_point:.3f}")
        st.metric("Point price", f"{p0:.2f}")
        st.metric("Point quantity", f"{q0:.2f}")

    sample_qs = [q0 * 0.60, q0, min(q0 * 1.40, (alpha / beta + q0) / 2)]

    rows = []
    for q in sample_qs:
        p = float(demand_price(alpha, beta, q))
        if p <= 0:
            continue
        slope = -beta
        elasticity = linear_demand_elasticity(alpha, beta, q)
        rows.append(
            {
                "Q": round(float(q), 2),
                "P": round(float(p), 2),
                "slope dP/dQ": round(float(slope), 3),
                "elasticity": round(float(elasticity), 3),
            }
        )

    st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)

    show_math = st.toggle("Advanced (show equations)", value=False, key="elasticity_demand_adv")
    if show_math:
        st.latex(r"P = \alpha - \beta Q")
        st.latex(r"|E_d| = \frac{P}{\beta Q}")
        st.caption("Linear demand keeps the same slope at every point, but elasticity changes along the curve.")
