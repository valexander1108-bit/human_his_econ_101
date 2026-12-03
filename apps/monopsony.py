import streamlit as st

from apps.common import Line, base_fig, intersect, line_y
from apps.market_common import DEMAND_COLOR, SUPPLY_COLOR


def app():
    st.subheader("Monopsony: Wages, MRP, and VMP")
    st.markdown(
        "A **monopsony** is a labor market with one buyer. In this model the employer sets one wage "
        "for everyone it hires. Compare this employer with wage-taking firms facing the same market "
        "labor supply and demand."
    )
    with st.sidebar:
        employer = st.radio("Labor market", ("Monopsony", "Competitive hiring"), key="monopsony_employer")
        mr_discount = st.slider(
            "Output market · MR below selling price (%)", 0, 40, 0, 5, key="monopsony_mr_discount",
            help="At zero, the employer takes the output price as given. A positive setting represents a seller whose marginal revenue is below its price.",
        )
        supply_slope = st.slider(
            "Extra wage needed per additional unit of labor", 0.10, 0.60, 0.25, 0.05,
            key="monopsony_supply_slope",
            help="A larger value makes labor supply steeper. Hiring more hours then requires a bigger increase in the wage.",
        )
    has_monopsony = employer == "Monopsony"
    vmp = Line(36, -0.45)
    mr_share = 1 - mr_discount / 100
    mrp = Line(vmp.a * mr_share, vmp.b * mr_share)
    supply = Line(8, supply_slope)
    marginal_cost = Line(supply.a, 2 * supply.b)

    competitive_labor, competitive_wage = intersect(mrp, supply)
    labor, mrp_at_hire = intersect(mrp, marginal_cost) if has_monopsony else (competitive_labor, competitive_wage)
    wage = line_y(supply, labor) if has_monopsony else competitive_wage
    vmp_at_hire = line_y(vmp, labor)

    xmax = 66
    fig = base_fig(xmax, max(40, line_y(supply, xmax)) * 1.03,
                   x_title="Employment (worker-hours)", y_title="Wage, cost, or revenue ($ per worker-hour)")
    curves = [
        (mrp, "Labor demand · MRP" if mr_discount else "Labor demand · MRP = VMP", DEMAND_COLOR, "solid"),
        (supply, "Labor supply · wage required", SUPPLY_COLOR, "solid"),
    ]
    if has_monopsony:
        curves.append((marginal_cost, "Marginal labor cost", "#8C5536", "dash"))
    if mr_discount:
        curves.append((vmp, "VMP · valued at selling price", "#33658A", "dot"))
    for curve, name, color, dash in curves:
        fig.add_scatter(
            x=[0, xmax], y=[curve.a, line_y(curve, xmax)], mode="lines", name=name,
            line=dict(color=color, width=3, dash=dash),
            hovertemplate="Labor = %{x:.2f}<br>$%{y:.2f} per worker-hour<extra>%{fullData.name}</extra>",
        )

    points = [("a", competitive_labor, competitive_wage, "Competitive benchmark", "top right", "#33658A")]
    if has_monopsony:
        points.extend([
            ("b", labor, mrp_at_hire, "MRP equals marginal labor cost", "top left", DEMAND_COLOR),
            ("c", labor, wage, "Wage paid on labor supply", "bottom right", SUPPLY_COLOR),
        ])
    if mr_discount:
        points.append(("d", labor, vmp_at_hire, "VMP at chosen employment", "top right", "#33658A"))
    fig.add_shape(type="line", x0=labor, x1=labor, y0=0, y1=vmp_at_hire,
                  line=dict(color="#888888", width=1, dash="dot"))
    for label, x, y, meaning, position, color in points:
        fig.add_scatter(
            x=[x], y=[y], mode="markers+text", text=[label], name=meaning, showlegend=False,
            textposition=position, marker=dict(size=11, color=color, line=dict(width=1, color="white")),
            hovertemplate="Labor = %{x:.2f}<br>$%{y:.2f} per worker-hour<extra>%{fullData.name}</extra>",
        )
    fig.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.02))
    st.plotly_chart(fig, use_container_width=True, key="monopsony_chart")

    hired, pay, hiring_gap, selling_gap = st.columns(4)
    hired.metric("Employment", f"{labor:.2f} hours")
    pay.metric("Wage paid", f"${wage:.2f}")
    hiring_gap.metric("MRP minus wage", f"${mrp_at_hire - wage:.2f}")
    selling_gap.metric("VMP minus MRP", f"${vmp_at_hire - mrp_at_hire:.2f}")
    if has_monopsony:
        st.markdown(
            "**Read the graph.** At **b**, the employer chooses employment where MRP equals marginal "
            "labor cost. At **c**, the supply curve gives the wage required to hire that many hours. "
            "Hiring another hour requires raising pay for all hours, so marginal labor cost exceeds "
            "the wage. Point **a** shows the higher wage and employment under competitive hiring."
        )
    else:
        st.markdown(
            "**Read the graph.** At **a**, labor demand and supply determine employment and the market wage. "
            "Each employer takes that wage as given, and the wage equals MRP at the last hour hired."
        )
    st.markdown(
        "**Two distinct gaps.** Buyer power in the labor market separates MRP from the wage. Seller power "
        "in the output market lowers marginal revenue below the selling price, separating MRP from VMP "
        "and shifting labor demand down. With price-taking sellers, the two product measures coincide."
    )
    with st.expander("Show the equations"):
        st.latex(r"MRP_L=MR\times MP_L,\qquad VMP_L=P\times MP_L")
        st.latex(r"w(L)=a+bL,\qquad w(L)L=aL+bL^2,\qquad MLC(L)=a+2bL")
        st.caption("The marginal labor cost formula applies to a single employer that pays one wage and faces the upward-sloping supply curve.")
