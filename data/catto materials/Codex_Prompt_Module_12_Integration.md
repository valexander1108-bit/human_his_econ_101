# Codex prompt: integrate the Module 12 Urban Policy Lab into my classroom app

Paste everything below the line into Codex. Upload these files alongside it:
- `Module_12_Urban_Policy_Lab_App.zip`, which contains:
  - `catto_policy_lab.py`
  - `reigart_archive/` (3 photos)
  - `requirements.txt`
  - `README.md`
  - `tests/test_module12_policy_lab.py`
- Optional, for reference only: the instructor guide and role packets (`.docx`).

---

## Context

This repository is my classroom Streamlit app for Intro to Microeconomics at Saint Joseph's University, deployed at velazquez.streamlit.app. Each module has its own page.

I'm uploading a finished, tested page for **Module 12: Urban Policy Lab (The Catto Scholarship)**. Please integrate it into the existing app so it works exactly like the other module pages. Don't redesign it.

The uploaded zip contains:

| File | What it is |
|---|---|
| `catto_policy_lab.py` | The complete Module 12 page. It is a single Streamlit file: Python, Plotly, no other local imports. |
| `reigart_archive/` | Three JPG photographs of Emanuel Reigart's 1835 report (title page, page 4, page 5). The page displays them on its B.1 "Historical archive" tab. |
| `requirements.txt` | streamlit ≥ 1.50, plotly ≥ 5.20 |
| `tests/test_module12_policy_lab.py` | Smoke tests using `streamlit.testing.v1.AppTest` |
| `README.md` | Notes on the page |

## Step 1: Inspect before changing anything

Look at the repo and tell me, in a short plan, before you edit:
1. **Navigation:** how pages are registered. Is it the `pages/` folder convention, `st.navigation`/`st.Page`, or a custom router? How are other modules named and ordered?
2. **Existing Module 12 files:** whether there is already a Module 12 page, or an older policy-lab page. Look for names like `12_Policy_Lab.py`, `12_Catto_Policy_Lab.py` or `policy_lab_scenarios.py`.
3. **Page config:** where `st.set_page_config` is called, if anywhere, and whether other pages call it too.
4. **Shared state and style:**
   - shared sidebar elements;
   - global CSS or theme (`.streamlit/config.toml`);
   - session-state keys that could collide with keys starting `p_`;
   - where static assets such as images are kept.
5. **Dependencies and tests:** how dependencies are declared (`requirements.txt`, `pyproject.toml`, other), and whether there is a test folder or CI.

## Step 2: Integrate

1. **Add the page.** Add `catto_policy_lab.py` as the Module 12 page, following the repo's naming and ordering convention (for example `pages/12_Catto_Policy_Lab.py`). If the app uses `st.navigation`, register it there with the title "Module 12 · Urban Policy Lab".
2. **Retire the old version.** If an older Module 12 policy-lab page or `policy_lab_scenarios.py` exists, remove it, or unregister it from navigation, so there is exactly one Module 12 page. List what you removed.
3. **Add the photographs.**
   - Put `reigart_archive/` where the repo keeps static assets. If there is no convention, put it next to the page file.
   - The page looks for the folder in two places, both relative to its own file: `Path(__file__).parent / "reigart_archive"` and `Path(__file__).parent.parent / "reigart_archive"`.
   - If you place it anywhere else, update the `ARCHIVE_DIR` line near the top of the page so it resolves correctly locally and on Streamlit Community Cloud.
   - Do not hard-code absolute paths.
4. **Page config.** If the main app or router already calls `st.set_page_config`, and a second call from this page would raise an error or override the app's settings, remove or adapt the page's call to match how the other pages handle it.
5. **Session-state keys.**
   - All of this page's widget keys start with `p_`.
   - Near the top of the page, a loop re-assigns every `p_` key so entries survive switching tabs.
   - If any other page uses keys starting with `p_`, rename this page's prefix to `m12_` everywhere in the file, including that loop and the keys in the test file, so the pages cannot interfere with each other.
6. **Styling.** The page injects a small CSS block (`.banner`, `.rolebox`, `.eq`).
   - Keep it unless it conflicts with the app's global styles.
   - If the app has a shared header or theme helper that other module pages use, use it for the top banner instead, without changing the page's content.
7. **Dependencies.** Merge `streamlit>=1.50` and `plotly>=5.20` into the existing dependency file without downgrading anything already pinned. The page uses `width="stretch"`, which needs a recent Streamlit.
8. **Tests.**
   - Add `tests/test_module12_policy_lab.py`. Update `APP_PATH` in it, or set the `M12_APP_PATH` environment variable, to the page's real path.
   - Add `pytest` as a dev dependency if it is missing.
   - If the repo has CI, make sure these tests run there.

## Do not change (these are deliberate teaching decisions)

- **No text boxes or downloads.**
  - The page has no `st.text_input`, `st.text_area` or `st.download_button`.
  - Every written student answer goes in the paper packet.
  - Do not add any writing, saving, login or upload features.
- **Answer checking stays as is.**
  - Keep the numeric "check my work" inputs, their hints, and the rule that answers are never revealed.
  - Keep the graph toggles, the free-tuition policy switch, and the comparison table that stays hidden behind a toggle.
- **Model numbers.** Keep the model constants exactly:
  - PMB = 100 − 5Q, PMC = 16 + 2Q, SMB = 114 − 5Q, E = 14;
  - Q* = 14, subsidy 14, budget 196;
  - free tuition: Q = 20, cost per student 56, budget 1,120, deadweight loss 126.
- **Page structure.**
  - Keep the four page sections: Start here, B.1 · Qualitative research, B.2 · Quantitative research, C · Share, test and plan.
  - Keep the role selector, which jumps each role to its Activity B page and shows a "Your job here" box.
  - Keep all wording, including the policy brief, "Questions for your brain," the hints and the article citations.
- **Archive photographs.** Do not resize or re-encode them beyond what deployment requires.

## Acceptance checks (run them and report the results)

1. `pytest tests/test_module12_policy_lab.py` passes all 3 tests:
   - every role and page renders, with no text boxes;
   - the answer checks work;
   - the archive photographs load.
2. `streamlit run <main app file>` starts.
3. Module 12 appears in the navigation in the right position.
4. B.1 → "Historical archive · Reigart" shows all three photographs when "All three pages" is selected.
5. Every other module page still loads without errors, with no session-state warnings caused by the new page.

## When you're done, report back

- The files you added, moved, renamed or removed, with paths.
- Any changes you made to `catto_policy_lab.py`, as a short diff summary, and why.
- The test output.
- Anything I need to do before deploying, such as a new secret, a requirement or a Streamlit Cloud setting.

Make the changes on a new branch named `module-12-urban-policy-lab` and open a pull request. Do not merge it.
