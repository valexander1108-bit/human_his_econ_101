import numpy as np
import streamlit as st
import plotly.graph_objects as go
from apps.bundle_schedule import add_bundle_points, bundle_schedule
from apps.common import apply_grid

def app(scenario=None, **params):
    st.subheader("Production Possibilities Curve (PPC)")
    params = {**st.session_state.get("selected_model_params", {}), **params}
    note = params.get("worksheet_note")
    x_label = params.get("x_label", "Good X")
    y_label = params.get("y_label", "Good Y")
    if note:
        st.info(note)

    # --- Sidebar controls ---
    with st.sidebar.expander("Frontier Settings", True):
        x_max = st.number_input(f"Max output of {x_label} (intercept a)", 1.0, 10_000.0, float(params.get("x_max", 100.0)), 5.0)
        y_max = st.number_input(f"Max output of {y_label} (intercept b)", 1.0, 10_000.0, float(params.get("y_max", 100.0)), 5.0)
        k = st.slider("Curvature (k)", 1.0, 6.0, float(params.get("k", 2.5)), 0.1)  # k=1 linear; k>1 bowed out
        shift_pct = st.slider("Tech/Labor shift (%)", -50, 200, 0, 5)
        show_baseline = st.checkbox("Show baseline frontier", value=True)

    a = x_max
    b = y_max
    a_shift = a * (1 + shift_pct/100.0)
    b_shift = b * (1 + shift_pct/100.0)

    # superellipse frontier:  (x/a)^k + (y/b)^k = 1  ->  y(x) = b * (1 - (x/a)^k)^(1/k)
    def y_on_ppf(x, A, B, K):
        x = np.clip(x, 0, A)
        val = np.maximum(0.0, 1.0 - (x/A)**K)
        return B * (val ** (1.0/K))

    xs = np.linspace(0, a_shift, 400)
    ys_shift = y_on_ppf(xs, a_shift, b_shift, k)
    ys_base = y_on_ppf(np.linspace(0, a, 400), a, b, k)

    # pick a point on the shifted PPF to read opportunity cost
    qx = st.slider("Choose a production level of X to analyze", 0.0, float(a_shift), float(a_shift*0.4), step=0.5)
    y1 = y_on_ppf(qx, a_shift, b_shift, k)
    if k == 1:
        oc_x = b_shift / a_shift
    elif y1 == 0:
        oc_x = float("inf")
    else:
        oc_x = (b_shift / a_shift) * ((qx / a_shift) / (y1 / b_shift)) ** (k - 1)

    def classify(x, y):
        resource_use = (x / a_shift) ** k + (y / b_shift) ** k
        if np.isclose(resource_use, 1, rtol=1e-9, atol=1e-9):
            return "On the frontier"
        return "Feasible, inside the frontier" if resource_use < 1 else "Unattainable"

    bundles = bundle_schedule(
        params.get("points") or [(a * fraction, None) for fraction in (0, 0.25, 0.5, 0.75, 1)],
        lambda x: y_on_ppf(x, a_shift, b_shift, k), classify,
        title="PPC bundle table and inputs", key="ppc_bundles", x_label=x_label, y_label=y_label,
    )

    fig = go.Figure()
    if show_baseline:
        xsb = np.linspace(0, a, 400)
        fig.add_trace(go.Scatter(x=xsb, y=ys_base, mode="lines", name="PPF (baseline)", line=dict(dash="dash")))
    fig.add_trace(go.Scatter(x=xs, y=ys_shift, mode="lines", name="PPF"))
    add_bundle_points(fig, bundles)
    fig.add_scatter(x=[qx], y=[y1], mode="markers", name="Opportunity-cost point",
                    marker=dict(size=13, symbol="diamond-open", color="#33658A", line=dict(width=2)),
                    cliponaxis=False)

    fig.update_layout(
        xaxis_title=f"{x_label} (quantity)", yaxis_title=f"{y_label} (quantity)",
        xaxis=dict(range=[0, 1.08 * max(a if show_baseline else 0, a_shift, *bundles.iloc[:, 1])], zeroline=False),
        yaxis=dict(range=[0, 1.08 * max(b if show_baseline else 0, b_shift, *bundles.iloc[:, 2])], zeroline=False),
        height=520, margin=dict(l=40, r=20, t=20, b=40)
    )
    apply_grid(fig)
    st.plotly_chart(fig, use_container_width=True,key="ppc_chart")
    if np.isinf(oc_x):
        st.caption(f"At X = {qx:.2f}, all resources produce X. The frontier is vertical at this endpoint.")
    else:
        st.caption(f"At X = {qx:.2f} and Y = {y1:.2f}, the marginal opportunity cost of X is {oc_x:.3f} units of Y per unit of X.")
    show_adv = st.toggle("Advanced (show equations)", key="ppc_adv2")
    if show_adv:
        st.latex(r"(x/a)^k + (y/b)^k = 1,\qquad \text{Marginal opportunity cost of X}=-\frac{dy}{dx}")
