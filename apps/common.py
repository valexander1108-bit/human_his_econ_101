# apps/common.py
from dataclasses import dataclass
from string import ascii_lowercase

import plotly.graph_objects as go


def point_labels(count: int) -> list[str]:
    """Label table rows and chart points a through z, then aa, ab, and so on."""
    labels = []
    for number in range(1, count + 1):
        label = ""
        while number:
            number, letter = divmod(number - 1, len(ascii_lowercase))
            label = ascii_lowercase[letter] + label
        labels.append(label)
    return labels

@dataclass
class Line:     # P = a + bQ
    a: float
    b: float

# Consistent grid styling across all plots. Neutral opacity works on both
# Streamlit light and dark themes.
GRID_STYLE = dict(showgrid=True, gridwidth=1, gridcolor="rgba(128,128,128,0.28)")

def apply_grid(fig):
    """Keep axis titles and ticks legible across the course charts."""
    fig.update_xaxes(**GRID_STYLE, zeroline=False, automargin=True, title_standoff=12, tickfont_size=13)
    fig.update_yaxes(**GRID_STYLE, zeroline=False, automargin=True, title_standoff=12, tickfont_size=13)
    fig.update_layout(font=dict(size=14), plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
    return fig

def line_y(line: Line, q):
    return line.a + line.b*q

def intersect(d, s):
    den = (s.b - d.b)
    if abs(den) < 1e-9:
        return float("nan"), float("nan")
    q_star = (d.a - s.a) / den
    p_star = line_y(d, q_star)
    return float(q_star), float(p_star)

def base_fig(xmax=100, ymax=100, x_title="Quantity (Q)", y_title="Price (P)"):
    fig = go.Figure()
    fig.update_layout(
        margin=dict(l=55, r=24, t=48, b=50),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
        xaxis_title=x_title, yaxis_title=y_title,
        xaxis=dict(range=[0, xmax], zeroline=False),
        yaxis=dict(range=[0, ymax], zeroline=False),
        height=520,
    )
    apply_grid(fig)
    return fig

def add_line(fig, line: Line, name, q0=0, q1=100, dash=None):
    fig.add_trace(go.Scatter(
        x=[q0, q1],
        y=[line_y(line, q0), line_y(line, q1)],
        mode="lines", name=name,
        line=dict(dash=dash) if dash else None
    ))
    return fig

def add_point(fig, q, p, label, *, text=None, color="#B38210", symbol="circle", position="top center", size=11):
    fig.add_scatter(
        x=[q], y=[p], mode="markers+text", name=label,
        text=[label if text is None else text], textposition=position, cliponaxis=False,
        marker=dict(size=size, color=color, symbol=symbol, line=dict(width=1, color="white")),
        hovertemplate="(%{x:,.2f}, %{y:,.2f})<extra>%{fullData.name}</extra>",
    )
