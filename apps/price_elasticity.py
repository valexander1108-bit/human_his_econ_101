import streamlit as st

from apps.elasticity_demand import app as demand_app
from apps.elasticity_supply import app as supply_app


def app():
    curve = st.radio("Curve", ("Demand", "Supply"), horizontal=True, key="price_elasticity_curve")
    if curve == "Demand":
        demand_app()
    else:
        supply_app()
