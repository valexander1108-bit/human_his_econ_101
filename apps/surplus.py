import streamlit as st

from apps.common import Line, add_point, line_y
from apps.market_common import (
    CONTROL_COLOR,
    add_dwl,
    add_guides,
    add_market_lines,
    add_price_line,
    add_surplus_areas,
    equilibrium,
    is_valid_point,
    market_bounds,
    market_figure,
    market_inputs,
    quantity_at_price,
)


POLICIES = ("Competitive equilibrium", "Set a market price", "Per-unit tax",
            "Quantity restriction", "Price floor", "Price ceiling")


def app():
    st.subheader("Surplus and Deadweight Loss")
    params = st.session_state.get("selected_model_params", {})
    if params.get("worksheet_note"):
        st.info(params["worksheet_note"])

    xmax, ymax, demand, supply = market_inputs("surplus")
    q_eq, p_eq = equilibrium(demand, supply)
    if demand.b >= 0 or supply.b <= 0 or not is_valid_point(q_eq, p_eq):
        st.info("Set a downward-sloping demand curve and an upward-sloping supply curve that intersect at a nonnegative price and quantity.")
        return

    default_policy = params.get("policy")
    policy = st.sidebar.selectbox(
        "Market scenario",
        POLICIES,
        index=POLICIES.index(default_policy) if default_policy in POLICIES else 0,
        key="surplus_policy",
    )

    buyer_price = seller_price = p_eq
    q_traded = q_eq
    price_line = None
    tax = 0.0
    if policy == "Per-unit tax":
        tax = st.sidebar.slider("Tax per unit", 0.0, float(ymax), float(min(max(params.get("tax", 10.0), 0), ymax)), 1.0)
        taxed_supply = Line(supply.a + tax, supply.b)
        q_policy, buyer_price = equilibrium(demand, taxed_supply)
        seller_price = buyer_price - tax
        q_traded = max(0.0, q_policy)
    elif policy == "Quantity restriction":
        default_quantity = min(max(params.get("quantity_restriction", q_eq * 0.7), 0), xmax)
        allowed = st.sidebar.slider("Allowed quantity", 0.0, float(xmax), float(default_quantity), 1.0)
        q_traded = min(allowed, q_eq)
        buyer_price = seller_price = line_y(demand, q_traded)
        st.caption("Sellers receive the market price and keep any rents created by the quantity restriction.")
    elif policy in ("Set a market price", "Price floor", "Price ceiling"):
        label, param, default = {
            "Set a market price": ("Market price", "market_price", p_eq),
            "Price floor": ("Price floor", "price_floor", p_eq + 8),
            "Price ceiling": ("Price ceiling", "price_ceiling", p_eq - 8),
        }[policy]
        default_price = float(min(max(params.get(param, default), 0), ymax))
        price_line = st.sidebar.slider(label, 0.0, float(ymax), default_price, 1.0)
        if (policy == "Set a market price"
                or (policy == "Price floor" and price_line > p_eq)
                or (policy == "Price ceiling" and price_line < p_eq)):
            buyer_price = seller_price = price_line
            qd = max(0.0, quantity_at_price(demand, price_line))
            qs = max(0.0, quantity_at_price(supply, price_line))
            q_traded = min(qd, qs)
            st.caption(
                f"At this price, buyers demand {qd:.2f} and sellers supply {qs:.2f}. "
                "The smaller quantity is traded."
            )
        else:
            st.caption("The price control is nonbinding, so the market trades at equilibrium.")

    c1, c2, c3 = st.columns(3)
    show_cs = c1.toggle("Show consumer surplus", value=True, key="surplus_cs")
    show_ps = c2.toggle("Show producer surplus", value=True, key="surplus_ps")
    show_dwl = c3.toggle("Show deadweight loss", value=True, key="surplus_dwl")

    xmax, ymax = market_bounds(xmax, ymax, (q_eq, p_eq), (q_traded, buyer_price))
    fig = market_figure(xmax, ymax)
    cs, ps = add_surplus_areas(fig, demand, supply, q_traded, buyer_price,
                               show_cs=show_cs, show_ps=show_ps, seller_price=seller_price)
    dwl = add_dwl(fig, demand, supply, q_traded, q_eq, show=show_dwl)
    add_market_lines(fig, demand, supply, xmax, ymax)
    add_guides(fig, q_eq, p_eq, "Equilibrium")
    if price_line is not None:
        add_price_line(fig, price_line, xmax, policy if policy != "Set a market price" else "Market price")
    if 0 < q_traded < q_eq:
        fig.add_vline(x=q_traded, line=dict(dash="dot", width=1, color=CONTROL_COLOR),
                      annotation_text=f"Traded Q = {q_traded:.1f}", annotation_position="bottom right")
        label = "Buyer price" if tax > 0 else "Actual trade"
        add_point(fig, q_traded, buyer_price, label, text="b", color="#33658A", symbol="diamond")
    if tax > 0 and q_traded > 0:
        add_point(fig, q_traded, seller_price, "Seller price", text="c", color="#A4432C", position="bottom center")
        fig.add_shape(type="line", x0=q_traded, x1=q_traded, y0=seller_price, y1=buyer_price,
                      line=dict(width=3, color=CONTROL_COLOR))
        fig.add_annotation(x=q_traded, y=(buyer_price + seller_price) / 2,
                           text=f"Tax = {tax:.2f}", showarrow=False, xshift=42)

    st.plotly_chart(fig, use_container_width=True, key="surplus_chart")

    tax_revenue = tax * q_traded
    a, b, c, d = st.columns(4)
    a.metric("Consumer surplus", f"{cs:.2f}")
    b.metric("Producer surplus", f"{ps:.2f}")
    c.metric("Total surplus", f"{cs + ps + tax_revenue:.2f}")
    d.metric("Deadweight loss", f"{dwl:.2f}")
    a, b, c, d = st.columns(4)
    a.metric("Efficient quantity", f"{q_eq:.2f}")
    b.metric("Quantity traded", f"{q_traded:.2f}")
    c.metric("Buyer price", f"{buyer_price:.2f}" if q_traded > 0 else "—")
    d.metric("Seller price", f"{seller_price:.2f}" if q_traded > 0 else "—")
    if policy == "Per-unit tax":
        st.metric("Tax revenue", f"{tax_revenue:.2f}")

    if st.toggle("Full analysis", value=False, key="surplus_analysis"):
        st.markdown(
            "Consumer surplus is the area between demand and the price buyers pay. Producer surplus is "
            "the area between supply and the price sellers receive. The model allocates trades to buyers with "
            "the highest willingness to pay and sellers with the lowest costs. Total surplus includes any tax revenue. "
            f"The deadweight loss triangle measures gains from trades between {q_traded:.2f} and {q_eq:.2f} "
            "that the market outcome leaves unrealized."
        )
        st.latex(r"CS=Q_T\left[\frac{P_D(0)+P_D(Q_T)}{2}-P_B\right]")
        st.latex(r"PS=Q_T\left[P_S-\frac{MC(0)+MC(Q_T)}{2}\right]")
        st.caption("P_B and P_S are the buyer and seller prices. MC is the supply curve.")
        st.latex(r"\text{DWL}=\frac{1}{2}\left[P_D(Q_T)-P_S(Q_T)\right]\left(Q^*-Q_T\right)")
