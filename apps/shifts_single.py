import streamlit as st

from apps.common import Line, intersect
from apps.market_common import is_valid_point, shift_figure


def app(scenario=None, **params):
    st.subheader("Shifts — Demand or Supply (single curve)")
    params = {**st.session_state.get("selected_model_params", {}), **params}
    if params.get("worksheet_note"):
        st.info(params["worksheet_note"])

    # Visible axes box (students stay in the non-negative quadrant)
    xmax = st.sidebar.number_input("Minimum quantity range", 10, 1000, int(params.get("xmax", 200)), 10)
    ymax = st.sidebar.number_input("Minimum price range", 10, 1000, int(params.get("ymax", 50)), 5)

    # Baseline coefficients: P = α + βQ
    st.sidebar.markdown("**Baseline Curves** *(P = α + βQ)*")
    ad = st.sidebar.number_input("Demand α", value=float(params.get("demand_intercept", 30.0)), step=1.0)
    bd = st.sidebar.number_input("Demand β", value=float(params.get("demand_slope", -0.2)), step=0.05, format="%.3f")
    as_ = st.sidebar.number_input("Supply α", value=float(params.get("supply_intercept", 5.0)), step=1.0)
    bs  = st.sidebar.number_input("Supply β", value=float(params.get("supply_slope", 0.1)), step=0.05, format="%.3f")

    # Build baseline lines
    D0, S0 = Line(ad, bd), Line(as_, bs)

    # SINGLE SHIFT ONLY: remove pivot, keep vertical (parallel) shift Δα
    shift_options = ["Demand", "Supply"]
    default_which = params.get("shift_curve", "Demand")
    which = st.radio("Shift which curve?", shift_options, index=shift_options.index(default_which) if default_which in shift_options else 0, horizontal=True)
    d_alpha = st.slider("Vertical shift Δα (parallel shift only)", -20.0, 20.0, float(params.get("shift_delta", 0.0)), 0.5)

    # Apply the shift (parallel only)
    if which == "Demand":
        D1, S1 = Line(D0.a + d_alpha, D0.b), S0
    else:
        D1, S1 = D0, Line(S0.a + d_alpha, S0.b)

    # Equilibria
    q0, p0 = intersect(D0, S0)  # baseline equilibrium
    q1, p1 = intersect(D1, S1)  # shifted equilibrium

    # Display options
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        hide_d = st.toggle("Hide Demand", value=False)
    with c2:
        hide_s = st.toggle("Hide Supply", value=False)
    with c3:
        show_grid = st.toggle("Show grid", value=True)
    with c4:
        show_baseline = st.toggle("Show baseline (ghost)", value=True)

    fig = shift_figure(xmax, ymax, (D0, S0), (D1, S1), show_baseline=show_baseline,
                       hide_d=hide_d, hide_s=hide_s, show_grid=show_grid)

    # Render
    st.plotly_chart(fig, use_container_width=True, key="shift_single_chart")

    # Direction summary
    if is_valid_point(q0, p0) and is_valid_point(q1, p1):
        price_dir = "↑" if p1 > p0 else ("↓" if p1 < p0 else "no change")
        qty_dir   = "↑" if q1 > q0 else ("↓" if q1 < q0 else "no change")
        st.markdown(f"**Price:** {price_dir} &nbsp; | &nbsp; **Quantity:** {qty_dir}")

    else:
        st.caption("At least one pair of curves has no equilibrium in the nonnegative quadrant.")

    # Advanced toggle
    show_adv = st.toggle("Advanced (show equations)", value=False, key="single_shift_adv")
    if show_adv:
        st.latex(r"P = \alpha + \beta Q")
        st.caption("Demand typically has β < 0; Supply has β > 0.")
