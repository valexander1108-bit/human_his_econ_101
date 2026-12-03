import numpy as np
import pandas as pd
import streamlit as st

from apps.common import base_fig
from apps.elasticity_common import (
    DEMAND_COLOR,
    POINT_COLOR,
    TANGENT_COLOR,
    TR_COLOR,
    demand_price,
    isoelastic_demand_price,
    isoelastic_demand_slope,
)


MODEL_TITLE = "Point and Arc Elasticity"
LINEAR = "Linear demand"
VARYING = "Curved demand · varying elasticity"
CONSTANT = "Curved demand · constant elasticity"


def price_and_slope(curve, q):
    if curve == LINEAR:
        return demand_price(100, 1, q), -1.0
    if curve == VARYING:
        remaining = 1 - q / 100
        return 100 * remaining**2, -2 * remaining
    return isoelastic_demand_price(50, 50, 2, q), isoelastic_demand_slope(50, 50, 2, q)


def app():
    st.subheader(MODEL_TITLE)
    st.markdown(
        "**Point elasticity** measures responsiveness to a very small price change at one point. "
        "**Arc elasticity** uses two points to measure responsiveness over a finite price change."
    )

    curve = st.selectbox("Demand curve", (LINEAR, VARYING, CONSTANT), key="point_arc_curve")
    col_a, col_b = st.columns(2)
    q_a = col_a.slider("Quantity at point a", 10, 90, 40, key="point_arc_a")
    q_b = col_b.slider("Quantity at point b", 10, 90, 60, key="point_arc_b")

    p_a, slope_a = price_and_slope(curve, q_a)
    p_b, slope_b = price_and_slope(curve, q_b)
    point_a = abs(p_a / (slope_a * q_a))
    point_b = abs(p_b / (slope_b * q_b))
    q_mid = (q_a + q_b) / 2
    p_mid = (p_a + p_b) / 2
    q_change = (q_b - q_a) / q_mid
    p_change = (p_b - p_a) / p_mid
    arc = abs(q_change / p_change) if q_a != q_b else None

    quantities = np.linspace(8, 92, 350)
    prices, _ = price_and_slope(curve, quantities)
    fig = base_fig(xmax=100, ymax=float(prices.max()) * 1.12)
    fig.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.02))
    fig.add_scatter(
        x=quantities, y=prices, mode="lines", name="Demand",
        line=dict(color=DEMAND_COLOR, width=3),
        hovertemplate="Q = %{x:.2f}<br>P = %{y:.2f}<extra>Demand</extra>",
    )
    if arc is not None:
        fig.add_scatter(
            x=[q_a, q_b], y=[p_a, p_b], mode="lines", name="Secant a to b",
            line=dict(color=TR_COLOR, width=3, dash="dash"), hoverinfo="skip",
        )
    tangent_q = np.array([max(0, q_a - 8), min(100, q_a + 8)])
    fig.add_scatter(
        x=tangent_q, y=p_a + slope_a * (tangent_q - q_a), mode="lines",
        name="Tangent at a", line=dict(color=TANGENT_COLOR, width=3, dash="dot"),
        hoverinfo="skip",
    )
    labels = ["a", "b"] if arc is not None else ["a, b"]
    fig.add_scatter(
        x=[q_a, q_b][:len(labels)], y=[p_a, p_b][:len(labels)], mode="markers+text",
        name="Selected points", text=labels, textposition="top center", cliponaxis=False,
        customdata=[point_a, point_b][:len(labels)],
        marker=dict(color=POINT_COLOR, size=12, line=dict(color="white", width=1)),
        hovertemplate="Q = %{x:.2f}<br>P = %{y:.2f}<br>Point elasticity = %{customdata:.3f}<extra>%{text}</extra>",
    )
    st.plotly_chart(fig, use_container_width=True, key="point_arc_chart")
    if curve == LINEAR:
        st.caption("The tangent and secant follow the same straight line. Point elasticity still changes because the price-to-quantity ratio changes.")

    at_a, at_b, between = st.columns(3)
    at_a.metric("Point elasticity at a", f"{point_a:.3f}")
    at_b.metric("Point elasticity at b", f"{point_b:.3f}")
    between.metric("Arc elasticity from a to b", "Undefined" if arc is None else f"{arc:.3f}")
    st.dataframe(
        pd.DataFrame({
            "Point": ["a", "b", "Average of a and b"],
            "Quantity": [q_a, q_b, q_mid],
            "Price": [p_a, p_b, p_mid],
            "Tangent slope (dP/dQ)": [slope_a, slope_b, None],
        }).round(3),
        hide_index=True,
        use_container_width=True,
    )

    st.markdown("#### Work through the midpoint formula")
    st.latex(r"|E_{\mathrm{arc}}| = \left|\frac{(Q_b-Q_a)/\bar Q}{(P_b-P_a)/\bar P}\right|")
    if arc is None:
        st.info("Choose different quantities to measure arc elasticity. At the same point, both percentage changes are zero.")
    else:
        st.markdown(
            f"From **a** to **b**, quantity changes by **{q_change:+.2%}** of the average quantity "
            f"and price changes by **{p_change:+.2%}** of the average price."
        )
        st.latex(
            rf"\left|\frac{{({q_b}-{q_a})/{q_mid:.2f}}}{{({p_b:.2f}-{p_a:.2f})/{p_mid:.2f}}}\right|"
            rf"\approx {arc:.3f}"
        )
    st.caption("Swap a and b to reverse both percentage changes. The averages and arc elasticity stay the same. Demand elasticities here are shown as absolute values.")

    with st.expander("How economists handle curved demand", expanded=True):
        st.markdown(
            "- With a demand equation or an estimated curve, use the tangent at the price and quantity of interest. "
            "Because this graph puts price on the vertical axis, take the reciprocal of the tangent slope before "
            "multiplying by the price-to-quantity ratio.\n"
            "- For a finite price change between two points on the same demand curve, use the midpoint formula. "
            "Bring b close to a to see the arc estimate approach point elasticity at a.\n"
            "- The shape of the curve alone cannot tell you whether elasticity varies. Try both curved examples. "
            "A constant-elasticity curve gets flatter as quantity rises while keeping the same point elasticity. "
            "Economists can estimate this form by fitting a demand equation in log price and log quantity.\n"
            "- With market data, check whether the observations trace a movement along demand. Economists use "
            "evidence such as a supply-driven price change and account for demand shifts caused by income, season, or preferences."
        )
        st.latex(r"|E_{\mathrm{point}}| = \left|\frac{P}{Q}\cdot\frac{1}{dP/dQ}\right|")
