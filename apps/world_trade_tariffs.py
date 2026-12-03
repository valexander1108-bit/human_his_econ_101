import streamlit as st

from apps.common import add_point, line_y
from apps.market_common import (
    CONTROL_COLOR,
    DWL_COLOR,
    add_guides,
    add_market_lines,
    add_surplus_areas,
    equilibrium,
    is_valid_point,
    market_bounds,
    market_figure,
    market_inputs,
    quantity_at_price,
)


def trade_quantities(demand, supply, price):
    qd = max(0.0, quantity_at_price(demand, price))
    qs = max(0.0, quantity_at_price(supply, price))
    return qd, qs


def tariff_loss(fig, curve, q_low, q_high, world_price, name, *, show):
    """Measure distortion between a domestic curve and the world price."""
    if q_low >= q_high:
        return 0.0

    p_low = line_y(curve, q_low)
    p_high = line_y(curve, q_high)
    if show:
        fig.add_scatter(
            x=[q_low, q_high, q_high, q_low],
            y=[world_price, world_price, p_high, p_low],
            mode="lines",
            fill="toself",
            name=name,
            line=dict(width=0),
            fillcolor=DWL_COLOR,
            hoverinfo="skip",
        )
    return abs((p_low + p_high) / 2 - world_price) * (q_high - q_low)


def app():
    st.subheader("World Trade Price and Tariffs")
    st.caption("In this small-country model, the world price is fixed and the tariff applies only to imports.")

    xmax, ymax, demand, supply = market_inputs("trade")
    q_eq, p_eq = equilibrium(demand, supply)
    if demand.b >= 0 or supply.b <= 0 or not is_valid_point(q_eq, p_eq):
        st.info("Set a downward-sloping demand curve and an upward-sloping supply curve that intersect at a nonnegative price and quantity.")
        return

    world_price = st.sidebar.slider("World price", 0.0, float(ymax), min(p_eq * 0.7, float(ymax)), 1.0, key="trade_world_price")
    tariff = st.sidebar.slider("Tariff per unit imported", 0.0, float(ymax), min(8.0, float(ymax)), 1.0, key="trade_tariff")

    importing = world_price < p_eq
    domestic_price = min(world_price + tariff, p_eq) if importing else world_price
    free_qd, free_qs = trade_quantities(demand, supply, world_price)
    qd, qs = trade_quantities(demand, supply, domestic_price)
    imports = max(0.0, qd - qs) if domestic_price < p_eq else 0.0
    exports = max(0.0, qs - qd) if domestic_price > p_eq else 0.0
    revenue = tariff * imports

    if world_price > p_eq:
        st.info("The country exports at the world price. An import tariff leaves this outcome unchanged.")
    elif world_price == p_eq:
        st.info("The world price equals the domestic equilibrium price, so there is no trade.")
    elif domestic_price == p_eq:
        st.info("The tariff eliminates imports. The domestic price returns to the no-trade equilibrium and tariff revenue is zero.")

    left, right = st.columns(2)
    show_surplus = left.toggle("Show consumer and producer surplus", value=True, key="trade_surplus")
    show_tariff_areas = right.toggle("Show tariff revenue and deadweight loss", value=True, key="trade_tariff_areas")

    xmax, ymax = market_bounds(xmax, ymax, (q_eq, p_eq), (free_qd, world_price),
                               (free_qs, world_price), (qd, domestic_price), (qs, domestic_price))
    fig = market_figure(xmax, ymax)
    cs, ps = add_surplus_areas(
        fig, demand, supply, qd, domestic_price,
        show_cs=show_surplus, show_ps=show_surplus, supply_quantity=qs,
    )
    production_loss = tariff_loss(
        fig, supply, free_qs, qs, world_price, "Production deadweight loss", show=show_tariff_areas,
    )
    consumption_loss = tariff_loss(
        fig, demand, qd, free_qd, world_price, "Consumption deadweight loss", show=show_tariff_areas,
    )
    if show_tariff_areas and revenue > 0:
        fig.add_scatter(
            x=[qs, qd, qd, qs],
            y=[world_price, world_price, domestic_price, domestic_price],
            mode="lines",
            fill="toself",
            name="Tariff revenue",
            fillcolor="rgba(179, 130, 16, 0.30)",
            line=dict(width=0),
            hoverinfo="skip",
        )

    add_market_lines(fig, demand, supply, xmax, ymax)
    add_guides(fig, q_eq, p_eq, "No-trade equilibrium")
    fig.add_hline(y=world_price, line=dict(dash="dash", color="#33658A"),
                  annotation_text=f"World price = {world_price:.2f}", annotation_position="top left")
    if domestic_price > world_price:
        fig.add_hline(y=domestic_price, line=dict(dash="dash", color=CONTROL_COLOR),
                      annotation_text=f"Domestic price = {domestic_price:.2f}", annotation_position="top left")
    if abs(qs - qd) > 1e-9:
        add_point(fig, qs, domestic_price, "Domestic production", text="b", color="#A4432C", symbol="square")
        add_point(fig, qd, domestic_price, "Domestic consumption", text="c", color="#33658A", symbol="diamond",
                  position="bottom center")
    for quantity, label in (((qs, "Qs"), (qd, "Qd")) if qs != qd else ((qs, "Qs = Qd"),)):
        fig.add_shape(type="line", x0=quantity, x1=quantity, y0=0, y1=domestic_price,
                      line=dict(dash="dot", width=1, color=CONTROL_COLOR))
        fig.add_annotation(x=quantity, y=0, text=label, showarrow=False,
                           xshift=-12 if label == "Qs" else 12, yshift=10)
    st.plotly_chart(fig, use_container_width=True, key="world_trade_chart")

    a, b, c, d = st.columns(4)
    a.metric("Domestic price", f"{domestic_price:.2f}", delta=f"{domestic_price - world_price:+.2f} vs. free trade", delta_color="off")
    b.metric("Domestic production", f"{qs:.2f}")
    c.metric("Domestic consumption", f"{qd:.2f}")
    d.metric("Imports" if importing or world_price == p_eq else "Exports", f"{imports if importing else exports:.2f}")
    a, b, c, d = st.columns(4)
    a.metric("Consumer surplus", f"{cs:.2f}")
    b.metric("Producer surplus", f"{ps:.2f}")
    c.metric("Tariff revenue", f"{revenue:.2f}")
    d.metric("Deadweight loss", f"{production_loss + consumption_loss:.2f}")

    st.caption(f"Free trade at the world price gives domestic production of {free_qs:.2f}, consumption of "
               f"{free_qd:.2f}, and trade of {abs(free_qd - free_qs):.2f} units.")
    if st.toggle("Full analysis", value=False, key="trade_analysis"):
        st.markdown(
            f"The production distortion is {production_loss:.2f} and the consumption distortion is "
            f"{consumption_loss:.2f}. These losses measure the cost of replacing cheaper imports with domestic "
            "production and the gains lost when consumers purchase fewer units."
        )
        st.latex(r"\text{Tariff revenue}=\text{tariff per unit}\times\text{imports}")
