import math

import numpy as np
import plotly.graph_objects as go
import streamlit as st

from apps.common import apply_grid
from apps.market_common import add_guides


FACTOR_COLOR = "#6C7A61"
MRP_COLOR = "#1d511e"
MFC_COLOR = "#C49A6C"


def cobb_douglas_output(a, land, labor, capital, al, be, ga):
    return a * (land ** al) * (labor ** be) * (capital ** ga)


def marginal_product(output, factor_qty, exponent):
    return exponent * output / max(factor_qty, 1e-9)


def demand_wage(intercept, slope, q):
    return intercept - slope * q


def supply_wage(intercept, slope, q):
    return intercept + slope * q


def factor_equilibrium(d_intercept, d_slope, s_intercept, s_slope):
    den = d_slope + s_slope
    if den <= 0:
        return float("nan"), float("nan")
    q = (d_intercept - s_intercept) / den
    if q < 0:
        return 0.0, float("nan")
    p = demand_wage(d_intercept, d_slope, q)
    return q, p


def factor_market_chart(name, price_label, d_intercept, d_slope, s_intercept, s_slope, xmax, ymax):
    q_eq, p_eq = factor_equilibrium(d_intercept, d_slope, s_intercept, s_slope)
    if math.isfinite(p_eq):
        xmax = max(xmax, q_eq * 1.12)
        ymax = max(ymax, p_eq * 1.12)
    q_vals = np.linspace(0, xmax, 300)
    d_vals = demand_wage(d_intercept, d_slope, q_vals)
    s_vals = supply_wage(s_intercept, s_slope, q_vals)

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=q_vals[d_vals >= 0], y=d_vals[d_vals >= 0], mode="lines", name=f"Demand for {name} (MRP)", line=dict(width=3, color=MRP_COLOR)))
    fig.add_trace(go.Scatter(x=q_vals[s_vals <= ymax * 1.2], y=s_vals[s_vals <= ymax * 1.2], mode="lines", name=f"Supply of {name}", line=dict(width=3, color=MFC_COLOR)))
    if not math.isnan(q_eq):
        add_guides(fig, q_eq, p_eq, "Market equilibrium")
    fig.update_xaxes(range=[0, xmax], title=f"Quantity of {name}")
    fig.update_yaxes(range=[0, ymax], title=price_label)
    fig.update_layout(height=540, legend=dict(orientation="h", y=1.02, x=0), margin=dict(l=40, r=20, t=20, b=40))
    apply_grid(fig)
    return fig, q_eq, p_eq


def independent_factor_app(name, price_label, default_supply, default_productivity, default_other_factor):
    st.subheader(f"{name} Market")
    st.markdown(
        "Firms hire inputs for the extra revenue they generate. This model assumes firms take the "
        "price of their output as given, so **MRP = VMP**. The market price of the input comes from both demand and supply."
    )
    with st.sidebar:
        st.markdown(f"**{name} demand · marginal revenue product**")
        output_price = st.slider(
            "Output selling price", 1.0, 20.0, 6.0, 0.5, key=f"{name}_out_price",
            help="A higher output price raises the revenue earned from each extra unit produced, shifting MRP and demand out.",
        )
        productivity = st.slider(
            f"{name} productivity · marginal product", 0.10, 5.00, default_productivity, 0.05,
            key=f"{name}_prod", help="Greater marginal product raises MRP at each relevant input quantity.",
        )
        other_factor = st.slider(
            "Complementary capital and inputs", 1.0, 200.0, default_other_factor, 1.0,
            key=f"{name}_other", help="In this model, complementary inputs raise marginal product and shift demand out.",
        )
        st.markdown(f"**{name} supply**")
        supply_intercept = st.slider(
            f"Minimum starting {price_label.lower()} · supply intercept", 0.0, 120.0, default_supply, 1.0,
            key=f"{name}_s_int", help="A higher minimum shifts supply up. For labor, stronger outside options can raise the wage workers require.",
        )
        supply_slope = st.slider(
            f"Additional {price_label.lower()} needed as hiring grows · supply slope",
            0.05, 2.0, 0.35, 0.05, key=f"{name}_s_slope",
            help="A steeper supply curve requires a larger pay increase to attract each additional unit of the input.",
        )
        with st.expander("Chart scale"):
            xmax = st.number_input("Minimum quantity range", 20, 1000, 120, 10, key=f"{name}_xmax")
            ymax = st.number_input(f"Minimum {price_label.lower()} range", 20, 1000, 120, 10, key=f"{name}_ymax")

    demand_intercept = output_price * productivity * math.sqrt(other_factor)
    demand_slope = demand_intercept / 150
    fig, q_eq, p_eq = factor_market_chart(name, price_label, demand_intercept, demand_slope, supply_intercept, supply_slope, xmax, ymax)
    st.plotly_chart(fig, use_container_width=True, key=f"{name}_chart")

    c1, c2, c3 = st.columns(3)
    c1.metric("Equilibrium quantity", f"{q_eq:.2f}")
    c2.metric(f"Market {price_label.lower()}", f"{p_eq:.2f}" if q_eq > 0 else "—")
    c3.metric("MRP at market quantity", f"{p_eq:.2f}" if q_eq > 0 else "—")
    if q_eq > 0:
        st.caption(f"At point a, the market {price_label.lower()} equals MRP for the last unit hired. Changing supply can move point a along the same MRP curve.")
    else:
        st.info(f"No units are hired. Firms' initial MRP is at or below the minimum {price_label.lower()} needed to attract supply.")

    if st.toggle("Full analysis", value=False, key=f"{name}_analysis"):
        st.markdown(
            f"""
Demand for {name.lower()} is derived demand: firms demand the input because it helps produce output that can be sold. Raising output price, productivity, or complementary inputs shifts factor demand outward. The equilibrium {price_label.lower()} is where the factor demand curve intersects the supply curve.
"""
        )
        st.latex(r"\mathrm{MRP}_F=MR\times MP_F,\qquad \mathrm{VMP}_F=P_{\mathrm{output}}\times MP_F")
        st.caption("With price-taking firms, marginal revenue equals the output price, so both expressions give the same value.")
