"""
Module 12 Urban Policy Lab — The Catto Scholarship (v2, aligned to the Urban Policy Lab activity packet)
Intro to Microeconomics | Prof. Velazquez | Saint Joseph's University

Pages follow the packet:  Start → B.1 Qualitative → B.2 Quantitative (Steps 1–6) → Strand Exchange
→ C · Step 1 Test "free" → C · Steps 2–3 Brief builder.  Pick your role in the sidebar to see your path.

    PMB = 100 − 5Q   ·   PMC = 16 + 2Q   ·   SMB = 114 − 5Q   (E = 14 = $1,400 per student)
    Q = thousands of full-time students per year · P = hundreds of dollars per student per year

Run locally:  streamlit run catto_policy_lab.py
Multipage repo: save as pages/12_Catto_Policy_Lab.py (single file, no other imports needed).
"""

import datetime as dt

import plotly.graph_objects as go
import streamlit as st

# ---------------------------------------------------------------------------
# Instructor settings
# ---------------------------------------------------------------------------
REIGART_URL = ""   # paste the link to the Reigart 1835 archive PDF; if blank, students are sent to Canvas

# ---------------------------------------------------------------------------
# Model (whole-number answers)
# ---------------------------------------------------------------------------
A, B, C, D, E = 100, 5, 16, 2, 14


def pmb(q): return A - B * q
def pmc(q): return C + D * q
def smb(q): return pmb(q) + E


QM, PM = 12, 40          # market
QS, PS = 14, 44          # social optimum
GAP, SUB, DWL, BUDGET = 2, 14, 14, 196
PMB_AT_QS = 30
QF, CITY_F, BUDGET_F, DWL_F = 20, 56, 1120, 126   # free tuition


def usd(model_units):  # model units of P×Q → dollars
    return f"${model_units * 100 * 1000:,.0f}"


RQ = ("How much should the City of Philadelphia allocate to community college subsidies "
      "through the Octavius Catto Scholarship?")
NAVY, TEAL, GOLD, RED, GREEN, CORAL = "#1C2B4A", "#2C6E7F", "#C9922E", "#A4432C", "#1E8F4E", "#D9534F"

# ---------------------------------------------------------------------------
# Roles and navigation
# ---------------------------------------------------------------------------
PAGES = ["Start here", "B.1 · Qualitative research", "B.2 · Quantitative research",
         "Strand Exchange", "C · Step 1 · Test “free”", "C · Steps 2–3 · Brief builder"]
ROLES = {
    "Project Manager": dict(strand="Quantitative", device="Laptop A",
        pages=[0, 2, 3, 4, 5],
        jobs={2: "Owns the math. After Analyst I finishes each step on paper, enter the answers in “Check my work.” You lead Steps 4–5.",
              3: "Laptops closed. Read your strand's results aloud in dollars and students.",
              4: "Lead 1B, the free-tuition math, on paper first. Then check it here.",
              5: "Last 3 minutes: fill in the brief builder with your group and click Download. Share the file."}),
    "Analyst I": dict(strand="Quantitative", device="Paper only",
        pages=[0, 2, 3, 4],
        jobs={2: "Lead every Method 2 (algebra) on paper. You do not need a laptop; the Project Manager checks your answers.",
              3: "Laptops closed. Help the Project Manager report the numbers.",
              4: "Check the Project Manager's free-tuition math on paper."}),
    "Analyst II": dict(strand="Quantitative", device="Laptop B",
        pages=[0, 2, 3, 4],
        jobs={2: "Lead every Method 1 in Desmos, then lead Step 6: draw the graph to scale by hand and check it here. Save a screenshot as Figure 1.",
              3: "Laptops closed.",
              4: "Lead 1D: add free tuition to your Step 6 graph in a second color, then check it here with the policy switch."}),
    "Implementation Specialist": dict(strand="Qualitative", device="Laptop C (shared)",
        pages=[0, 1, 3, 4, 5],
        jobs={1: "Lead the timeline (add 2 events and how each was funded) and the article: choose one of the three, read the abstract and conclusion, and annotate it.",
              3: "Laptops closed. Read your article annotation aloud.",
              4: "Support 1C: does your article give a reason to pay more than the efficient subsidy?",
              5: "Help the Project Manager write the recommendation."}),
    "Legal Specialist": dict(strand="Qualitative", device="Laptop C",
        pages=[0, 1, 3, 4],
        jobs={1: "Lead the Historical Archive: open the Reigart document, transcribe and translate a page-4 sentence, and answer the Reigart question.",
              3: "Laptops closed. Read the Reigart summary and your “can tax-funded education be free?” answer aloud.",
              4: "Lead 1C: who pays for free tuition, and when? Use Reigart."}),
}

st.set_page_config(page_title="Module 12 · Urban Policy Lab", page_icon="🎓", layout="wide")
st.markdown(f"""<style>
.banner {{background:{NAVY};color:white;padding:14px 18px;border-radius:6px;margin-bottom:10px}}
.banner h2 {{margin:0;font-size:1.35rem}} .banner p {{margin:3px 0 0 0;opacity:.9}}
.rolebox {{border-left:6px solid {GOLD};background:#FBF3E4;padding:10px 14px;border-radius:4px;margin:6px 0 12px 0}}
.eq {{font-family:'Courier New',monospace;font-size:1.05rem;background:#F5F0E8;padding:10px 14px;border-radius:4px}}
</style>""", unsafe_allow_html=True)

# keep entries alive when switching pages (widgets whose keys start with p_)
for _k in list(st.session_state.keys()):
    if _k.startswith("p_"):
        st.session_state[_k] = st.session_state[_k]

with st.sidebar:
    st.markdown("### Your group")
    st.text_input("Group name / number", key="p_group")
    role = st.selectbox("My role", list(ROLES), index=None, placeholder="Choose your role", key="p_role")
    st.session_state.setdefault("p_only", True)
    only_mine = st.toggle("Show only my pages", key="p_only", disabled=not role)
    options = [PAGES[i] for i in ROLES[role]["pages"]] if (role and only_mine) else PAGES
    marked = {p: (("★ " if role and PAGES.index(p) in ROLES[role]["pages"] else "  ") + p) for p in options}
    page = st.radio("Go to", options, format_func=lambda p: marked[p], key="p_page")
    if role:
        r = ROLES[role]
        st.markdown(f"**{role}** · {r['strand']} strand · **{r['device']}**")
        st.caption("★ = a page where you have a job.")
    st.divider()
    st.caption(RQ)
    st.caption("Simplified, illustrative equations chosen for whole-number answers.")


def role_box(page_idx, default=""):
    if not role:
        st.info("Choose your role in the sidebar to see what you do on this page.")
        return
    job = ROLES[role]["jobs"].get(page_idx)
    if job:
        st.markdown(f"<div class='rolebox'><b>Your job here ({role}, {ROLES[role]['device']}):</b> {job}</div>",
                    unsafe_allow_html=True)
    else:
        st.markdown(f"<div class='rolebox'><b>{role}:</b> no job on this page. {default}</div>", unsafe_allow_html=True)


def check(label, key, answer, hint, unit=""):
    v = st.number_input(label, value=None, step=1.0, key=key)
    if v is None:
        return None
    if abs(v - answer) < 1e-6:
        st.success(f"✓ {label}" + (f" ({unit})" if unit else ""))
        return True
    st.error(f"Not yet. Hint: {hint}")
    return False


def figure(show_points=False, show_dwl=False, show_sub=False, free=False, title=""):
    qs_ = [i / 10 for i in range(0, 221)]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=qs_, y=[pmb(q) for q in qs_], name="PMB = 100 − 5Q", line=dict(color=NAVY, width=3)))
    fig.add_trace(go.Scatter(x=qs_, y=[pmc(q) for q in qs_], name="PMC = 16 + 2Q", line=dict(color=TEAL, width=3)))
    fig.add_trace(go.Scatter(x=qs_, y=[smb(q) for q in qs_], name="SMB = 114 − 5Q", line=dict(color=GOLD, width=3, dash="dash")))
    if show_dwl:
        fig.add_trace(go.Scatter(x=[QM, QS, QM, QM], y=[pmc(QM), PS, smb(QM), pmc(QM)], fill="toself",
                                 fillcolor="rgba(164,67,44,0.28)", line=dict(color=RED, width=1), name="Deadweight loss (market)"))
    if show_sub:
        fig.add_trace(go.Scatter(x=[QS, QS], y=[PMB_AT_QS, PS], mode="lines+markers+text", line=dict(color=GREEN, width=4),
                                 text=["", "  subsidy = 14 = E"], textposition="middle right", name="Subsidy at Qs"))
    if show_points:
        fig.add_trace(go.Scatter(x=[QM], y=[PM], mode="markers+text", marker=dict(size=11, color=NAVY),
                                 text=["  (Qm, Pm)"], textposition="middle right", name="Market"))
        fig.add_trace(go.Scatter(x=[QS], y=[PS], mode="markers+text", marker=dict(size=11, color=GOLD, symbol="diamond"),
                                 text=["  (Qs, Ps)"], textposition="top left", name="Social optimum"))
    if free:
        fig.add_vline(x=QF, line=dict(color=RED, dash="dot"), annotation_text="Free tuition: PMB = 0")
        fig.add_trace(go.Scatter(x=[QS, QF, QF, QS], y=[PS, pmc(QF), smb(QF), PS], fill="toself",
                                 fillcolor="rgba(201,146,46,0.35)", line=dict(color=GOLD, width=1),
                                 name="New deadweight loss (over-provision)"))
        fig.add_trace(go.Scatter(x=[QF, QF], y=[0, CITY_F], mode="lines", line=dict(color=RED, width=4),
                                 name="City pays the full cost at Q = 20"))
    fig.update_layout(title=title, height=460, margin=dict(l=10, r=10, t=50, b=10), plot_bgcolor="white",
                      xaxis_title="Q (thousands of students per year)", yaxis_title="P (hundreds of $ per student)",
                      legend=dict(orientation="h", y=-0.25))
    fig.update_xaxes(range=[0, 22], dtick=2, gridcolor="#eee")
    fig.update_yaxes(range=[-5, 120], dtick=10, gridcolor="#eee")
    return fig


st.markdown(f"<div class='banner'><h2>Module 12 Urban Policy Lab · The Catto Scholarship</h2><p>{RQ}</p></div>",
            unsafe_allow_html=True)
st.subheader(page)

# ===================================================================== START
if page == PAGES[0]:
    role_box(0, "Read the plan below, then go to your first ★ page.")
    st.markdown("**Before you open anything:** Activity A (the concept sketch) is done with **all laptops closed**. "
                "Open the app only when the strands split.")
    st.text_area("Our hypothesis (written at the end of the lecture day)", key="p_hyp", height=80)
    st.markdown("#### Who does what, and where")
    st.table({
        "Role": list(ROLES),
        "Strand": [r["strand"] for r in ROLES.values()],
        "Device": [r["device"] for r in ROLES.values()],
        "Your pages": [", ".join(PAGES[i].split(" · ")[0] for i in r["pages"] if i) for r in ROLES.values()],
    })
    st.markdown("#### Lab day (75 minutes)")
    st.table({
        "Minutes": ["0–10", "10–45", "45–55", "55–75"],
        "Activity": ["Launch and Activity A concept sketch (laptops closed)",
                     "Strands split: B.1 Qualitative (Laptop C) · B.2 Quantitative (Laptops A and B)",
                     "Strand Exchange (laptops closed)",
                     "Activity C: Step 1 test “free” · Step 2 brainstorm · Step 3 assign headings and download"],
    })
    st.caption("No more than three laptops open per group. Paper first, screen second: every answer goes in your packet before you check it here.")

# ===================================================================== B.1
elif page == PAGES[1]:
    role_box(1, "This page is for the qualitative strand (Implementation Specialist and Legal Specialist).")
    t1, t2, t3 = st.tabs(["Policy timeline", "Historical archive · Reigart", "Articles"])
    with t1:
        st.markdown("Five anchor events are given. **In your packet**, write how each was funded or who paid, then add **two events of your own** with their funding source.")
        st.table({
            "Year": ["1834", "1835", "1874", "2021", "2023"],
            "Anchor event": ["Free School Act: a general system of common schools",
                             "Reigart's dissent; the effort to repeal the Act fails",
                             "Pennsylvania Constitution requires a “thorough and efficient” system of public schools",
                             "Philadelphia launches the Octavius Catto Scholarship at CCP",
                             "Commonwealth Court (William Penn School District) rules the state's school funding system unconstitutional"],
            "Ask": ["Who paid: local or state taxes?", "What did Reigart fear about how schools were paid for?",
                    "Whose duty is it to fund schools?", "Last-dollar: who pays first, who pays last?",
                    "Who bears unequal funding?"],
        })
        st.caption("Ideas for your two events: CCP's founding (1964–65), Danson v. Casey (1979), the 2016 Basic Education Funding formula, or the 2023–24 state budget.")
    with t2:
        if REIGART_URL:
            st.link_button("Open the Reigart 1835 document", REIGART_URL)
        else:
            st.warning("Open the Reigart 1835 archive document from the link on Canvas.")
        st.markdown("""**Reading guide (Legal Specialist leads; about 18 minutes)**
1. Record the document's name, year, author and publisher from the title page.
2. Identify the related Pennsylvania law (hint: the 1834 common-schools act).
3. Go to **page 4**. Copy one sentence word for word, then rewrite it in plain English.
4. Skim for these ideas: taxes, debt, interest, and an endowment. What does Reigart propose instead of borrowing?
5. Answer the packet question: *can education funded by taxes truly be considered free?*""")
        st.info("Keep this tab open: you will use Reigart again in Activity C, Step 1C.")
    with t3:
        st.markdown("Choose **two** to list in your packet and **annotate one**. Read the abstract, introduction and conclusion only.")
        arts = {
            "Moretti (2004): how big is the external benefit?": (
                "Moretti, E. (2004). Estimating the social return to higher education: Evidence from longitudinal and repeated cross-sectional data. *Journal of Econometrics, 121*(1–2), 175–212.",
                "https://doi.org/10.1016/j.jeconom.2003.10.015",
                "Compares wages of similar workers in cities with more or fewer college graduates to measure spillovers from college education.",
                "Does this support an external benefit E > 0? How certain is its size?"),
            "Dynarski (2003): does aid raise enrollment?": (
                "Dynarski, S. M. (2003). Does aid matter? Measuring the effect of student aid on college attendance and completion. *American Economic Review, 93*(1), 279–288.",
                "https://doi.org/10.1257/000282803321455287",
                "Uses the end of a federal grant program to test whether student aid changes who goes to college and how long they stay.",
                "Do subsidies move students at the margin, or mostly pay those who would enroll anyway?"),
            "Bettinger et al. (2012): do non-price barriers matter?": (
                "Bettinger, E. P., Long, B. T., Oreopoulos, P., & Sanbonmatsu, L. (2012). The role of application assistance and information in college decisions: Results from the H&R Block FAFSA experiment. *Quarterly Journal of Economics, 127*(3), 1205–1242.",
                "https://doi.org/10.1093/qje/qjs017",
                "A randomized experiment that helped low-income families complete the financial-aid form (FAFSA) and compared them with families who received information only.",
                "Is price the only barrier? What does that mean for “free” tuition?"),
        }
        pick = st.radio("Our annotated article", list(arts), index=None, key="p_article")
        for name, (cite, url, what, ask) in arts.items():
            with st.expander(name, expanded=(name == pick)):
                st.markdown(cite)
                st.markdown(f"**What it studies:** {what}")
                st.markdown(f"**Read for:** {ask}")
                st.link_button("Open (sign in through the SJU library if asked)", url)
    st.text_area("Bring to the Strand Exchange: what do Reigart and your article say about who pays for “free” education? (3 sentences)",
                 key="p_qual_bring", height=100)

# ===================================================================== B.2
elif page == PAGES[2]:
    role_box(2, "This page is for the quantitative strand (Project Manager, Analyst I, Analyst II).")
    st.markdown("<div class='eq'>Equation A · PMB = 100 − 5Q &nbsp;&nbsp; Equation B · PMC = 16 + 2Q &nbsp;&nbsp; Equation C · SMB = 114 − 5Q</div>",
                unsafe_allow_html=True)
    st.caption("Q = thousands of full-time students per year · P = hundreds of dollars per student per year · E = 14 ($1,400 per student)")
    s12, s3, s4, s5, s6 = st.tabs(["Steps 1–2 · Market", "Step 3 · Social optimum", "Step 4 · Under-provision",
                                    "Step 5 · Subsidy, DWL, budget", "Step 6 · Graph to scale"])
    with s12:
        st.markdown("**Method 1 (Analyst II, Laptop B):** at desmos.com/calculator type `y = 100 - 5x` and `y = 16 + 2x`; click the intersection.  \n"
                    "**Method 2 (Analyst I, paper):** solve 100 − 5Q = 16 + 2Q, then Pm = PMB(Qm).")
        c1, c2 = st.columns(2)
        with c1: check("Qm (thousand students)", "p_qm", QM, "collect Q terms: 84 = 7Q.")
        with c2: check("Pm (hundreds of $)", "p_pm", PM, "plug Qm into PMB = 100 − 5Q.")
    with s3:
        st.markdown("**Method 1:** add `y = 114 - 5x` in Desmos.  **Method 2:** solve 114 − 5Q = 16 + 2Q, then Ps = PMC(Qs).")
        c1, c2 = st.columns(2)
        with c1: check("Qs (thousand students)", "p_qs", QS, "98 = 7Q.")
        with c2: check("Ps (hundreds of $)", "p_ps", PS, "plug Qs into PMC = 16 + 2Q.")
    with s4:
        check("Under-provision = Qs − Qm", "p_gap", GAP, "subtract the market quantity from the social optimum.")
        st.caption("This is the BASE of the deadweight-loss triangle.")
    with s5:
        c1, c2 = st.columns(2)
        with c1:
            check("Private market price at Qs, PMB(Qs)", "p_pmbqs", PMB_AT_QS, "100 − 5 × 14.")
            check("Per-unit subsidy = Ps − PMB(Qs)", "p_sub", SUB, "it should equal the external benefit E.")
            check("Height of the triangle (SMB − PMB)", "p_h", E, "the vertical gap between SMB and PMB is the same at every Q.")
        with c2:
            check("Deadweight loss = ½ × base × height", "p_dwl", DWL, "the base is the under-provision; don't use the subsidy as the base.")
            check("Budget = subsidy × Qs (model units)", "p_bud", BUDGET, "multiply the subsidy by Qs, not Qm, and don't halve it.")
        st.markdown(f"**Convert at the end:** × $100 × 1,000 students. Results to bring to the Exchange: "
                    "check each one above first.")
        if all(st.session_state.get(k) is not None and abs(st.session_state[k] - v) < 1e-6
               for k, v in [("p_sub", SUB), ("p_dwl", DWL), ("p_bud", BUDGET)]):
            st.success(f"In dollars: subsidy $1,400 per student · deadweight loss {usd(DWL)} per year · budget {usd(BUDGET)} per year.")
    with s6:
        st.markdown("**Analyst II:** draw the graph to scale in the packet first. Then turn on each layer to check, and save a screenshot (camera icon) as **Figure 1**.")
        c1, c2, c3 = st.columns(3)
        pts = c1.toggle("Show equilibrium points", key="p_g_pts")
        dwl = c2.toggle("Show deadweight loss", key="p_g_dwl")
        sub = c3.toggle("Show subsidy bracket", key="p_g_sub")
        st.plotly_chart(figure(pts, dwl, sub, title="Figure 1 · Higher education in Philadelphia"), width="stretch")

# ===================================================================== EXCHANGE
elif page == PAGES[3]:
    role_box(3)
    st.warning("**Laptops closed.** The Strand Exchange happens from your packets.")
    st.markdown("""1. **Project Manager** reads the quantitative results aloud: Qm, Qs, deadweight loss, subsidy and budget, **in dollars**.
2. **Legal Specialist** reads the Reigart summary and the “can tax-funded education be free?” answer.
3. **Implementation Specialist** reads the article annotation.
4. **Everyone** writes a 3–4 sentence summary of the *other* strand's findings and one question in their packet.
5. The Project Manager confirms everyone has written before Activity C begins.""")

# ===================================================================== C STEP 1
elif page == PAGES[4]:
    role_box(4)
    st.markdown("Step 1 is the first step of your policy brief. It tests a popular idea, **that free tuition is the same as the efficient subsidy**, using both strands' Activity B work.")
    st.radio("1A · Prediction (write it in your packet first): is free tuition the same policy as the Pigouvian subsidy?",
             ["Yes", "No"], index=None, key="p_pred", horizontal=True)
    st.markdown("#### 1B · The cost of “free” (Project Manager leads, on paper first)")
    st.caption("Students pay $0, so set PMB = 0 and solve for Q. The City pays CCP's full cost, PMC at that Q.")
    c1, c2 = st.columns(2)
    with c1:
        check("Enrollment under free tuition, Q", "p_fq", QF, "100 − 5Q = 0.")
        check("City pays per student, PMC(Q)", "p_fc", CITY_F, "16 + 2 × 20.")
    with c2:
        check("City budget (model units)", "p_fb", BUDGET_F, "payment per student × Q.")
        check("New deadweight loss = ½ × (Q − Qs) × (PMC − SMB at that Q)", "p_fd", DWL_F, "base 20 − 14; height 56 − 14.")
    st.markdown("#### 1D · Add free tuition to your Step 6 graph (Analyst II, Laptop B)")
    pol = st.radio("Policy", ["Efficient subsidy ($1,400)", "Free tuition (students pay $0)"], key="p_pol", horizontal=True)
    free = pol.startswith("Free")
    st.plotly_chart(figure(True, not free, True, free=free, title="Efficient subsidy vs. free tuition"), width="stretch")
    if st.toggle("Show the comparison table (after 1B is done by hand)", key="p_show_tbl"):
        st.table({
            "Policy": ["Pigouvian subsidy", "Free tuition"],
            "Enrollment": ["14,000", "20,000"],
            "Students pay": ["$3,000", "$0"],
            "City pays per student": ["$1,400", "$5,600"],
            "City budget / yr": [usd(BUDGET), usd(BUDGET_F)],
            "Deadweight loss / yr": ["$0", usd(DWL_F)],
        })
    st.markdown("#### 1C and 1E · Write in your packet")
    st.markdown("- **1C (Legal Specialist):** using Reigart, where does the money for free tuition come from, who pays it, and when?  \n"
                "- **1C (Implementation Specialist):** does your article give a reason to pay more than the efficient subsidy?  \n"
                "- **1E (everyone):** was your prediction right? Use one number from 1B and one idea from Reigart or your article.")

# ===================================================================== C STEPS 2–3
elif page == PAGES[5]:
    role_box(5, "The Project Manager types; everyone else contributes from their packet.")
    st.caption("Fill in what your group wrote in the packet. Nothing is saved after you close the page: download before you leave.")
    c1, c2 = st.columns(2)
    with c1:
        st.text_area("Main findings", key="p_find", height=110)
        st.number_input("Recommended annual allocation ($ millions)", min_value=0.0, step=0.5, value=None, key="p_amt")
        st.text_area("Recommendation: efficient subsidy, free tuition, or in between, and why (use Step 1)", key="p_rec", height=110)
    with c2:
        st.text_area("1E reflection: what the numbers and the history tell us together", key="p_refl", height=110)
        st.text_area("Evidence: one number, Reigart, one article", key="p_evid", height=110)
    st.markdown("#### Step 3 · Writing assignments")
    w = st.columns(4)
    heads = ["1 · The problem", "2 · What we measured (+ Figure 1)", "3 · Recommendation (opens with Step 1)", "4 · Limits and history (Reigart)"]
    defaults = ["Implementation Specialist", "Analyst I and Analyst II", "Project Manager and Implementation Specialist", "Legal Specialist"]
    for i, h in enumerate(heads):
        w[i].text_input(f"{h} · {defaults[i]}", key=f"p_w{i}", placeholder="Writer's name")
    g = st.session_state
    amt = g.get("p_amt")
    md = f"""# Catto Policy Brief · planning notes
**Group:** {g.get('p_group', '')}  ·  **Date:** {dt.date.today():%B %d, %Y}

**Research question:** {RQ}

**Hypothesis:** {g.get('p_hyp', '')}

## What we measured (Activity B.2)
- Market: 12,000 students at $4,000; social optimum: 14,000 students
- Under-provision 2,000 students; deadweight loss {usd(DWL)} per year
- Efficient subsidy $1,400 per student (students pay $3,000; CCP receives $4,400); budget {usd(BUDGET)} per year

## Step 1 · Test “free”
- Prediction: {g.get('p_pred') or '—'}
- Free tuition: 20,000 students; City pays $5,600 each; budget {usd(BUDGET_F)} per year; new deadweight loss {usd(DWL_F)} per year
- Reflection: {g.get('p_refl', '')}

## History and evidence (Activity B.1)
- Exchange notes: {g.get('p_qual_bring', '')}
- Article: {g.get('p_article') or '—'}
- Evidence: {g.get('p_evid', '')}

## Findings and recommendation
- Main findings: {g.get('p_find', '')}
- Recommended allocation: {f'${amt:,.1f} million per year' if amt is not None else '—'}
- Why: {g.get('p_rec', '')}

## Writing assignments
""" + "\n".join(f"- {h}: {g.get(f'p_w{i}', '') or defaults[i]}" for i, h in enumerate(heads))
    with st.expander("Preview"):
        st.markdown(md)
    st.download_button("Download results", md, file_name=f"catto_brief_plan_{(g.get('p_group') or 'group').replace(' ', '_')}.md",
                       mime="text/markdown", key="dl")
