# Module 12 Urban Policy Lab — Catto Scholarship app (v2)

Intro to Microeconomics · Prof. Velazquez · Saint Joseph's University

A single-file Streamlit app aligned to the Urban Policy Lab activity packet. It replaces the earlier three-tab Catto app.

## Install on velazquez.streamlit.app
1. Copy `catto_policy_lab.py` into the repo as `pages/12_Catto_Policy_Lab.py`, replacing the old version.
2. Copy the `reigart_archive/` folder (title page, page 4, page 5 of Reigart's 1835 report, American Philosophical Society) into the same `pages/` folder, or the repo root. The B.1 archive tab displays these photographs.
3. Optional: paste a link to a full scan into `REIGART_URL` at the top of the file to add an "Open the full report" button.
4. Make sure `requirements.txt` includes streamlit ≥ 1.50 and plotly, then push.

Run locally: `streamlit run catto_policy_lab.py`

## Flow and navigation
- **Activity A:** laptops closed.
- **Activity B:** every student opens the app on their own laptop and picks their role in the sidebar. The app jumps to that role's page:
  - B.1 for the Implementation and Legal Specialists;
  - B.2 for the Project Manager, Analyst I and Analyst II.

  Each page opens with a "Your job here" box. Students record every answer in the packet.
- **Activity C:** everyone goes to "C · Share, test and plan," which has three tabs:
  - **Step 1 · Share:** laptops closed; shows the order in which roles report.
  - **Step 2 · Free tuition vs. subsidy:** Analyst II checks the math and switches free tuition onto the graph; the comparison table stays hidden behind a toggle.
  - **Step 3 · Game plan:** a laptops-closed checklist; the plan is written in each student's packet.

| Page | Contents |
|---|---|
| Start here | Role picker, schedule |
| B.1 · Qualitative research | Timeline anchors; Reigart reading guide; three pre-selected articles (Moretti 2004, Dynarski 2003, Bettinger et al. 2012) with DOI links and reading questions |
| B.2 · Quantitative research | Steps 1–5 with check-my-work boxes and hints; Step 6 graph with layers you can turn on and off, for saving as Figure 1 |
| C · Share, test and plan | Step 1 share · Step 2 free tuition vs. subsidy · Step 3 game-plan checklist |

The app has no text boxes and no downloads. It only checks numeric answers and draws graphs; every written answer goes in the packet.
