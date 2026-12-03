import math

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

from apps.common import apply_grid


MC_COLOR = "#1d511e"
ATC_COLOR = "#B23F35"
AVC_COLOR = "#33658A"
PRICE_COLOR = "#85640E"
DEMAND_COLOR = "#33658A"
SUPPLY_COLOR = "#1d511e"
ALT_COLOR = "#694F85"
BASE = 1.20
LINEAR = -0.010
CURVATURE = 0.00025
MIN_AVC_Q = -LINEAR / (2 * CURVATURE)
MIN_AVC = BASE + LINEAR * MIN_AVC_Q + CURVATURE * MIN_AVC_Q**2
LONG_RUN_PRICE = 1.70


def mc_quantity(intercept, mr_decline=0):
    """Find the higher-output crossing of MR and MC."""
    a = 3 * CURVATURE
    b = 2 * LINEAR + mr_decline
    discriminant = b**2 - 4 * a * (BASE - intercept)
    return max(0.0, (-b + math.sqrt(discriminant)) / (2 * a)) if discriminant >= 0 else 0.0


EFFICIENT_Q = mc_quantity(LONG_RUN_PRICE)
BASE_FIXED = EFFICIENT_Q**2 * (LINEAR + 2 * CURVATURE * EFFICIENT_Q)


def avc(q):
    return BASE + LINEAR * q + CURVATURE * q**2


def mc(q):
    return BASE + 2 * LINEAR * q + 3 * CURVATURE * q**2


def atc(q, fixed=BASE_FIXED):
    return avc(q) + fixed / q


def minimum_atc_quantity(fixed, demand_slope=0):
    roots = np.roots([2 * CURVATURE, LINEAR + demand_slope, 0, -fixed])
    return next(root.real for root in roots if np.isreal(root) and root.real > 0)


def add_line(fig, x, y, name, color, dash="solid", **panel):
    fig.add_trace(go.Scatter(
        x=x, y=y, mode="lines", name=name, line=dict(color=color, width=3, dash=dash),
        hovertemplate="Quantity: %{x:.2f}<br>Price or cost: $%{y:.2f}<extra>%{fullData.name}</extra>",
    ), **panel)


def add_dot(fig, q, p, text, name, color, position="top center", symbol="circle", **panel):
    fig.add_trace(go.Scatter(
        x=[q], y=[p], mode="markers+text", name=name, text=[text], textposition=position,
        marker=dict(size=12, color=color, symbol=symbol, line=dict(color="white", width=1)),
        cliponaxis=False, showlegend=False,
        hovertemplate="Quantity: %{x:.2f}<br>Price or cost: $%{y:.2f}<extra>%{fullData.name}</extra>",
    ), **panel)


def add_profit_box(fig, q, price, average, **panel):
    if q <= 0 or math.isclose(price, average, abs_tol=1e-7):
        return
    profit = price > average
    fig.add_trace(go.Scatter(
        x=[0, q, q, 0], y=[average, average, price, price], mode="lines", fill="toself",
        fillcolor="rgba(29,81,30,0.22)" if profit else "rgba(178,63,53,0.22)",
        name="Profit area" if profit else "Loss area", line=dict(width=0), hoverinfo="skip",
    ), **panel)
    fig.add_shape(
        type="line", x0=q, x1=q, y0=average, y1=price,
        line=dict(color=MC_COLOR if profit else ATC_COLOR, width=3), **panel,
    )


def style_chart(fig, height=500):
    fig.update_layout(height=height, margin=dict(l=46, r=24, t=76, b=46),
                      legend=dict(orientation="h", yanchor="bottom", y=1.04))
    apply_grid(fig)


def firm_axes(fig, xmax, ymax):
    fig.update_xaxes(title="Firm output per period", range=[0, xmax])
    fig.update_yaxes(title="Price or cost per unit ($)", range=[0, ymax])


def cost_curves(fig, xmax, fixed=BASE_FIXED, show_avc=False, **panel):
    q = np.linspace(0, xmax, 250)
    avg_q = np.linspace(8, xmax, 250)
    add_line(fig, q, mc(q), "MC", MC_COLOR, **panel)
    add_line(fig, avg_q, atc(avg_q, fixed), "ATC", ATC_COLOR, **panel)
    if show_avc:
        add_line(fig, q, avc(q), "AVC", AVC_COLOR, **panel)


def profit_readout(q, price, average=None, fixed=None):
    margin = price - average if q > 0 and average is not None else None
    if margin is not None and math.isclose(margin, 0, abs_tol=1e-7):
        margin = 0.0
    result = q * margin if margin is not None else -fixed if q == 0 and fixed is not None else None
    first, second, third = st.columns(3)
    first.metric("Output", f"{q:.2f} units")
    second.metric("Profit or loss per unit", f"${margin:+.2f}" if margin is not None else "—")
    third.metric("Economic profit", f"${result:+.2f}" if result is not None else "—")
    if margin is not None:
        st.caption(
            f"Area = (price − ATC) × output = (${price:.2f} − ${average:.2f}) × {q:.2f} = ${result:+.2f}. "
            "The calculation uses the unrounded values."
        )
    elif q == 0:
        st.caption("At zero output there is no per-unit margin or rectangle. The firm still pays its short-run fixed cost.")


def scheduled_profit(params):
    schedule = pd.DataFrame(params["mc_schedule"], columns=["Q", "MC"]).sort_values("Q").reset_index(drop=True)
    initial = float(params.get("price", 70))
    price = st.sidebar.slider("Market price", 0.1, max(200.0, initial), initial, 0.1, key="pc_p_schedule")
    candidate = schedule.iloc[(schedule["MC"] - price).abs().idxmin()]
    average = params.get("atc_at_q")
    variable = params.get("avc_at_q")
    q = float(candidate.Q) if variable is None or price >= variable else 0.0
    fixed = params.get("fixed_cost")
    if fixed is None and average is not None and variable is not None:
        fixed = (average - variable) * candidate.Q
    fig = go.Figure()
    if average is not None:
        add_profit_box(fig, q, price, average)
    xmax = max(1.0, schedule["Q"].max())
    add_line(fig, schedule["Q"], schedule["MC"], "Scheduled MC", MC_COLOR)
    add_line(fig, [0, xmax], [price, price], "P = MR", PRICE_COLOR)
    if q > 0:
        add_dot(fig, q, candidate.MC, "a", "Closest scheduled MC", MC_COLOR, "bottom right")
        if average is not None:
            add_dot(fig, q, average, "b", "Worksheet ATC", ATC_COLOR, "bottom left")
    fig.update_xaxes(title="Firm output per period", range=[0, xmax * 1.12])
    fig.update_yaxes(title="Price or cost per unit ($)")
    style_chart(fig)
    st.plotly_chart(fig, use_container_width=True, key="pc_profit_schedule")
    st.caption("The worksheet view uses the closest MC in the provided schedule and the supplied average costs.")
    profit_readout(q, price, average, fixed)


def pc_profit_app():
    st.subheader("Perfect Competition: Profit Maximization")
    st.markdown("Find the firm's output on rising MC where **P = MR = MC**. Compare price with ATC at that output to see the profit or loss.")
    params = st.session_state.get("selected_model_params", {})
    if params.get("worksheet_note"):
        st.info(params["worksheet_note"])
    if params.get("mc_schedule"):
        scheduled_profit(params)
        return

    initial_price = float(params.get("price", 2.30))
    initial_fixed = float(params.get("fixed_cost", BASE_FIXED))
    price = st.sidebar.slider("Market price per unit ($)", 0.10, max(3.50, initial_price), initial_price, 0.05, key="pc_p")
    with st.sidebar.expander("Change fixed cost"):
        fixed = st.number_input("Fixed cost per period ($)", 0.0, max(100.0, initial_fixed), initial_fixed, 1.0, key="pc_fc")

    q = mc_quantity(price) if price >= MIN_AVC else 0.0
    average = atc(q, fixed) if q > 0 else None
    xmax = max(70, q * 1.2)
    fig = go.Figure()
    if q > 0:
        add_profit_box(fig, q, price, average)
    cost_curves(fig, xmax, fixed, show_avc=True)
    add_line(fig, [0, xmax], [price, price], "P = MR", PRICE_COLOR)
    if q > 0:
        add_dot(fig, q, price, "a", "Price at chosen output", PRICE_COLOR, "top left")
        if not math.isclose(average, price, abs_tol=1e-7):
            add_dot(fig, q, average, "b", "ATC at chosen output", ATC_COLOR, "bottom right")
        fig.add_vline(x=q, line=dict(color="#888888", dash="dot", width=1))
    ymax = max(3.75, price * 1.2, average * 1.18 if average is not None else 0)
    firm_axes(fig, xmax, ymax)
    style_chart(fig)
    st.plotly_chart(fig, use_container_width=True, key="pc_profit")
    if q == 0:
        st.info(f"Price is below minimum AVC (${MIN_AVC:.2f}). The firm shuts down for this period.")
    elif math.isclose(price, MIN_AVC):
        st.info("Price equals minimum AVC. Producing this amount and shutting down both leave a loss equal to fixed cost.")
    profit_readout(q, price, average, fixed)


def shutdown_app():
    st.subheader("Perfect Competition: Shutdown Point")
    price = st.sidebar.slider("Market price per unit ($)", 0.50, 2.80, 1.35, 0.05, key="sd_p")
    xmax = 63
    below = price < MIN_AVC and not math.isclose(price, MIN_AVC)
    indifferent = math.isclose(price, MIN_AVC)
    q = 0 if below else mc_quantity(price)
    fig = go.Figure()
    cost_curves(fig, xmax, show_avc=True)
    add_line(fig, [0, xmax], [price, price], "P = MR", PRICE_COLOR)
    fig.add_shape(type="line", x0=0, x1=MIN_AVC_Q, y0=MIN_AVC, y1=MIN_AVC, line=dict(color=AVC_COLOR, dash="dash"))
    fig.add_shape(type="line", x0=MIN_AVC_Q, x1=MIN_AVC_Q, y0=0, y1=MIN_AVC,
                  line=dict(color=AVC_COLOR, dash="dash"))
    add_dot(fig, MIN_AVC_Q, MIN_AVC, "a · Shutdown point", "MC = minimum AVC", AVC_COLOR, "bottom right", "diamond")
    if not indifferent:
        add_dot(fig, q, price, "b", "Shutdown at zero output" if below else "Output where P = MC", PRICE_COLOR, "top right")
    firm_axes(fig, xmax, 3.1)
    style_chart(fig)
    st.plotly_chart(fig, use_container_width=True, key="shutdown")
    st.metric("Shutdown price · minimum AVC", f"${MIN_AVC:.2f}")
    if indifferent:
        st.info(f"At the shutdown price, the firm is indifferent between producing {MIN_AVC_Q:.0f} units and producing zero.")
    elif below:
        st.info("Price is below minimum AVC. Shut down and incur only fixed cost.")
    elif price < LONG_RUN_PRICE:
        st.info(f"Produce {q:.2f} units. Price covers variable cost and part of fixed cost, so operating reduces the loss.")
    else:
        st.info(f"Produce {q:.2f} units. Price covers both variable and fixed costs at this output.")


def long_run_exit_app():
    st.subheader("Long-Run Equilibrium: Entry and Exit")
    scenario = st.sidebar.radio("Market demand for oats", ("Rises", "Falls"), key="lr_oats_scenario")
    entry = scenario == "Rises"
    short_price = 2.30 if entry else 1.35
    short_q = mc_quantity(short_price)
    short_atc = atc(short_q)
    initial_firms = 24
    initial_market_q = initial_firms * EFFICIENT_Q
    short_market_q = initial_firms * short_q
    demand_slope = 0.0015
    d1 = LONG_RUN_PRICE + demand_slope * initial_market_q
    d2 = short_price + demand_slope * short_market_q
    final_market_q = (d2 - LONG_RUN_PRICE) / demand_slope
    final_firms = final_market_q / EFFICIENT_Q

    fig = make_subplots(rows=1, cols=2, subplot_titles=("Market for oats", "One price-taking farm"), horizontal_spacing=0.15)
    market = dict(row=1, col=1)
    firm = dict(row=1, col=2)
    market_xmax = max(initial_market_q, short_market_q, final_market_q) * 1.24
    farm_xmax = 63
    ymax = 3.20
    market_q = np.linspace(0, market_xmax, 260)
    add_line(fig, market_q, d1 - demand_slope * market_q, "D₁ · initial demand", DEMAND_COLOR, "dash", **market)
    add_line(fig, market_q, d2 - demand_slope * market_q, "D₂ · new demand", DEMAND_COLOR, **market)
    for firms, label, dash, color in (
        (initial_firms, "S₁ · before entry or exit", "dash", SUPPLY_COLOR),
        (final_firms, "S₂ · after entry or exit", "solid", ALT_COLOR),
    ):
        per_farm_q = np.linspace(MIN_AVC_Q, market_xmax / firms, 220)
        add_line(fig, firms * per_farm_q, mc(per_farm_q), label, color, dash, **market)

    for label, q, p, name, position in (
        ("a", initial_market_q, LONG_RUN_PRICE, "Initial equilibrium", "bottom left"),
        ("b", short_market_q, short_price, "Short-run equilibrium", "top center"),
        ("c", final_market_q, LONG_RUN_PRICE, "New long-run equilibrium", "bottom right"),
    ):
        add_dot(fig, q, p, label, name, PRICE_COLOR, position, **market)
        fig.add_shape(type="line", x0=q, x1=q, y0=0, y1=p, line=dict(color="#888888", dash="dot", width=1), **market)
    for q, p in ((max(initial_market_q, final_market_q), LONG_RUN_PRICE), (short_market_q, short_price)):
        fig.add_shape(type="line", x0=0, x1=q, y0=p, y1=p,
                      line=dict(color="#888888", dash="dot", width=1), **market)

    add_profit_box(fig, short_q, short_price, short_atc, **firm)
    cost_curves(fig, farm_xmax, **firm)
    add_line(fig, [0, farm_xmax], [LONG_RUN_PRICE] * 2, "MR₁ · initial and long-run price", PRICE_COLOR, "dash", **firm)
    add_line(fig, [0, farm_xmax], [short_price] * 2, "MR₂ · short-run price", ALT_COLOR, **firm)
    add_dot(fig, EFFICIENT_Q, LONG_RUN_PRICE, "a, c", "Zero economic profit", PRICE_COLOR, "bottom right", **firm)
    add_dot(fig, short_q, short_price, "b", "Short-run output", ALT_COLOR, "top right", **firm)
    for q, p in ((EFFICIENT_Q, LONG_RUN_PRICE), (short_q, short_price)):
        fig.add_shape(type="line", x0=q, x1=q, y0=0, y1=p, line=dict(color="#888888", dash="dot", width=1), **firm)
    fig.update_xaxes(title="Market output (bushels per period)", range=[0, market_xmax], **market)
    fig.update_xaxes(title="Farm output (bushels per period)", range=[0, farm_xmax], **firm)
    price_ticks = sorted([0, 0.5, 1.0, short_price, LONG_RUN_PRICE, 3.0])
    fig.update_yaxes(title="Price per bushel ($)", range=[0, ymax], tickvals=price_ticks, tickformat=".2f", **market)
    fig.update_yaxes(title="Price or cost per bushel ($)", range=[0, ymax], tickvals=price_ticks, tickformat=".2f", **firm)
    style_chart(fig, 540)
    fig.update_layout(margin=dict(t=110), legend=dict(orientation="h", yanchor="bottom", y=1.12))
    st.plotly_chart(fig, use_container_width=True, key="long_run")
    short_profit = (short_price - short_atc) * short_q
    st.markdown(
        f"**a → b.** With the number of farms fixed, market price moves from ${LONG_RUN_PRICE:.2f} to ${short_price:.2f}. "
        f"Each farm changes output and earns ${abs(short_profit):.2f} in {'economic profit' if entry else 'economic losses'} per period."
    )
    st.markdown(
        f"**b → c.** {'Entry expands' if entry else 'Exit contracts'} market supply. With identical farms, free entry and exit, "
        f"and unchanged input costs, price returns to ${LONG_RUN_PRICE:.2f}. Market output changes, while each remaining farm "
        "again produces at minimum ATC and earns zero economic profit."
    )


MONOPOLY_SLOPE = 0.035
DIFFERENTIATED_SLOPE = 0.040
MONOPOLY_BASE = LONG_RUN_PRICE + MONOPOLY_SLOPE * EFFICIENT_Q
DIFFERENTIATED_Q = minimum_atc_quantity(BASE_FIXED, DIFFERENTIATED_SLOPE)
DIFFERENTIATED_BASE = atc(DIFFERENTIATED_Q) + DIFFERENTIATED_SLOPE * DIFFERENTIATED_Q


def price_maker_graph(intercept, slope, key, prior_demand=None):
    q = mc_quantity(intercept, 2 * slope)
    price = intercept - slope * q
    average = atc(q)
    xmax = 63
    x = np.linspace(0, xmax, 300)
    fig = go.Figure()
    add_profit_box(fig, q, price, average)
    cost_curves(fig, xmax)
    if prior_demand is not None:
        prior_intercept, prior_label = prior_demand
        add_line(fig, x, prior_intercept - slope * x, prior_label, "#86929A", "dash")
    add_line(fig, x, intercept - slope * x, "Demand", DEMAND_COLOR)
    add_line(fig, x, intercept - 2 * slope * x, "MR", PRICE_COLOR, "dash")
    add_dot(fig, q, price, "a", "Price on demand", DEMAND_COLOR, "top right")
    add_dot(fig, q, mc(q), "b", "MR = MC", MC_COLOR, "bottom right")
    if not math.isclose(price, average, abs_tol=1e-7):
        add_dot(fig, q, average, "c", "ATC at chosen output", ATC_COLOR, "bottom left")
    fig.add_vline(x=q, line=dict(color="#888888", dash="dot", width=1))
    firm_axes(fig, xmax, max(3.8, intercept * 1.06))
    style_chart(fig)
    st.plotly_chart(fig, use_container_width=True, key=key)
    profit_readout(q, price, average)


def monopoly_app():
    st.subheader("Monopoly: Profit Maximization")
    st.markdown("A monopolist chooses output where **MR = MC**, then sets the price consumers will pay on the demand curve.")
    scenario = st.sidebar.radio("Demand strength", ("Lower", "Baseline", "Higher"), index=1, key="monopoly_demand")
    shifts = {"Lower": -0.30, "Baseline": 0.0, "Higher": 0.40}
    price_maker_graph(MONOPOLY_BASE + shifts[scenario], MONOPOLY_SLOPE, "monopoly")


def monopolistic_competition_app():
    st.subheader("Monopolistic Competition: Entry, Exit, and Zero Profit")
    st.markdown("A differentiated seller faces downward-sloping demand. Entry gives customers more substitutes, reducing demand for each incumbent's product.")
    stage = st.sidebar.radio(
        "Firm outcome", ("Short run · profit", "Short run · loss", "Long run · after entry", "Long run · after exit"),
        key="monopolistic_stage",
    )
    shift = {"Short run · profit": 0.55, "Short run · loss": -0.20}.get(stage, 0.0)
    prior_demand = {
        "Long run · after entry": (DIFFERENTIATED_BASE + 0.55, "Demand before entry"),
        "Long run · after exit": (DIFFERENTIATED_BASE - 0.20, "Demand before exit"),
    }.get(stage)
    price_maker_graph(DIFFERENTIATED_BASE + shift, DIFFERENTIATED_SLOPE, "monopolistic_competition", prior_demand)
    if shift > 0:
        st.caption("Profit attracts entry. Demand for this firm's product shifts inward until it is tangent to ATC.")
    elif shift < 0:
        st.caption("Persistent losses cause some firms to exit. Demand for each surviving firm can rise until it is tangent to ATC.")
    else:
        st.caption(
            "At a, demand touches ATC and price equals ATC. The firm earns zero economic profit. "
            "Price still exceeds the marginal cost at b."
        )


def efficiency_app(differentiated=False):
    comparison = "Monopolistic Competition" if differentiated else "Monopoly"
    st.subheader(f"{comparison} vs. Perfect Competition: Efficiency")
    st.markdown(
        "**Allocative efficiency** occurs where willingness to pay equals marginal cost. "
        "**Productive efficiency** here means producing at minimum ATC."
    )
    focus = st.radio("Highlight", ("Allocative efficiency", "Productive efficiency"), horizontal=True,
                     key=f"efficiency_focus_{differentiated}")
    allocative = focus == "Allocative efficiency"
    intercept, slope = ((DIFFERENTIATED_BASE, DIFFERENTIATED_SLOPE) if differentiated
                        else (MONOPOLY_BASE, MONOPOLY_SLOPE))
    q = mc_quantity(intercept, 2 * slope)
    price = intercept - slope * q
    efficient_quantity = mc_quantity(intercept, slope)
    xmax = 60
    x = np.linspace(0, xmax, 300)
    fig = make_subplots(rows=1, cols=2, subplot_titles=("Perfect competition · one firm", comparison))
    left = dict(row=1, col=1)
    right = dict(row=1, col=2)

    for panel in (left, right):
        cost_curves(fig, xmax, **panel)
    for trace in fig.data[2:]:
        trace.showlegend = False
    add_line(fig, [0, xmax], [LONG_RUN_PRICE] * 2, "Competitive P = MR", PRICE_COLOR, "dash", **left)
    add_line(fig, x, intercept - slope * x, "Seller demand", DEMAND_COLOR, **right)
    add_line(fig, x, intercept - 2 * slope * x, "Seller MR", ALT_COLOR, "dash", **right)
    add_dot(fig, EFFICIENT_Q, LONG_RUN_PRICE, "a", "P = MC = minimum ATC", PRICE_COLOR, "bottom right", **left)
    add_dot(fig, q, price, "b", "Seller price on demand", DEMAND_COLOR, "top right", **right)
    if allocative:
        add_dot(fig, q, mc(q), "c", "Marginal cost at seller output", MC_COLOR, "bottom left", **right)
        fig.add_shape(type="line", x0=q, x1=q, y0=mc(q), y1=price,
                      line=dict(color=ALT_COLOR, dash="dot", width=3), **right)
        if not differentiated:
            span = np.linspace(q, efficient_quantity, 80)
            fig.add_trace(go.Scatter(
                x=np.r_[span, span[::-1]], y=np.r_[intercept - slope * span, mc(span[::-1])],
                mode="lines", line=dict(width=0), fill="toself", fillcolor="rgba(178,63,53,0.22)",
                name="Deadweight loss", hoverinfo="skip",
            ), **right)
            add_dot(fig, efficient_quantity, mc(efficient_quantity), "d", "Competitive market output benchmark", PRICE_COLOR,
                    "bottom right", **right)
    else:
        add_dot(fig, EFFICIENT_Q, LONG_RUN_PRICE, "c", "Minimum ATC", ATC_COLOR, "bottom right", **right)
        fig.add_shape(type="line", x0=q, x1=EFFICIENT_Q, y0=0.40, y1=0.40,
                      line=dict(color=ALT_COLOR, width=3), **right)
        for output in (q, EFFICIENT_Q):
            fig.add_shape(type="line", x0=output, x1=output, y0=0, y1=atc(output),
                          line=dict(color="#888888", dash="dot"), **right)
    firm_axes(fig, xmax, max(3.8, intercept * 1.12))
    style_chart(fig, 510)
    st.plotly_chart(fig, use_container_width=True, key=f"efficiency_chart_{differentiated}")
    if allocative:
        st.caption(f"At a, the competitive firm takes price as given and produces where P = MC. At b, the seller charges ${price:.2f}, above its marginal cost of ${mc(q):.2f} at c.")
        if differentiated:
            st.caption("The price–cost gap is measured for one variety. A market-wide welfare comparison would also need to account for product variety.")
        else:
            st.caption("With the same market demand and marginal cost, the shaded area is the surplus lost when the monopolist stops before the competitive quantity at d.")
    else:
        st.caption(f"The seller produces {q:.2f} units, below the {EFFICIENT_Q:.2f} units that minimize ATC. The horizontal segment shows the gap to minimum-cost output.")
        if differentiated:
            st.caption("Free entry eliminates economic profit. A downward-sloping demand curve still touches ATC to the left of its minimum, leaving excess capacity.")
