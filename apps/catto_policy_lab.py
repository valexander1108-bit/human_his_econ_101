"""
Module 12 Urban Policy Lab — The Catto Scholarship (v2, aligned to the Urban Policy Lab activity packet)
Intro to Microeconomics | Prof. Velazquez | Saint Joseph's University

Pages follow the packet: Start → B.1 Qualitative → B.2 Quantitative (Steps 1–6) → C · Share, test and plan.
The B.1 archive tab shows photographs of Reigart's 1835 report from the reigart_archive/ folder.
Activity A is done with laptops closed. In Activity B every student uses their own laptop and picks their role.

    PMB = 100 − 5Q   ·   PMC = 16 + 2Q   ·   SMB = 114 − 5Q   (E = 14 = $1,400 per student)
    Q = thousands of full-time students per year · P = hundreds of dollars per student per year

The course router opens this lab under Economic Models in Module 12.
"""

from pathlib import Path

import plotly.graph_objects as go
import streamlit as st

# ---------------------------------------------------------------------------
# Instructor settings
# ---------------------------------------------------------------------------
CATTO_URL = "https://www.ccp.edu/admission-aid/paying-college/scholarships/octavius-catto-scholarship"
DESMOS_URL = "https://www.desmos.com/calculator"
PACKET_PAGE = "?view=syllabus&open_module=12"
REIGART_URL = ""   # optional: a link to a full scan of the Reigart 1835 report

# Archive photographs (American Philosophical Society). Keep the reigart_archive/ folder next to this file.
ARCHIVE_DIR = Path(__file__).resolve().with_name("reigart_archive")
ARCHIVE = [("Title page", "reigart_1835_title_page.jpg"), ("Page 4", "reigart_1835_page_4.jpg"), ("Page 5", "reigart_1835_page_5.jpg")]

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
PAGES = ["Start here", "B.1 · Qualitative research", "B.2 · Quantitative research", "C · Share, test and plan"]
ROLES = {
    "Project Manager": dict(strand="Quantitative", page=2,
        jobs={2: "Owns the math. Solve each step on paper with your strand, check it here, and record it in your packet. You lead Steps 4–5.",
              3: "Run Activity C and keep time. Step 2: lead the free-tuition math. Step 3: lead the game plan in the packet, using the checklist here."}),
    "Analyst I": dict(strand="Quantitative", page=2,
        jobs={2: "Lead every Method 2 (algebra). Do the algebra on paper before you check it here.",
              3: "Step 1: help report the numbers. Step 2: check the free-tuition math on paper."}),
    "Analyst II": dict(strand="Quantitative", page=2,
        jobs={2: "Lead every Method 1 in Desmos, then Step 6: draw the graph to scale by hand, check it here, and save a screenshot as Figure 1.",
              3: "Step 1: explain Figure 1. Step 2: open this page to check the math and show free tuition on the graph."}),
    "Implementation Specialist": dict(strand="Qualitative", page=1,
        jobs={1: "Lead the timeline (funding for each anchor, plus 2 events of your own) and the article: choose one of the three, read the abstract and conclusion, and annotate it in your packet.",
              3: "Step 1: report the timeline pattern and your article's finding. Step 3: help write the recommendation."}),
    "Legal Specialist": dict(strand="Qualitative", page=1,
        jobs={1: "Lead the Historical Archive: open the Reigart document, copy and translate a page-4 sentence, and answer the Reigart question in your packet.",
              3: "Step 1: report Reigart's argument. Step 2: lead “who pays?” for free tuition, using Reigart."}),
}


def role_box(role, page_idx, default=""):
    if not role:
        st.info("Choose your role in the sidebar to see what you do on this page.")
        return
    job = ROLES[role]["jobs"].get(page_idx)
    if job:
        st.markdown(f"<div class='catto-lab-rolebox'><b>Your job here ({role}):</b> {job}</div>",
                    unsafe_allow_html=True)
    else:
        st.markdown(f"<div class='catto-lab-rolebox'><b>{role}:</b> no job on this page. {default}</div>", unsafe_allow_html=True)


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
        fig.add_trace(go.Scatter(x=[QM], y=[PM], mode="markers+text",
                                 marker=dict(size=14, color=NAVY, line=dict(color="white", width=1)),
                                 text=["a · (Qm, Pm)"], textposition="bottom left", name="Market equilibrium"))
        fig.add_trace(go.Scatter(x=[QS], y=[PS], mode="markers+text",
                                 marker=dict(size=14, color=GOLD, symbol="diamond", line=dict(color="white", width=1)),
                                 text=["b · (Qs, Ps)"], textposition="top right", name="Social optimum"))
    if free:
        fig.add_vline(x=QF, line=dict(color=RED, dash="dot"), annotation_text="Free tuition: PMB = 0")
        fig.add_trace(go.Scatter(x=[QS, QF, QF, QS], y=[PS, pmc(QF), smb(QF), PS], fill="toself",
                                 fillcolor="rgba(201,146,46,0.35)", line=dict(color=GOLD, width=1),
                                 name="New deadweight loss (over-provision)"))
        fig.add_trace(go.Scatter(x=[QF, QF], y=[0, CITY_F], mode="lines", line=dict(color=RED, width=4),
                                 name="City pays the full cost at Q = 20"))
    fig.update_layout(title=title, height=510, margin=dict(l=55, r=24, t=54, b=96),
                      plot_bgcolor="white", paper_bgcolor="white", font=dict(color=NAVY, size=14),
                      xaxis_title="Enrollment Q (thousands of students per year)",
                      yaxis_title="Benefit or cost P (hundreds of dollars per student)",
                      legend=dict(orientation="h", y=-0.20, yanchor="top"))
    fig.update_xaxes(range=[0, 22], dtick=2, gridcolor="#eee", automargin=True, title_standoff=12)
    fig.update_yaxes(range=[-5, 120], dtick=10, gridcolor="#eee", automargin=True, title_standoff=12)
    return fig


def app():
    # keep entries alive when switching pages (widgets whose keys start with p_)
    for _k in list(st.session_state.keys()):
        if _k.startswith("p_"):
            st.session_state[_k] = st.session_state[_k]

    with st.sidebar:
        st.markdown("### Your role")
        def _go_to_my_page():
            r_ = st.session_state.get("p_role")
            if r_:
                st.session_state["p_page"] = PAGES[ROLES[r_]["page"]]
        role = st.selectbox("My role", list(ROLES), index=None, placeholder="Choose your role", key="p_role",
                            on_change=_go_to_my_page)
        page = st.radio("Go to", PAGES, key="p_page")
        if role:
            r = ROLES[role]
            st.success(f"**{role}** · {r['strand']} strand  \nActivity B → **{PAGES[r['page']]}**  \nActivity C → **{PAGES[3]}**")
        st.divider()
        st.caption(RQ)
        st.caption("Simplified, illustrative equations chosen for whole-number answers.")

    with st.container(key="catto_lab_content"):
        st.markdown(f"""<style>
.st-key-catto_lab_content {{max-width:1100px;margin-inline:auto;padding-bottom:2rem}}
.st-key-catto_lab_content p, .st-key-catto_lab_content li {{font-size:1.05rem;line-height:1.65}}
.st-key-catto_lab_content li {{margin-bottom:.35rem}}
.st-key-catto_lab_content h4 {{margin-top:1.6rem;margin-bottom:.4rem}}
.st-key-catto_lab_content [data-testid="stTabs"] button p {{font-size:1rem;font-weight:600}}
.st-key-catto_lab_content [data-testid="stTabs"] [data-baseweb="tab-panel"] {{padding-top:1rem}}
.st-key-catto_lab_content [data-testid="stTable"] table {{font-size:.98rem}}
.st-key-catto_lab_content [data-testid="stTable"] td, .st-key-catto_lab_content [data-testid="stTable"] th
    {{padding:.55rem .75rem;vertical-align:top;line-height:1.5}}
.st-key-catto_lab_content [data-testid="stNumberInput"] {{margin-bottom:.35rem}}
.catto-lab-banner {{background:{NAVY};color:white;padding:18px 22px;border-radius:8px;margin-bottom:18px}}
.catto-lab-banner h2 {{margin:0;font-size:1.45rem;color:white}}
.catto-lab-banner p {{margin:6px 0 0 0;opacity:.92}}
.catto-lab-rolebox {{border-left:6px solid {GOLD};background:#FBF3E4;color:#1C2B4A;
    padding:12px 16px;border-radius:6px;margin:8px 0 20px;line-height:1.6}}
.catto-lab-eq {{font-family:'Courier New',monospace;font-size:1.1rem;background:#F5F0E8;color:#1C2B4A;
    padding:12px 16px;border-radius:6px;margin:6px 0 10px;line-height:1.8}}
</style>""", unsafe_allow_html=True)
        render_lab(role, page)


def render_lab(role, page):
    st.markdown(f"<div class='catto-lab-banner'><h2>Module 12 Urban Policy Lab · The Catto Scholarship</h2><p>{RQ}</p></div>",
                unsafe_allow_html=True)
    st.subheader(page)

    # ===================================================================== START
    if page == PAGES[0]:
        role_box(role, 0, "Choose your role in the sidebar, then go to your Activity B page.")
        st.markdown("#### 🏦 The policy brief")
        with st.container(border=True):
            st.markdown("""The Philadelphia city government is evaluating education trends following the Covid-19 pandemic, noting:
- Many Philadelphia high school seniors are not pursuing a college education (*low matriculation and attendance*).
- Those attending college often start but do not complete a degree (*low degree completion*).

As a result, the city is considering tuition subsidies at the **Community College of Philadelphia**, and it has contracted your
Policy Research Group to support its decision. Your hypothesis is already in your packet from the lecture day.""")
            st.link_button("Read about the Octavius Catto Scholarship", CATTO_URL)
        st.markdown(f"[Get the student packet from the Module 12 syllabus]({PACKET_PAGE})")
        st.markdown("#### 💼 What is the division of labor?")
        st.markdown("Each person in your group has strengths and weaknesses. It is not realistic for everyone to complete the same activities "
                    "and reach the same depth of understanding. You are all capable of understanding math expressions; you have simply had different "
                    "exposure to quantitative reasoning. **Do your best and focus on growing these critical thinking and quantitative skills. They are not fixed!** "
                    "Each student should understand the whole project, even if they specialize.")
        st.markdown("**How the lab runs:** Activity A is done with **laptops closed**. For Activity B, everyone opens this app on their own laptop, "
                    "chooses their role, and completes their strand's page, **recording every answer in the packet**. "
                    "For Activity C, everyone comes back together.")
        st.markdown("#### Where to go in Activity B")
        st.table({
            "Role": list(ROLES),
            "Strand": [r["strand"] for r in ROLES.values()],
            "Activity B page": [PAGES[r["page"]] for r in ROLES.values()],
        })
        st.markdown("#### Lab day (75 minutes)")
        st.table({
            "Minutes": ["0–10", "10–45", "45–75"],
            "Activity": ["Activity A: concept sketch (laptops closed)",
                         "Activity B on this app, by role (every laptop open; paper first, then check)",
                         "Activity C: share Activity B · free tuition vs. the subsidy · brief game plan"],
        })
        st.caption("The app only checks answers and draws graphs. It has no places to type or save writing: every answer goes in your packet.")

    # ===================================================================== B.1
    elif page == PAGES[1]:
        role_box(role, 1, "This page is for the qualitative strand (Implementation Specialist and Legal Specialist).")
        t1, t2, t3 = st.tabs(["Policy timeline", "Historical archive · Reigart", "Articles"])
        with t1:
            st.markdown("#### 🕰️ Build an historical timeline of school policy")
            st.markdown("Five anchor events are given. **In your packet**, write how each was funded or who paid, then add **two events of your own** with their funding source.")
            st.info("🧠 **Questions for your brain:** When was legislation for free public schools passed in Pennsylvania? Who passed it, and why?")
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
            st.markdown("#### 🏦 Take a trip to the archive")
            st.markdown("**Isn't the archive for historians?** Ever wonder how economists know what worked in the past, or how they make sense of "
                        "decisions made decades or even centuries ago? That's where archival research comes in. By digging into old records like tax "
                        "reports, legislative documents and personal letters, economists uncover the real-world choices people made and the systems they "
                        "lived in. It's not just about dusty documents: it's about using real records to learn how economies really work, from the ground up.")
            st.markdown("Below are photographs of an 1835 report retrieved from the **American Philosophical Society** in Old City Philadelphia. "
                        "While it is written in English, it is nearly 200 years old: your task as researchers is to **read, transcribe and “translate”** "
                        "the document's original language into accessible English for today's readers. Click any page to enlarge it.")
            st.info("🧠 **Questions for your brain:** When was this artifact written? Who wrote it, and what was their role in society? "
                    "What were the potential long-run effects of the policy being discussed?")
            missing = [f for _, f in ARCHIVE if not (ARCHIVE_DIR / f).exists()]
            if missing:
                st.warning("The archive photographs are not installed. Ask your instructor, or use the copy on Canvas.")
            else:
                pick_page = st.radio("Show", [lab for lab, _ in ARCHIVE] + ["All three pages"], horizontal=True, key="p_arch")
                shown = ARCHIVE if pick_page == "All three pages" else [x for x in ARCHIVE if x[0] == pick_page]
                cols = st.columns(len(shown))
                for col, (lab, f) in zip(cols, shown):
                    col.image(str(ARCHIVE_DIR / f), caption=f"Reigart (1835), {lab.lower()}", width="stretch")
            if REIGART_URL:
                st.link_button("Open the full report", REIGART_URL)
            st.markdown("""**Reading guide (Legal Specialist leads; about 18 minutes). Write every answer in your packet.**
1. **Title page:** record the document's name, year, author and publisher.
2. **Related legislation:** what Pennsylvania act is this report responding to? (Look for the act of 1st April, 1834, on page 4.)
3. **Page 4:** transcribe one sentence word for word, then “translate” it into accessible English.
4. **Pages 4–5:** skim for the words *debt*, *loan*, *interest*, *taxation* and *school fund*. How did Reigart want schools to be paid for instead?
5. **Answer the packet question:** can education funded by taxes truly be considered free?""")
            st.markdown("✋🏽 **Hint:** Reigart is not against public schools. Look for the sentence where he says he \"is not, and never has been, opposed to a general and enlarged system of education.\" What is he opposed to?")
            st.info("You will use Reigart again in Activity C, Step 2.")
        with t3:
            st.markdown("#### 📄 Read a scholarly article")
            st.markdown("These three peer-reviewed articles have already been selected for you, so there is no database search today. "
                        "Choose **two** to list in your packet and **annotate one**. Read the abstract, introduction and conclusion only.")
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
        st.caption("Write your “Bring to Activity C” sentences in your packet: what do Reigart and your article say about who pays for “free” education?")

    # ===================================================================== B.2
    elif page == PAGES[2]:
        role_box(role, 2, "This page is for the quantitative strand (Project Manager, Analyst I, Analyst II).")
        st.link_button("Open Desmos Graphing Calculator", DESMOS_URL)
        e1, e2, e3 = st.columns(3)
        e1.markdown("<div class='catto-lab-eq'><b>Equation A · PMB</b><br>100 − 5Q</div>", unsafe_allow_html=True)
        e2.markdown("<div class='catto-lab-eq'><b>Equation B · PMC</b><br>16 + 2Q</div>", unsafe_allow_html=True)
        e3.markdown("<div class='catto-lab-eq'><b>Equation C · SMB</b><br>114 − 5Q</div>", unsafe_allow_html=True)
        st.caption("Q = thousands of full-time students per year · P = hundreds of dollars per student per year · E = 14 ($1,400 per student)")
        st.markdown("✋🏽 **Hint:** Researchers have already compiled data and identified the equations that represent this market. They have been "
                    "simplified to linear equations to support your understanding. Solve on paper first, then check here.")
        s12, s3, s4, s5, s6 = st.tabs(["Steps 1–2 · Market", "Step 3 · Social optimum", "Step 4 · Under-provision",
                                        "Step 5 · Subsidy, DWL, budget", "Step 6 · Graph to scale"])
        with s12:
            st.markdown("Market equilibrium without the externality is where **PMB = PMC**.\n\n"
                        f"**Method 1 · Graph in Desmos (Analyst II):** at [desmos.com/calculator]({DESMOS_URL}), "
                        "type `y = 100 - 5x` and `y = 16 + 2x`. Label your axes (wrench icon) and **color-code** your lines; click the intersection.\n\n"
                        "**Method 2 · Compute with algebra (Analyst I):** set Equation A equal to Equation B and solve 100 − 5Q = 16 + 2Q, then Pm = PMB(Qm).\n\n"
                        "📸 Be sure to take a screenshot to include in your policy brief.")
            c1, c2 = st.columns(2)
            with c1: check("Qm (thousand students)", "p_qm", QM, "collect Q terms: 84 = 7Q.")
            with c2: check("Pm (hundreds of $)", "p_pm", PM, "plug Qm into PMB = 100 − 5Q.")
        with s3:
            st.markdown("The social optimum takes the external benefit into account: it is where **SMB = PMC**. Build off your graph from Steps 1–2.\n\n"
                        "**Method 1:** add `y = 114 - 5x` to your Desmos graph in a new color.  **Method 2:** solve 114 − 5Q = 16 + 2Q, then Ps = PMC(Qs).")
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
            st.markdown("**Convert at the end:** × $100 × 1,000 students. Write the dollar results in the packet's “Bring to Activity C” box.")
            if all(st.session_state.get(k) is not None and abs(st.session_state[k] - v) < 1e-6
                   for k, v in [("p_sub", SUB), ("p_dwl", DWL), ("p_bud", BUDGET)]):
                st.success(f"In dollars: subsidy $1,400 per student · deadweight loss {usd(DWL)} per year · budget {usd(BUDGET)} per year.")
        with s6:
            st.markdown("**Everyone in your strand** draws the graph to scale in the packet first. **Analyst II**: check here layer by layer and save a screenshot (camera icon) as **Figure 1**.")
            c1, c2, c3 = st.columns(3)
            pts = c1.toggle("Show equilibrium points", key="p_g_pts")
            dwl = c2.toggle("Show deadweight loss", key="p_g_dwl")
            sub = c3.toggle("Show subsidy bracket", key="p_g_sub")
            st.plotly_chart(figure(pts, dwl, sub, title="Figure 1 · Higher education in Philadelphia"), width="stretch")

    # ===================================================================== ACTIVITY C
    elif page == PAGES[3]:
        role_box(role, 3)
        c1, c2, c3 = st.tabs(["Step 1 · Share", "Step 2 · Free tuition vs. subsidy", "Step 3 · Game plan"])
        with c1:
            st.warning("**Laptops closed for Step 1.** Share from your packets.")
            st.table({
                "Reports": ["Project Manager", "Analyst II", "Legal Specialist", "Implementation Specialist"],
                "Shares": ["Qm, Qs, deadweight loss, subsidy and budget, in dollars",
                           "Figure 1: what the shaded triangle and the subsidy bracket show",
                           "Reigart: can tax-funded education be free?",
                           "The timeline's funding pattern and the article's main finding"],
            })
            st.caption("While others report, write the key points from the strand that is not yours.")
        with c2:
            st.markdown("**2A · Predict first, with laptops closed:** is free tuition the same policy as the efficient subsidy? Write it in your packet.")
            st.markdown("Analyst II opens this tab **after** the group has done 2B on paper.")
            st.markdown("**2B · Check the free-tuition math.** Students pay $0, so PMB = 0. The City pays CCP's full cost, PMC at that Q.")
            k1, k2 = st.columns(2)
            with k1:
                check("Enrollment under free tuition, Q", "p_fq", QF, "100 − 5Q = 0.")
                check("City pays per student, PMC(Q)", "p_fc", CITY_F, "16 + 2 × 20.")
            with k2:
                check("City budget (model units)", "p_fb", BUDGET_F, "payment per student × Q.")
                check("New deadweight loss = ½ × (Q − Qs) × (PMC − SMB at that Q)", "p_fd", DWL_F, "base 20 − 14; height 56 − 14.")
            st.markdown("**2D · See it on the graph.**")
            pol = st.radio("Policy", ["Efficient subsidy ($1,400)", "Free tuition (students pay $0)"], key="p_pol", horizontal=True)
            free = pol.startswith("Free")
            st.plotly_chart(figure(True, not free, True, free=free, title="Efficient subsidy vs. free tuition"), width="stretch")
            if st.toggle("Show the comparison table (after 2B is done by hand)", key="p_show_tbl"):
                st.table({
                    "Policy": ["Efficient subsidy", "Free tuition"],
                    "Enrollment": ["14,000", "20,000"],
                    "Students pay": ["$3,000", "$0"],
                    "City pays per student": ["$1,400", "$5,600"],
                    "City budget / yr": [usd(BUDGET), usd(BUDGET_F)],
                    "Deadweight loss / yr": ["$0", usd(DWL_F)],
                })
            st.caption("2C (who pays?) and 2E (conclude) are written in the packet.")
        with c3:
            st.info("Laptops closed for Step 3. The game plan is written in your packet (Activity C, Step 3); the Project Manager leads.")
            st.markdown("""**Before you leave, your packet's game plan should have:**
- ☐ A recommended allocation in dollars per year, and the reason (efficient subsidy, free tuition, or in between, using Step 2)
- ☐ Your evidence: one number, one idea from Reigart, one finding from your article
- ☐ A writer and a weekend due date for every heading:
    1. The problem (Implementation Specialist)
    2. What we measured, with Figure 1 (Analyst I and Analyst II)
    3. Recommendation, opening with Step 2 (Project Manager and Implementation Specialist)
    4. Limits and history, with Reigart (Legal Specialist)
    5. Final edit and submission (Project Manager)
- ☐ Where your shared document lives and how you will communicate this weekend""")
            st.markdown("💭 **Think:** what would it actually look like for government workers to enact your ideas? Who would run it, what would it cost, and when?")
            st.info("🏋‍♀️ **A note on research limitations:** All researchers, even economists, must make the best use of the models and data they have, "
                    "while accepting and addressing their limitations. You answered a small portion of a bigger question, using simplified equations "
                    "to highlight theoretical concepts. Name one limitation in heading 4 of your brief.")
