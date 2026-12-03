import streamlit as st
import pandas as pd
from apps.common import Line, base_fig, add_line, point_labels

def app(scenario=None, **params):
    st.subheader("Build the Demand Curve")
    params = {**st.session_state.get("selected_model_params", {}), **params}
    if params.get("worksheet_note"):
        st.info(params["worksheet_note"])

    with st.expander("Demand schedule table and inputs", expanded=False):
        default_df = pd.DataFrame(params.get("schedule", [{"Q": 10, "P": 28}, {"Q": 30, "P": 20}, {"Q": 50, "P": 12}]))
        df = st.data_editor(
            default_df.astype(float),
            num_rows="dynamic",
            hide_index=True,
            use_container_width=True,
            key="dem_sched",
            column_config={
                "Q": st.column_config.NumberColumn(min_value=0.0, required=True),
                "P": st.column_config.NumberColumn(min_value=0.0, required=True),
            },
        )

    with st.sidebar.expander("Chart scale"):
        xmax = st.number_input("Max Q", 10, 1000, int(params.get("xmax", 100)), 10)
        ymax = st.number_input("Max P", 10, 1000, int(params.get("ymax", 50)), 5)

    # Fit P = a + bQ from the table
    df = df.dropna(subset=["Q", "P"])
    if df["Q"].nunique() >= 2:
        Q = df["Q"].astype(float).values
        P = df["P"].astype(float).values
        b = ((Q - Q.mean())*(P - P.mean())).sum() / max(((Q - Q.mean())**2).sum(), 1e-9)
        a = P.mean() - b*Q.mean()
        D = Line(a=float(a), b=float(b))
    else:
        D = Line(a=30.0, b=-0.2)

    x_limit = max(xmax, *df["Q"], 1) * 1.05
    y_limit = max(ymax, *df["P"], 1) * 1.05
    fig = base_fig(xmax=x_limit, ymax=y_limit)
    add_line(fig, D, "Demand (fit)", q1=x_limit)
    fig.add_scatter(
        x=df["Q"], y=df["P"], mode="markers+text", name="Entered observations",
        text=point_labels(len(df)), textposition="top center",
        marker=dict(size=11, color="#B38210", line=dict(width=1, color="white")), cliponaxis=False,
        hovertemplate="Q = %{x:,.2f}<br>P = %{y:,.2f}<extra>Point %{text}</extra>",
    )
    if df["Q"].nunique() < 2:
        st.caption("Enter at least two distinct quantities to fit a line. The chart shows the example line in the meantime.")
    st.plotly_chart(fig, use_container_width=True, key="dem_chart")
    st.caption(f"Estimated: **P = {D.a:.2f} + ({D.b:.3f})Q**  (β should be negative)")

    # --- Send fitted coefficients to Static Equilibrium ---
    if st.button("Send Demand Curve to Market Model", type="primary", use_container_width=True):
        st.session_state["alpha_d"] = float(D.a)
        st.session_state["beta_d"]  = float(D.b)
        st.session_state["nav_default"] = "Static Equilibrium"
        st.success("Demand coefficients sent. Opening Static Equilibrium…")
        st.rerun()
