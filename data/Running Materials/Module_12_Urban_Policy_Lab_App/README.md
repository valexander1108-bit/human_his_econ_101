# Module 12 Urban Policy Lab — Catto Scholarship app (v2)

Intro to Microeconomics · Prof. Velazquez · Saint Joseph's University

A single-file Streamlit app aligned to the Urban Policy Lab activity packet. It replaces the earlier three-tab Catto app.

## Install on velazquez.streamlit.app
1. Copy `catto_policy_lab.py` into the repo as `pages/12_Catto_Policy_Lab.py`, replacing the old version.
2. Optional: paste the Reigart 1835 PDF link into `REIGART_URL` at the top of the file so students get an Open button. If it is left blank, students are sent to Canvas.
3. Make sure `requirements.txt` includes streamlit ≥ 1.50 and plotly, then push.

Run locally: `streamlit run catto_policy_lab.py`

## Navigation by role
Students choose their role in the sidebar. "Show only my pages" (on by default) lists only that role's pages. Each page then opens with a "Your job here" box that names the role's task and device.

| Page | Roles | Device |
|---|---|---|
| Start here | Everyone | — |
| B.1 · Qualitative research | Implementation Specialist, Legal Specialist | Laptop C |
| B.2 · Quantitative research | Project Manager, Analyst I, Analyst II | Laptops A and B |
| Strand Exchange | Everyone | Laptops closed |
| C · Step 1 · Test "free" | Everyone (Analyst II drives) | Laptop B |
| C · Steps 2–3 · Brief builder | Project Manager, Implementation Specialist | Laptop A |

What each page contains:
- **Start here:** the group's hypothesis and the lab schedule.
- **B.1 · Qualitative research:**
  - the timeline anchor events;
  - a reading guide for the Reigart document;
  - three pre-selected articles (Moretti 2004, Dynarski 2003, Bettinger et al. 2012), with DOI links and reading questions.
- **B.2 · Quantitative research:**
  - Steps 1–5, each with "check my work" boxes and hints;
  - Step 6, a graph students can check layer by layer (equilibrium points, deadweight loss, subsidy) and save as Figure 1.
- **Strand Exchange:** a laptops-closed reminder and the reading order.
- **C · Step 1 · Test "free":** checks for the free-tuition math, a switch that adds free tuition to the graph, and a comparison table behind a toggle.
- **C · Steps 2–3 · Brief builder:** findings, recommendation and writing assignments, downloaded as a `.md` planning file.

Entries are kept when students move between pages, but nothing is saved after the browser tab closes. Each laptop has its own session, so groups should download their results before leaving.
