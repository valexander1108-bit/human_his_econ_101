# Module 12 Catto Policy Lab — Streamlit app

Intro to Microeconomics · Prof. Velazquez · Saint Joseph's University

A single-file app for the Catto Scholarship policy lab. It replaces the earlier 9-scenario Policy Lab app.

## Add to velazquez.streamlit.app
1. Copy `catto_policy_lab.py` into the repo as `pages/12_Catto_Policy_Lab.py`.
2. Delete the old `pages/12_Policy_Lab.py` and `policy_lab_scenarios.py` if you installed them.
3. Make sure `requirements.txt` includes streamlit ≥ 1.50, plotly and pandas, then push.

Run locally: `streamlit run catto_policy_lab.py`

## Tabs
1. **Measure the Externality (Steps 1–5):** equations, a check-my-work grader for 7 answers, and a graph with points and deadweight loss hidden until students toggle them on.
2. **Test the Policy (Step 6):** a slider for the external benefit E (to test sensitivity), a per-student subsidy slider, a free-tuition comparison, who captures the subsidy, and dollar figures.
3. **Policy Brief Builder:** drafts the four brief headings, fills in the measured results, and downloads them as `.md`.

All groups answer the same research question, shown in the sidebar; Tab ② walks through three shared tasks (subsidy vs. free tuition, sensitivity, reality check). Student work is not saved between visits.
