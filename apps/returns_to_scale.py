import numpy as np
import streamlit as st

from apps.common import base_fig, point_labels


CONSTANT_FROM = 85
CONSTANT_TO = 108
INPUT_INCREASE = 0.10
INPUT_PRICE = 12


def required_inputs(output):
    """Required input index for the displayed output. The schedule is increasing."""
    distance = np.maximum(CONSTANT_FROM - output, 0) + np.maximum(output - CONSTANT_TO, 0)
    return output * (1 + 0.0015 * distance**2 / INPUT_PRICE)


def short_run_total_cost(output, capital):
    # Solve z = 4KL / (K + L) for labor at the given plant size.
    index = required_inputs(output)
    capacity_left = 4 * capital - index
    labor = np.divide(index * capital, capacity_left, out=np.full_like(index, np.inf, dtype=float),
                      where=capacity_left > 0)
    return INPUT_PRICE * (capital + labor)


def long_run_average_cost(output):
    # z is at most K + L, with equality at K = L, so equal input prices favor equal inputs.
    return INPUT_PRICE * required_inputs(output) / output


def output_after_scaling(output):
    target = (1 + INPUT_INCREASE) * required_inputs(output)
    low, high = output, output * 2
    for _ in range(40):
        midpoint = (low + high) / 2
        if required_inputs(midpoint) < target:
            low = midpoint
        else:
            high = midpoint
    return (low + high) / 2


def app():
    st.subheader("Returns to Scale and Long-Run Average Total Cost")
    st.markdown(
        "**What happens to output when a firm increases labor and capital by the same percentage?** "
        "Set a starting output to compare a 10% increase in both inputs with the resulting change in output."
    )
    initial = st.sidebar.slider("Starting output", 20, 150, 48, 1, key="returns_to_scale_output")
    scaled = output_after_scaling(initial)
    gain = (scaled / initial - 1) * 100
    if np.isclose(gain, INPUT_INCREASE * 100, atol=1e-6, rtol=0):
        classification = "Constant returns to scale"
    elif gain > INPUT_INCREASE * 100:
        classification = "Increasing returns to scale"
    else:
        classification = "Decreasing returns to scale"

    a, b, c = st.columns(3)
    a.metric("Labor and capital", "+10% each")
    b.metric("Output after scaling", f"{scaled:.1f} units", f"+{gain:.2f}% from {initial} units")
    c.metric("Returns over this change", classification)

    plant_outputs = np.array([35, 65, 95, 125, 155])
    quantities = np.unique(np.r_[np.linspace(20, 175, 450), plant_outputs, CONSTANT_FROM, CONSTANT_TO, initial, scaled])
    fig = base_fig(xmax=177, ymax=27, x_title="Output (units per period)", y_title="Average total cost ($ per unit)")
    fig.update_xaxes(range=[18, 177])
    fig.update_yaxes(range=[10, 27])
    fig.update_layout(height=545, margin=dict(l=55, r=24, t=80, b=54))

    labels = point_labels(len(plant_outputs))
    for plant, label, color in zip(plant_outputs, labels, ("#33658A", "#656B9B", "#8B641A", "#367B74", "#A45363")):
        capital = required_inputs(plant) / 2
        visible = quantities[(np.abs(quantities - plant) <= 33) & (required_inputs(quantities) < 4 * capital)]
        fig.add_scatter(
            x=visible, y=short_run_total_cost(visible, capital) / visible, name=f"SRATC {label}", mode="lines",
            line=dict(color=color, width=2),
            hovertemplate="Q = %{x:.1f}<br>Average total cost = $%{y:.2f}<extra>%{fullData.name}</extra>",
        )
        fig.add_shape(type="line", x0=plant, x1=plant, y0=10, y1=long_run_average_cost(plant),
                      line=dict(color=color, dash="dot", width=1), layer="below")

    regions = (
        (quantities <= CONSTANT_FROM, "LRATC · increasing returns", "#1D511E"),
        ((quantities >= CONSTANT_FROM) & (quantities <= CONSTANT_TO), "LRATC · constant returns", "#806115"),
        (quantities >= CONSTANT_TO, "LRATC · decreasing returns", "#A43839"),
    )
    for mask, name, color in regions:
        region = quantities[mask]
        fig.add_scatter(
            x=region, y=long_run_average_cost(region), mode="lines", name=name,
            line=dict(color=color, width=5), hovertemplate="Q = %{x:.1f}<br>LRATC = $%{y:.2f}<extra>%{fullData.name}</extra>",
        )
    fig.add_scatter(
        x=plant_outputs, y=long_run_average_cost(plant_outputs), mode="markers+text",
        name="Cost-minimizing plants", text=labels, textposition="bottom center", showlegend=False,
        marker=dict(size=8, color="#263938", line=dict(color="white", width=1)),
        hovertemplate="Plant %{text}<br>Q = %{x}<br>Minimum average cost = $%{y:.2f}<extra></extra>",
    )
    comparison = np.array([initial, scaled])
    fig.add_scatter(
        x=comparison, y=long_run_average_cost(comparison), mode="markers",
        name="Before and after scaling", customdata=["Starting output", "After a 10% input increase"],
        marker=dict(size=12, symbol=["diamond-open", "diamond"], color="#1C2B4A", line=dict(width=2)),
        hovertemplate="%{customdata}<br>Q = %{x:.2f}<br>LRATC = $%{y:.2f}<extra></extra>",
    )
    st.plotly_chart(fig, use_container_width=True, key="returns_to_scale_chart")
    st.caption("Try starting outputs of 48, 95, and 135 to see the three cases. A change that spans two regions measures returns across the whole interval.")
    st.markdown(
        "Each short-run average total cost curve shows **short-run total cost divided by output** for one fixed plant. "
        "The **LRATC envelope** picks the lowest average cost across all possible plant sizes at each output. "
        "The five short-run curves show examples of the plants a firm can choose."
    )
    with st.expander("Why returns to scale change average cost"):
        st.markdown(
            "The model holds both input prices fixed and compares cost-minimizing bundles. A 10% increase in both "
            "inputs raises total cost 10%. If output rises by more than 10%, cost per unit falls. If output rises "
            "exactly 10%, cost per unit stays constant. If output rises by less than 10%, cost per unit rises. "
            "The flat region starts at 85 units, the smallest output that attains the lowest long-run average cost."
        )
