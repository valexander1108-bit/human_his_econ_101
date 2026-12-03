import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from apps.common import apply_grid, base_fig
from apps.elasticity_common import (
    POINT_COLOR,
    SUPPLY_COLOR,
    add_guides,
    add_tangent,
    elasticity_label,
    linear_supply_elasticity,
    supply_price,
)


def app():
    st.subheader("Price Elasticity of Supply")

    xmax = st.sidebar.number_input("Max Q", 20, 1000, 120, 10, key="es_xmax")
    ymax = st.sidebar.number_input("Max P", 20, 1000, 120, 10, key="es_ymax")
    st.sidebar.markdown("**Linear supply**")
    alpha = st.sidebar.number_input("Price intercept", min_value=0.0, value=10.0, step=2.0, key="es_alpha")
    beta = st.sidebar.number_input(
        "Slope",
        min_value=0.05,
        value=1.0,
        step=0.05,
        format="%.2f",
        help="The linear curve is P = intercept + slope * Q.",
        key="es_beta",
    )

    q_min = max(0.01, xmax * 0.01)
    q_values = np.linspace(q_min, xmax, 400)

    q0 = st.sidebar.slider("Highlighted Q", 1.0, float(xmax), min(50.0, float(xmax)), 1.0)
    p0 = float(supply_price(alpha, beta, q0))
    point_elasticity = linear_supply_elasticity(alpha, beta, q0)
    slope_at_point = beta

    linear_p = supply_price(alpha, beta, q_values)
    visible_linear = (linear_p >= 0) & (linear_p <= ymax * 1.3)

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
            name="Linear supply",
            line=dict(width=3, color=SUPPLY_COLOR),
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
        st.plotly_chart(fig, use_container_width=True, key="elasticity_supply_chart")

    with right:
        st.metric("Point elasticity", f"{point_elasticity:.2f}", elasticity_label(point_elasticity))
        st.metric("Slope at point", f"{slope_at_point:.3f}")
        st.metric("Point price", f"{p0:.2f}")
        st.metric("Point quantity", f"{q0:.2f}")

    sample_qs = np.array([max(q0 * 0.60, q_min), q0, min(q0 * 1.40, xmax)])
    rows = []
    for q in sample_qs:
        p = float(supply_price(alpha, beta, q))
        slope = beta
        elasticity = linear_supply_elasticity(alpha, beta, q)
        rows.append(
            {
                "Q": round(float(q), 2),
                "P": round(float(p), 2),
                "slope dP/dQ": round(float(slope), 3),
                "elasticity": round(float(elasticity), 3),
            }
        )

    st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)

    show_math = st.toggle("Advanced (show equations)", value=False, key="elasticity_supply_adv")
    if show_math:
        st.latex(r"P = \alpha + \beta Q")
        st.latex(r"E_s = \frac{P}{\beta Q}")
        st.caption("Linear supply keeps the same slope at every point, but elasticity changes along the curve.")
