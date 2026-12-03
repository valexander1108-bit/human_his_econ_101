import math

import plotly.graph_objects as go

from apps.common import Line, add_point, base_fig, intersect, line_y


DEMAND_COLOR = "#1d511e"
SUPPLY_COLOR = "#6C7A61"
CONTROL_COLOR = "#B38210"
DWL_COLOR = "rgba(178, 63, 53, 0.24)"
CS_COLOR = "rgba(51, 101, 138, 0.24)"
PS_COLOR = "rgba(196, 154, 108, 0.30)"


def is_valid_point(q, p):
    return math.isfinite(q) and math.isfinite(p) and q >= 0 and p >= 0


def market_bounds(xmax, ymax, *points):
    """Leave room for highlighted nonnegative outcomes without changing the model."""
    for q, p in points:
        if is_valid_point(q, p):
            xmax = max(xmax, q * 1.1)
            ymax = max(ymax, p * 1.1)
    return xmax, ymax


def quantity_at_price(line: Line, price):
    if abs(line.b) < 1e-12:
        return float("nan")
    return (price - line.a) / line.b


def add_full_span_line(fig, alpha, beta, name, xmin, xmax, ymin, ymax, width=3, dash=None, color=None):
    span = max(xmax - xmin, ymax - ymin, 10) * 100
    x0, x1 = -span, span
    fig.add_scatter(
        x=[x0, x1],
        y=[beta * x0 + alpha, beta * x1 + alpha],
        mode="lines",
        name=name,
        line=dict(width=width, dash=dash, color=color) if dash or color else dict(width=width),
    )


def add_market_lines(fig, demand, supply, xmax, ymax):
    add_full_span_line(fig, demand.a, demand.b, "Demand", 0, xmax, 0, ymax, color=DEMAND_COLOR)
    add_full_span_line(fig, supply.a, supply.b, "Supply", 0, xmax, 0, ymax, color=SUPPLY_COLOR)


def add_price_line(fig, price, xmax, name="Price control"):
    fig.add_shape(type="line", x0=0, y0=price, x1=xmax, y1=price, line=dict(width=2, dash="dash", color=CONTROL_COLOR))
    fig.add_annotation(x=xmax * 0.98, y=price, text=f"{name}: {price:.2f}", showarrow=False, yshift=12, xanchor="right")


def add_guides(fig, q, p, label, *, point="a", reference=False, position="top center"):
    color = "#33658A" if reference else CONTROL_COLOR
    add_point(fig, q, p, label, text=point, color=color,
              symbol="circle-open" if reference else "diamond", position=position, size=14)
    guide = dict(color="rgba(110,110,110,0.7)", dash="dot", width=1)
    fig.add_shape(type="line", x0=q, y0=0, x1=q, y1=p, line=guide, layer="below")
    fig.add_shape(type="line", x0=0, y0=p, x1=q, y1=p, line=guide, layer="below")


def shift_figure(xmax, ymax, baseline, current, *, show_baseline, hide_d, hide_s, show_grid):
    q0, p0 = intersect(*baseline)
    q1, p1 = intersect(*current)
    points = [(q0, p0), (q1, p1)] if show_baseline else [(q1, p1)]
    xmax, ymax = market_bounds(xmax, ymax, *points)
    fig = market_figure(xmax, ymax)
    fig.update_xaxes(showgrid=show_grid)
    fig.update_yaxes(showgrid=show_grid)
    for original, shifted, name, color, hidden in zip(
        baseline, current, ("Demand", "Supply"), (DEMAND_COLOR, SUPPLY_COLOR), (hide_d, hide_s),
    ):
        if hidden:
            continue
        if show_baseline and original != shifted:
            add_full_span_line(fig, original.a, original.b, f"Original {name.lower()}", 0, xmax, 0, ymax,
                               width=2, dash="dash", color=color)
        add_full_span_line(fig, shifted.a, shifted.b, name, 0, xmax, 0, ymax, color=color)
    same = show_baseline and math.isclose(q0, q1) and math.isclose(p0, p1)
    if show_baseline and not same and is_valid_point(q0, p0):
        add_guides(fig, q0, p0, "Original equilibrium", reference=True, position="bottom left")
    if is_valid_point(q1, p1):
        name = "Original and new equilibrium" if same else "New equilibrium"
        add_guides(fig, q1, p1, name, point="a, b" if same else "b" if show_baseline else "a")
    return fig


def add_surplus_areas(fig, demand, supply, q, price, show_cs=True, show_ps=True, *,
                      supply_quantity=None, seller_price=None,
                      demand_label="Consumer surplus", supply_label="Producer surplus"):
    """Use separate quantities for trade and separate prices for a tax wedge."""
    qs = q if supply_quantity is None else supply_quantity
    ps_price = price if seller_price is None else seller_price
    demand_end = line_y(demand, q)
    supply_end = line_y(supply, qs)
    cs = max(0.0, (demand.a + demand_end - 2 * price) * q / 2)
    ps = max(0.0, (2 * ps_price - supply.a - supply_end) * qs / 2)
    if show_cs and cs > 0:
        fig.add_trace(go.Scatter(
            x=[0, q, q, 0],
            y=[price, price, demand_end, demand.a],
            mode="lines",
            fill="toself",
            name=demand_label,
            line=dict(width=0),
            fillcolor=CS_COLOR,
            hoverinfo="skip",
        ))
    if show_ps and ps > 0:
        fig.add_trace(go.Scatter(
            x=[0, qs, qs, 0],
            y=[supply.a, supply_end, ps_price, ps_price],
            mode="lines",
            fill="toself",
            name=supply_label,
            line=dict(width=0),
            fillcolor=PS_COLOR,
            hoverinfo="skip",
        ))
    return cs, ps


def add_dwl(fig, demand, supply, q_traded, q_eq, *, show=True):
    if q_traded >= q_eq:
        return 0.0
    if show:
        fig.add_trace(go.Scatter(
            x=[q_traded, q_eq, q_traded],
            y=[line_y(supply, q_traded), line_y(demand, q_eq), line_y(demand, q_traded)],
            mode="lines",
            fill="toself",
            name="Deadweight loss",
            line=dict(width=0),
            fillcolor=DWL_COLOR,
            hoverinfo="skip",
        ))
    return max(0.0, 0.5 * (line_y(demand, q_traded) - line_y(supply, q_traded)) * (q_eq - q_traded))


def market_inputs(prefix, default_ymax=80):
    import streamlit as st
    params = st.session_state.get("selected_model_params", {})

    xmax = st.sidebar.number_input("Max Q", 10, 1000, int(params.get("xmax", 160)), 10, key=f"{prefix}_xmax")
    ymax = st.sidebar.number_input("Max P", 10, 1000, int(params.get("ymax", default_ymax)), 5, key=f"{prefix}_ymax")
    st.sidebar.markdown("**Demand**")
    ad = st.sidebar.number_input("Demand intercept", value=float(params.get("demand_intercept", 70.0)), step=1.0, key=f"{prefix}_ad")
    bd = -abs(st.sidebar.number_input("Demand slope magnitude", value=abs(float(params.get("demand_slope", -0.35))), step=0.05, format="%.3f", key=f"{prefix}_bd"))
    st.sidebar.markdown("**Supply**")
    as_ = st.sidebar.number_input("Supply intercept", value=float(params.get("supply_intercept", 10.0)), step=1.0, key=f"{prefix}_as")
    bs = abs(st.sidebar.number_input("Supply slope", value=abs(float(params.get("supply_slope", 0.25))), step=0.05, format="%.3f", key=f"{prefix}_bs"))
    return xmax, ymax, Line(ad, bd), Line(as_, bs)


def market_figure(xmax, ymax):
    fig = base_fig(xmax=xmax, ymax=ymax, x_title="Quantity (Q)", y_title="Price (P)")
    fig.update_xaxes(range=[0, xmax])
    fig.update_yaxes(range=[0, ymax])
    fig.update_layout(height=560, legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0))
    return fig


def equilibrium(demand, supply):
    return intersect(demand, supply)
