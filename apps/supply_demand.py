import streamlit as st
from apps.common import Line, base_fig, intersect
from apps.market_common import (
    DEMAND_COLOR, SUPPLY_COLOR, add_full_span_line, add_guides, is_valid_point, market_bounds,
)

# ---------- App ----------
def app(scenario=None, **params):
    st.subheader("Market Model")
    params = {**st.session_state.get("selected_model_params", {}), **params}
    if params.get("worksheet_note"):
        st.info(params["worksheet_note"])

    # ---- Axes bounds (define the visible 'box' we will clip to) ----
    xmax = st.sidebar.number_input("Minimum quantity range", 10, 1000, int(params.get("xmax", 200)), 10)
    ymax = st.sidebar.number_input("Minimum price range", 10, 1000, int(params.get("ymax", 50)), 5)
    xmin, ymin = 0.0, 0.0  # we teach in the non-negative quadrant

    # ---- Demand inputs ----
    st.sidebar.markdown("**DEMAND**")
    ad = st.sidebar.number_input("α (intercept)", value=float(params.get("demand_intercept", st.session_state.get("alpha_d", 30.0))),
                                 step=1.0)
    bd = st.sidebar.number_input("β (negative slope)", value=float(params.get("demand_slope", st.session_state.get("beta_d", -0.2))),
                                 step=0.05, format="%.3f")

    # ---- Supply inputs ----
    st.sidebar.markdown("**SUPPLY**")
    as_ = st.sidebar.number_input("α (intercept)", value=float(params.get("supply_intercept", st.session_state.get("alpha_s", 5.0))),
                                  step=1.0)
    bs  = st.sidebar.number_input("β (positive slope)", value=float(params.get("supply_slope", st.session_state.get("beta_s", 0.1))),
                                  step=0.05, format="%.3f")

    # Build Line objects for algebraic utilities / intersection
    D, S = Line(ad, bd), Line(as_, bs)
    q_star, p_star = intersect(D, S)

    # Persist previous equilibrium for continuity cues
    if "prev_eq" not in st.session_state:
        st.session_state.prev_eq = None

    # ---- Visibility toggles ----
    c1, c2, c3 = st.columns(3)
    with c1:
        hide_d = st.toggle("Hide Demand", value=False, key="d_hd")
    with c2:
        hide_s = st.toggle("Hide Supply", value=False, key="s_hd")
    with c3:
        show_grid = st.toggle("Show grid", value=True, key="show_grid")

    valid_equilibrium = is_valid_point(q_star, p_star)
    if not hide_d and not hide_s and valid_equilibrium:
        visible_point = (q_star, p_star)
    elif hide_d or hide_s:
        visible_point = st.session_state.prev_eq
    else:
        visible_point = None
    if visible_point is not None:
        xmax, ymax = market_bounds(xmax, ymax, visible_point)

    # ---- Figure ----
    fig = base_fig(xmax=xmax, ymax=ymax)

    # Ensure our box is exactly what the helper expects
    fig.update_xaxes(range=[xmin, xmax], title="Quantity (Q)")
    fig.update_yaxes(range=[ymin, ymax], title="Price (P)")

    # Grid + background (clean & readable)
    fig.update_xaxes(showgrid=show_grid, gridwidth=1, gridcolor="rgba(128,128,128,0.28)", zeroline=False, ticks="outside")
    fig.update_yaxes(showgrid=show_grid, gridwidth=1, gridcolor="rgba(128,128,128,0.28)", zeroline=False, ticks="outside")
    fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")

    # Full-span lines (touch edges)
    if not hide_d:
        add_full_span_line(fig, ad, bd, "Demand", xmin, xmax, ymin, ymax, color=DEMAND_COLOR)
    if not hide_s:
        add_full_span_line(fig, as_, bs, "Supply", xmin, xmax, ymin, ymax, color=SUPPLY_COLOR)

    if visible_point is not None:
        if hide_d or hide_s:
            add_guides(fig, *visible_point, "Previous equilibrium", reference=True)
        else:
            add_guides(fig, *visible_point, "Market equilibrium")
            st.session_state.prev_eq = visible_point

    st.plotly_chart(fig, use_container_width=True, key="eq_chart")
    if valid_equilibrium and not (hide_d or hide_s):
        st.markdown(f"**Market equilibrium (a)** · Quantity Q* = {q_star:.2f} · Price P* = {p_star:.2f}")
    elif visible_point is not None:
        st.caption("Point a shows the previous equilibrium while a curve is hidden.")
    elif not valid_equilibrium and not (hide_d or hide_s):
        st.info("The curves have no unique intersection at a nonnegative price and quantity.")

    # ---- Advanced math panel (kept inside the app for neatness) ----
    show_adv = st.toggle("Advanced (show equations)", value=False, key="stat_equ__adv")
    if show_adv:
        st.latex(r"P = \alpha + \beta Q")
        st.caption("Demand typically has β < 0; Supply has β > 0.")

    # Detect whether we preloaded coefficients from a schedule page
    prefilled = any(k in st.session_state for k in ("alpha_d","beta_d","alpha_s","beta_s"))
    if prefilled:
        st.caption("Loaded coefficients from a schedule page.")
