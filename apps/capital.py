import streamlit as st

from apps.common import Line, line_y
from apps.market_common import (
    CONTROL_COLOR,
    DEMAND_COLOR,
    SUPPLY_COLOR,
    add_dwl,
    add_guides,
    add_price_line,
    add_surplus_areas,
    equilibrium,
    market_figure,
    quantity_at_price,
)


BASELINE = {
    "technology": 0.0,
    "corporate_tax": 25,
    "patience": 50,
    "savings_tax": 20,
    "risk": 0.0,
    "ceiling_enabled": False,
    "ceiling": 4.5,
}

PRESETS = (
    ("AI Productivity Boom", "technology", 5.0),
    ("Tax Cut on Savings", "savings_tax", 5),
    ("Credit Market Risk Spike", "risk", 3.0),
)


def millions(value):
    return "$" + f"{value:,.2f}M"


def focus_control(name):
    st.session_state["capital_focus"] = name


def load_scenario(name=None, value=None):
    settings = BASELINE if name is None else {**BASELINE, name: value}
    for control, setting in settings.items():
        st.session_state[f"capital_{control}"] = setting
    focus_control(name)


def controls():
    def widget_options(name):
        key = f"capital_{name}"
        st.session_state.setdefault(key, BASELINE[name])
        return {"key": key, "on_change": focus_control, "args": (name,)}

    with st.sidebar:
        st.markdown("**Firm investment demand**")
        technology = st.slider(
            "Productivity shock to MRPₖ (pp)", -4.0, 6.0, step=0.5,
            **widget_options("technology"),
        )
        corporate_tax = st.slider(
            "Corporate tax on capital returns (%)", 0, 40, step=1,
            **widget_options("corporate_tax"),
        )

        st.markdown("**Household saving supply**")
        patience = st.slider("Household patience", 0, 100, step=1, **widget_options("patience"))
        savings_tax = st.slider(
            "Tax on saving returns (%)", 0, 50, step=1, **widget_options("savings_tax"),
        )

        st.markdown("**Risk and market frictions**")
        risk = st.slider("Default risk premium (pp)", 0.0, 6.0, step=0.25, **widget_options("risk"))
        ceiling_enabled = st.toggle("Apply an interest rate ceiling", **widget_options("ceiling_enabled"))
        ceiling = st.slider(
            "Ceiling on the borrowing rate (%)", 1.0, 15.0, step=0.25,
            disabled=not ceiling_enabled, **widget_options("ceiling"),
        )
    return technology, corporate_tax, patience, savings_tax, risk, ceiling if ceiling_enabled else None


def economic_intuition(technology, corporate_tax, patience, savings_tax, risk, ceiling, shortage):
    ceiling_note = "With the ceiling off, lenders and borrowers face no legal cap on borrowing rates."
    if ceiling is not None:
        if shortage > 0:
            ceiling_note = (
                f"At the {ceiling:.2f}% ceiling, firms want {millions(shortage)} more in loans than "
                "households are willing to fund. Lending is limited by the funds households supply."
            )
        else:
            ceiling_note = f"The {ceiling:.2f}% ceiling creates no shortage at these settings."

    explanations = {
        "technology": (
            f"The technology shock is {technology:+.1f} percentage points. Higher productivity raises "
            "the marginal revenue product of capital, so firms want to borrow more at each real interest rate."
        ),
        "corporate_tax": (
            f"The corporate tax rate is {corporate_tax}%. A higher tax lowers firms' after-tax returns "
            "from investment, so they demand fewer funds at each real interest rate."
        ),
        "patience": (
            f"Household patience is {patience} out of 100. More patient households place greater value "
            "on future consumption and supply more savings at each real interest rate."
        ),
        "savings_tax": (
            f"The tax on saving returns is {savings_tax}%. Lower taxes let savers keep more of the return "
            "to postponing consumption, so they supply more funds at each real interest rate."
        ),
        "risk": (
            f"The risk premium is {risk:.2f} percentage points. A larger spread raises the rate borrowers "
            "pay relative to the rate savers receive, reducing the loans both sides can agree to."
        ),
        "ceiling": ceiling_note,
        "ceiling_enabled": ceiling_note,
    }
    baseline_note = (
        "Firms borrow to invest in productive capital. Households supply savings by postponing consumption. "
        "The market-clearing rate balances the funds firms want with the savings households supply."
    )
    st.info(f"**Economic Intuition**\n\n{explanations.get(st.session_state.get('capital_focus'), baseline_note)}")


def app():
    st.subheader("Capital + Interest")
    st.caption("Adjust firm investment demand and household saving supply in the market for loanable funds.")

    scenario_columns = st.columns(4)
    for column, (label, name, value) in zip(scenario_columns, PRESETS):
        column.button(label, key=f"capital_preset_{name}", on_click=load_scenario, args=(name, value))
    scenario_columns[-1].button("Reset to Baseline", key="capital_reset", on_click=load_scenario)

    technology, corporate_tax, patience, savings_tax, risk, ceiling = controls()
    # The taxes shift the curves at fixed slopes. The risk premium is a separate rate wedge.
    demand = Line((16 + technology) * (1 - corporate_tax / 100), -0.06)
    supply = Line(2 - 0.02 * (patience - 50) + 0.06 * (savings_tax - 20), 0.04)
    efficient_q, efficient_rate = equilibrium(demand, supply)

    borrowing_supply = Line(supply.a + risk, supply.b)
    unconstrained_q, _ = equilibrium(demand, borrowing_supply)
    market_q = max(0.0, unconstrained_q)
    borrower_rate = line_y(borrowing_supply, market_q)
    saver_rate = line_y(supply, market_q)
    shortage = 0.0
    ceiling_binds = ceiling is not None and ceiling < borrower_rate - 1e-9
    if ceiling_binds:
        borrower_rate = ceiling
        saver_rate = ceiling - risk
        demand_at_ceiling = max(0.0, quantity_at_price(demand, borrower_rate))
        supply_at_ceiling = max(0.0, quantity_at_price(supply, saver_rate))
        market_q = min(demand_at_ceiling, supply_at_ceiling)
        shortage = demand_at_ceiling - market_q

    economic_intuition(technology, corporate_tax, patience, savings_tax, risk, ceiling, shortage)

    xmax = max(260.0, 1.08 * (market_q + shortage))
    ymax = 24.0
    fig = market_figure(xmax, ymax)
    fig.update_xaxes(title="Quantity of Capital / Loanable Funds (Q, $ millions)")
    fig.update_yaxes(title="Real Interest Rate / Cost of Capital (r, % per year)",
                     ticksuffix="%", range=[min(0, saver_rate - 0.5), ymax])

    borrower_surplus, saver_surplus = add_surplus_areas(
        fig, demand, supply, market_q, borrower_rate, seller_price=saver_rate,
        demand_label="Borrower / investor surplus", supply_label="Saver surplus",
    )
    deadweight_loss = add_dwl(fig, demand, supply, market_q, efficient_q, show=efficient_q - market_q > 1e-9)

    for curve, label, color in (
        (demand, "Demand for capital (D)", DEMAND_COLOR),
        (supply, "Supply of capital (S)", SUPPLY_COLOR),
    ):
        fig.add_scatter(
            x=[0, xmax], y=[curve.a, line_y(curve, xmax)], mode="lines",
            name=label, line=dict(color=color, width=3),
            hovertemplate="Q = $%{x:.2f}M<br>r = %{y:.2f}%<extra>%{fullData.name}</extra>",
        )
    add_guides(fig, efficient_q, efficient_rate, "r* and Q*")
    fig.data[-1].name = "Equilibrium (r*, Q*)"
    if ceiling is not None:
        add_price_line(fig, ceiling, xmax, "Rate ceiling (%)")
    if risk > 0 or ceiling_binds:
        rate_markers = [(borrower_rate, "Borrowing rate", "top center")]
        if risk > 0:
            rate_markers.append((saver_rate, "Saving rate", "bottom center"))
            fig.add_shape(type="line", x0=market_q, x1=market_q, y0=saver_rate, y1=borrower_rate,
                          line=dict(color=CONTROL_COLOR, width=3))
        for rate, label, position in rate_markers:
            fig.add_scatter(
                x=[market_q], y=[rate],
                text=[f"{rate:.2f}%"], textposition=position, mode="markers+text",
                name=label, marker=dict(color=CONTROL_COLOR, size=9),
            )
        fig.add_vline(x=market_q, line=dict(color=CONTROL_COLOR, dash="dot", width=1))
    if ceiling_binds and shortage > 0:
        fig.add_shape(type="line", x0=market_q, x1=demand_at_ceiling, y0=ceiling, y1=ceiling,
                      line=dict(color=CONTROL_COLOR, width=4))
        fig.add_annotation(x=(market_q + demand_at_ceiling) / 2, y=ceiling,
                           text="Capital shortage", showarrow=False, yshift=15)

    a, b, c, d = st.columns(4)
    a.metric("Equilibrium rate r*", f"{efficient_rate:.2f}%")
    b.metric("Equilibrium quantity Q*", millions(efficient_q))
    c.metric("Borrowing rate", f"{borrower_rate:.2f}%")
    d.metric("Saving rate", f"{saver_rate:.2f}%")
    st.caption("r* and Q* are the market-clearing benchmarks at the current demand and supply settings, before the risk premium or ceiling.")
    st.plotly_chart(fig, use_container_width=True, key="capital_market_chart")

    a, b, c, d = st.columns(4)
    a.metric("Funds lent", millions(market_q))
    b.metric("Saver surplus", millions(saver_surplus / 100))
    c.metric("Borrower / investor surplus", millions(borrower_surplus / 100))
    d.metric("Deadweight loss", millions(deadweight_loss / 100))
    if ceiling is not None:
        st.metric("Capital shortage", millions(shortage))
    if market_q == 0:
        st.caption("No funds are lent at the displayed borrowing and saving rates.")

    with st.expander("How to read the surplus areas"):
        st.markdown(
            "Borrower surplus lies between demand and the borrowing rate. Saver surplus lies between the "
            "saving rate and supply. Both areas use actual funds lent and are expressed in millions of dollars "
            "per year. The model treats the premium on funded loans as a payment to intermediaries. "
            "Deadweight loss is the surplus lost on loans that no longer happen. When a ceiling rations "
            "funds, the model assumes that borrowers with the highest returns receive them first."
        )
