import json
from html import escape
from pathlib import Path

import pandas as pd
import streamlit as st

from apps.common import base_fig
from pages.explore_map_timeline import parse_year, pretty_year


DATA_DIR = Path(__file__).resolve().parents[1] / "data"
GREEN = "#368775"
BLUE = "#3979AE"
GOLD = "#A16E27"
GRAY = "#657180"
CENTURY_ESTIMATES = {"Early 1400s": 1425, "Late 1400s": 1475}


def course_examples():
    path = DATA_DIR / "historical_map_scenarios.json"
    scenarios = json.loads(path.read_text(encoding="utf-8"))
    by_year = {}
    for scenario in scenarios:
        date = scenario["year"]
        year = parse_year(date)
        label = escape(scenario["title"])
        if year is None and date in CENTURY_ESTIMATES:
            year = CENTURY_ESTIMATES[date]
            label += f" ({date})"
        if year is not None:
            by_year.setdefault(year, []).append(label)
    return by_year


def timeline_chart(y_title, start, end):
    fig = base_fig(xmax=end, y_title=y_title, x_title="Calendar year (negative years are BCE)")
    padding = (end - start) * 0.015
    fig.update_xaxes(range=[start - padding, end + padding], tickformat="d")
    fig.update_layout(
        hovermode="closest",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
        margin=dict(l=55, r=25, t=62, b=52),
    )
    return fig


def add_course_examples(fig, examples, start, end):
    years = sorted(year for year in examples if start <= year <= end)
    fig.update_layout(
        yaxis=dict(domain=[0.11, 1]),
        yaxis2=dict(domain=[0, 0.065], range=[0, 1], visible=False),
        xaxis=dict(anchor="y2"),
    )
    fig.add_scatter(
        x=years, y=[0.5] * len(years), yaxis="y2", mode="markers",
        name="Course examples", marker=dict(color=GRAY, size=7, symbol="diamond"),
        customdata=[
            f"{pretty_year(year)}<br>" + "<br>".join(examples[year])
            for year in years
        ],
        hovertemplate="%{customdata}<extra>Course examples</extra>",
    )


def historical_range(examples, end, key):
    start = min(examples)
    period = st.radio(
        "Time range", ("Full course timeline", "Since 1700", "Since 1950"),
        horizontal=True, key=f"{key}_range",
    )
    return {"Full course timeline": start, "Since 1700": 1700, "Since 1950": 1950}[period], end


def world_gdp_app():
    st.subheader("Global GDP over Time")
    data = pd.read_csv(DATA_DIR / "module_6" / "world_gdp.csv")
    examples = course_examples()
    first_year = int(data["year"].min())
    start, end = historical_range(examples, int(data["year"].max()), "module6_gdp")
    logarithmic = st.toggle("Logarithmic GDP scale", key="module6_gdp_log",
                            help="On this scale, equal vertical distances represent equal percentage changes.")

    fig = timeline_chart("World GDP (trillions of 2021 international dollars)", start, end)
    fig.update_layout(yaxis=dict(type="log" if logarithmic else "linear", autorange=True, rangemode="tozero"))
    if start < first_year:
        fig.add_vrect(x0=start, x1=first_year, fillcolor=GRAY, opacity=0.10, line_width=0, layer="below")
        fig.add_annotation(x=(start + first_year) / 2, y=0.68, yref="y domain",
                           text="GDP estimates begin in 1 CE", showarrow=False, font=dict(color=GRAY))
    fig.add_scatter(
        x=data["year"], y=data["gdp_2021_international_dollars"] / 1e12,
        mode="lines+markers", name="World GDP", line=dict(color=GREEN, width=3), marker=dict(size=5),
        hovertemplate="%{x} CE<br>%{y:,.2f} trillion international-$<extra>World GDP</extra>",
    )
    add_course_examples(fig, examples, start, end)
    st.plotly_chart(fig, use_container_width=True, key="module6_gdp_chart")
    st.caption(
        "GDP measures total output and is adjusted for inflation and purchasing power across countries. "
        "Early points are sparse historical estimates. Lines connect published points. Hover over the diamonds "
        "to see examples from the course. [Our World in Data, using Maddison and World Bank data]"
        "(https://ourworldindata.org/grapher/global-gdp-over-the-long-run)"
    )


def atmospheric_co2_app():
    st.subheader("Atmospheric CO₂ Hockey Stick")
    data = pd.read_csv(DATA_DIR / "module_6" / "atmospheric_co2.csv")
    examples = course_examples()
    start, end = historical_range(examples, int(data["year"].max()), "module6_co2")

    fig = timeline_chart("Atmospheric CO₂ (parts per million)", start, end)
    fig.update_layout(yaxis=dict(range=[250, 440]))
    for (name, series), color in zip(data.groupby("series", sort=False), (BLUE, GOLD)):
        visible = series.loc[series["year"].between(start, end)]
        marked = set(visible.index[[0, -1]]) if not visible.empty else set()
        if name == "NOAA Mauna Loa annual means":
            marked.update(visible.index[visible["year"] % 20 == 0])
        fig.add_scatter(
            x=series["year"], y=series["co2_ppm"], name=name, mode="lines+markers",
            marker=dict(size=[7 if index in marked else 0 for index in series.index]),
            line=dict(color=color, width=2.5), customdata=[pretty_year(round(year)) for year in series["year"]],
            hovertemplate="%{customdata}<br>%{y:.2f} ppm<extra>%{fullData.name}</extra>",
        )
    add_course_examples(fig, examples, start, end)
    st.plotly_chart(fig, use_container_width=True, key="module6_co2_chart")
    st.caption(
        "The older series reconstructs atmospheric CO₂ from Antarctic ice cores. The modern series shows "
        "annual averages measured at Mauna Loa beginning in 1959. Hover over the diamonds to see examples "
        "from the course. [Bereiter et al., NOAA paleoclimate archive]"
        "(https://www.ncei.noaa.gov/access/paleo-search/study/17975) · "
        "[NOAA Global Monitoring Laboratory](https://gml.noaa.gov/ccgg/trends/data.html)"
    )


def global_inequality_app():
    st.subheader("Global Income Inequality Within and Between Countries")
    data = pd.read_csv(DATA_DIR / "module_6" / "global_income_inequality.csv")

    fig = timeline_chart("Theil index (higher means more inequality)", 1920, 2020)
    fig.update_xaxes(title="Year")
    fig.update_layout(yaxis=dict(autorange=True, rangemode="tozero"))
    for field, label, color, dash in (
        ("within_country_theil", "Within countries", BLUE, "solid"),
        ("between_country_theil", "Between countries", GOLD, "solid"),
        ("global_theil", "Global total", GRAY, "dash"),
    ):
        fig.add_scatter(
            x=data["year"], y=data[field], name=label, mode="lines+markers",
            line=dict(color=color, dash=dash, width=3), marker=dict(size=6),
            hovertemplate="%{x}<br>Theil index: %{y:.3f}<extra>%{fullData.name}</extra>",
        )
    st.plotly_chart(fig, use_container_width=True, key="module6_inequality_chart")
    st.caption(
        "The within-country component measures income differences among people in the same country. "
        "The between-country component measures differences in average income across countries. "
        "The two components add up to global income inequality. The chart covers a century of comparable "
        "published estimates, from 1920 to 2020. [Chancel and Piketty, World Inequality Lab]"
        "(https://wid.world/news-article/global-income-inequality-1820-2020/)"
    )
