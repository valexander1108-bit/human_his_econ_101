"""Module 12 Urban Policy Lab simulation and student workspace."""

import datetime as dt
import os
import re
from dataclasses import dataclass

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

A, B, C, D = 100.0, 5.0, 16.0, 2.0     # PMB = A − B·Q ; PMC = C + D·Q
E_DEFAULT = 14.0                        # marginal external benefit
P_SCALE, Q_SCALE = 100, 1000            # $ per price unit ; students per quantity unit
Q_UNIT = "thousands of full-time students per year"
P_UNIT = "hundreds of dollars per student per year"


@dataclass
class Catto:
    E: float = E_DEFAULT

    def pmb(self, q): return A - B * q
    def pmc(self, q): return C + D * q
    def smb(self, q): return self.pmb(q) + self.E

    @property
    def qm(self): return (A - C) / (B + D)
    @property
    def pm(self): return self.pmb(self.qm)
    @property
    def qs(self): return (A + self.E - C) / (B + D)
    @property
    def ps(self): return self.pmc(self.qs)
    @property
    def gap(self): return self.qs - self.qm
    @property
    def dwl(self): return 0.5 * self.E * self.gap
    @property
    def buyer_share(self): return B / (B + D)

    def with_subsidy(self, s):
        q = (A - C + s) / (B + D)
        return self._outcome(q, s)

    def free_tuition(self):
        """Students pay $0: enrollment rises until PMB = 0; the subsidy must cover PMC."""
        q = A / B
        return self._outcome(q, self.pmc(q))

    def _outcome(self, q, s):
        p_student = self.pmb(q)
        p_college = self.pmc(q)
        return {"q": q, "subsidy": s, "p_student": p_student, "p_college": p_college,
                "budget": s * q, "dwl": 0.5 * (B + D) * (q - self.qs) ** 2}


def dollars(model_units):
    return model_units * P_SCALE * Q_SCALE


def fmt(x):
    return f"{int(round(x)):,}" if abs(x - round(x)) < 1e-9 else f"{x:,.2f}"


def money(x):
    return f"${x:,.0f}"


RESEARCH_QUESTION = ("How much should the City of Philadelphia allocate to community college subsidies "
                     "through the Octavius Catto Scholarship?")

NAVY, TEAL, GOLD, RED = "#1C2B4A", "#2C6E7F", "#C9922E", "#A4432C"


BASE = Catto()
QM, PM = BASE.qm, BASE.pm
QS, PS = BASE.qs, BASE.ps
GAP, SUB, DWL = BASE.gap, BASE.E, BASE.dwl
BUDGET = BASE.with_subsidy(SUB)["budget"]
PMB_AT_QS = BASE.pmb(QS)
FREE = BASE.free_tuition()
QF, CITY_F, BUDGET_F, DWL_F = (FREE[key] for key in ("q", "subsidy", "budget", "dwl"))
E = BASE.E

CANVAS_URL = "https://sju.instructure.com/"
CCP_URL = "https://www.ccp.edu/admission-aid/paying-college/scholarships/octavius-catto-scholarship"
DESMOS_URL = "https://www.desmos.com/calculator"
STATE_KEY = "catto_lab_entries"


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


def figure(m: Catto, *, subsidy=None, free=False, show_points=True, show_dwl=True,
           show_subsidy=False, title=""):
    qmax = 22.0
    qs_ = [qmax * i / 220 for i in range(221)]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=qs_, y=[m.pmb(q) for q in qs_], name="PMB (demand)", line=dict(color=NAVY, width=3)))
    fig.add_trace(go.Scatter(x=qs_, y=[m.pmc(q) for q in qs_], name="PMC (supply)", line=dict(color=TEAL, width=3)))
    fig.add_trace(go.Scatter(x=qs_, y=[m.smb(q) for q in qs_], name=f"SMB = PMB + {fmt(m.E)}",
                             line=dict(color=GOLD, width=3, dash="dash")))
    q_now = m.qm
    if subsidy:
        fig.add_trace(go.Scatter(x=qs_, y=[m.pmb(q) + subsidy for q in qs_], name=f"PMB + subsidy ({fmt(subsidy)})",
                                 line=dict(color=NAVY, width=2, dash="dot")))
        q_now = m.with_subsidy(subsidy)["q"]
    if free:
        q_now = m.free_tuition()["q"]
        fig.add_vline(x=q_now, line=dict(color=RED, dash="dot"), annotation_text="Free tuition: Q where PMB = 0")
    if show_dwl and abs(q_now - m.qs) > 1e-9:
        lo, hi = sorted([q_now, m.qs])
        xs = [lo, hi, lo, lo] if q_now < m.qs else [m.qs, q_now, q_now, m.qs]
        ys = ([m.pmc(lo), m.pmc(hi), m.smb(lo), m.pmc(lo)] if q_now < m.qs
              else [m.pmc(m.qs), m.pmc(q_now), m.smb(q_now), m.pmc(m.qs)])
        fig.add_trace(go.Scatter(x=xs, y=ys, fill="toself", fillcolor="rgba(164,67,44,0.28)",
                                 line=dict(color=RED, width=1), name="Deadweight loss"))
    if show_points:
        fig.add_trace(go.Scatter(x=[m.qm], y=[m.pm], mode="markers+text", marker=dict(size=11, color=NAVY),
                                 text=["  Market"], textposition="middle right", name="Market (Qm, Pm)"))
        fig.add_trace(go.Scatter(x=[m.qs], y=[m.ps], mode="markers+text", marker=dict(size=11, color=GOLD, symbol="diamond"),
                                 text=["  Social optimum"], textposition="middle right", name="Social optimum (Q*, P*)"))
        if subsidy or free:
            for price, name, position, color, symbol in (
                (m.pmb(q_now), "Student price", "top left", RED, "circle"),
                (m.pmc(q_now), "College receipts", "top center", TEAL, "square-open"),
            ):
                if name == "College receipts" and abs(q_now - m.qs) < 1e-9:
                    # A Pigouvian subsidy puts the college price at the social optimum.
                    continue
                fig.add_scatter(x=[q_now], y=[price], name=name, mode="markers+text",
                                text=[name], textposition=position, cliponaxis=False,
                                marker=dict(size=10, color=color, symbol=symbol))
    if show_subsidy:
        policy_q = q_now if subsidy is not None or free else m.qs
        student_price = m.pmb(policy_q)
        college_receipts = m.pmc(policy_q)
        if college_receipts > student_price:
            fig.add_scatter(
                x=[policy_q, policy_q], y=[student_price, college_receipts],
                name="Subsidy per student", mode="lines+markers",
                line=dict(color="#21874E", width=3), marker=dict(size=7),
                hovertemplate="Q = %{x:.2f}<br>P = %{y:.2f}<extra>Subsidy bracket</extra>",
            )
    fig.update_layout(title=title, height=470, margin=dict(l=10, r=10, t=50, b=10), plot_bgcolor="rgba(0,0,0,0)",
                      xaxis_title=f"Q ({Q_UNIT})", yaxis_title=f"P ({P_UNIT})",
                      legend=dict(orientation="h", y=-0.22))
    fig.update_xaxes(range=[0, qmax], gridcolor="rgba(128,128,128,0.25)")
    fig.update_yaxes(range=[-5, max(A + m.E, A + (subsidy or 0), 115) + 5], gridcolor="rgba(128,128,128,0.25)")
    return fig


def saved_entries():
    return st.session_state.setdefault(STATE_KEY, {})


def save_entry(name, key):
    saved_entries()[name] = st.session_state[key]


def field(widget, label, name, **kwargs):
    """Keep a separate copy of entries so hiding a widget cannot clear them."""
    key = f"catto_v2_{name}"
    entries = saved_entries()
    if name in entries:
        saved = entries[name]
        if "options" in kwargs:
            options = kwargs["options"]
            if saved in options:
                kwargs["index"] = options.index(saved)
        else:
            kwargs["value"] = saved
    return widget(label, key=key, on_change=save_entry, args=(name, key), **kwargs)


def role_box(role, page_idx, default=""):
    if not role:
        st.info("Choose your role in the sidebar to see your assignment.")
        return
    assignment = ROLES[role]
    job = assignment["jobs"].get(page_idx, default)
    if job:
        st.info(f"**{role} · {assignment['device']}**\n\n{job}")


def check(label, name, answer, hint):
    value = field(st.number_input, label, name, value=None, step=1.0)
    if value is None:
        return
    if abs(value - answer) < 1e-6:
        st.success(f"✓ {label}")
    else:
        st.error(f"Not yet. Hint: {hint}")


def usd(model_units):
    return money(dollars(model_units))


def chart(fig, key):
    st.plotly_chart(fig, use_container_width=True, key=f"catto_v2_{key}")


def reigart_link():
    url = os.environ.get("CATTO_REIGART_URL", "").strip()
    if url.startswith("https://"):
        st.link_button("Open the Reigart 1835 document", url)
    else:
        st.link_button("Open Canvas for the Reigart reading", CANVAS_URL)
        st.caption("In Canvas, open the Module 12 lab materials and select the Reigart 1835 archive document.")


def comparison_table(policies):
    st.table({
        "Policy": [name for name, _ in policies],
        "Enrollment": [fmt(outcome["q"] * Q_SCALE) for _, outcome in policies],
        "Students pay": [money(outcome["p_student"] * P_SCALE) for _, outcome in policies],
        "City pays per student": [money(outcome["subsidy"] * P_SCALE) for _, outcome in policies],
        "City budget / yr": [usd(outcome["budget"]) for _, outcome in policies],
        "Deadweight loss / yr": [usd(outcome["dwl"]) for _, outcome in policies],
    })


def explore_other_subsidies():
    with st.expander("Explore other subsidies and external benefits"):
        st.caption("These controls explore alternatives. The packet and brief use the baseline external benefit of $1,400.")
        external_benefit = field(
            st.slider, "Marginal external benefit E (hundreds of dollars per student)", "external_benefit",
            min_value=0.0, max_value=28.0, value=E_DEFAULT, step=1.0,
        )
        model = Catto(external_benefit)
        use_efficient = field(st.toggle, "Set the subsidy equal to E", "match_external_benefit", value=True)
        subsidy = field(
            st.slider, "Per-student subsidy (hundreds of dollars)", "explore_subsidy",
            min_value=0.0, max_value=40.0, value=E_DEFAULT, step=1.0, disabled=use_efficient,
        )
        if use_efficient:
            subsidy = external_benefit
        outcome = model.with_subsidy(subsidy)
        chart(figure(model, subsidy=subsidy, show_subsidy=True), "sensitivity_chart")
        comparison_table((
            ("No policy", model.with_subsidy(0)),
            ("Your subsidy", outcome),
            ("Efficient subsidy", model.with_subsidy(model.E)),
            ("Free tuition", model.free_tuition()),
        ))
        st.caption(
            f"In this model students receive {model.buyer_share:.0%} of the subsidy through a lower price. "
            "CCP receives the remainder through higher receipts per student."
        )


def start_page(role):
    role_box(role, 0, "Read the plan below, then go to your first ★ page.")
    st.markdown("**Before you open anything:** Activity A (the concept sketch) is done with **all laptops closed**. "
                "Open the app only when the strands split.")
    field(st.text_area, "Our hypothesis (written at the end of the lecture day)", "hyp", height=80)
    st.markdown("#### Who does what, and where")
    st.table({
        "Role": list(ROLES),
        "Strand": [r["strand"] for r in ROLES.values()],
        "Device": [r["device"] for r in ROLES.values()],
        "Your pages": [", ".join(PAGES[i] for i in r["pages"] if i) for r in ROLES.values()],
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
    st.link_button("Open Canvas for the lab packet", CANVAS_URL)


def qualitative_page(role):
    role_box(role, 1, "This page is for the qualitative strand (Implementation Specialist and Legal Specialist).")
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
        st.link_button("Read CCP’s Catto Scholarship overview", CCP_URL)
    with t2:
        reigart_link()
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
                "https://doi.org/10.1016/j.jeconom.2003.10.015", "Read the author’s PDF",
                "https://eml.berkeley.edu/~moretti/socret.pdf",
                "Compares wages of similar workers in cities with more or fewer college graduates to measure spillovers from college education.",
                "Does this support an external benefit E > 0? How certain is its size?"),
            "Dynarski (2003): does aid raise enrollment?": (
                "Dynarski, S. M. (2003). Does aid matter? Measuring the effect of student aid on college attendance and completion. *American Economic Review, 93*(1), 279–288.",
                "https://doi.org/10.1257/000282803321455287", "Read the author’s PDF",
                "https://users.nber.org/~dynarski/2003%20Aid%20Matter.pdf",
                "Uses the end of a federal grant program to test whether student aid changes who goes to college and how long they stay.",
                "Do subsidies move students at the margin, or mostly pay those who would enroll anyway?"),
            "Bettinger et al. (2012): do non-price barriers matter?": (
                "Bettinger, E. P., Long, B. T., Oreopoulos, P., & Sanbonmatsu, L. (2012). The role of application assistance and information in college decisions: Results from the H&R Block FAFSA experiment. *Quarterly Journal of Economics, 127*(3), 1205–1242.",
                "https://doi.org/10.1093/qje/qjs017", "Read the working paper",
                "https://www.nber.org/system/files/working_papers/w15361/w15361.pdf",
                "A randomized experiment that helped low-income families complete the financial-aid form (FAFSA) and compared them with families who received information only.",
                "Is price the only barrier? What does that mean for “free” tuition?"),
        }
        pick = field(st.radio, "Our annotated article", "article", options=list(arts), index=None)
        for name, (cite, url, accessible_label, accessible_url, what, ask) in arts.items():
            with st.expander(name, expanded=(name == pick)):
                st.markdown(cite)
                st.markdown(f"**What it studies:** {what}")
                st.markdown(f"**Read for:** {ask}")
                st.link_button("Open the published article", url)
                st.link_button(accessible_label, accessible_url)
    field(st.text_area, "Bring to the Strand Exchange: what do Reigart and your article say about who pays for “free” education? (3 sentences)", "qual_bring", height=100)


def quantitative_page(role):
    role_box(role, 2, "This page is for the quantitative strand (Project Manager, Analyst I, Analyst II).")
    st.markdown("**Equation A** · PMB = 100 − 5Q  \n**Equation B** · PMC = 16 + 2Q  \n**Equation C** · SMB = 114 − 5Q")
    st.caption("Q = thousands of full-time students per year · P = hundreds of dollars per student per year · E = 14 ($1,400 per student)")
    s12, s3, s4, s5, s6 = st.tabs(["Steps 1–2 · Market", "Step 3 · Social optimum", "Step 4 · Under-provision",
                                    "Step 5 · Subsidy, DWL, budget", "Step 6 · Graph to scale"])
    with s12:
        st.link_button("Open Desmos Graphing Calculator", DESMOS_URL)
        st.markdown("**Method 1 (Analyst II, Laptop B):** at desmos.com/calculator type `y = 100 - 5x` and `y = 16 + 2x`; click the intersection.  \n"
                    "**Method 2 (Analyst I, paper):** solve 100 − 5Q = 16 + 2Q, then Pm = PMB(Qm).")
        c1, c2 = st.columns(2)
        with c1:
            check("Qm (thousand students)", "qm", QM, "Collect the Q terms to get 84 = 7Q.")
        with c2:
            check("Pm (hundreds of $)", "pm", PM, "Plug Qm into PMB = 100 − 5Q.")
    with s3:
        st.markdown("**Method 1:** add `y = 114 - 5x` in Desmos.  **Method 2:** solve 114 − 5Q = 16 + 2Q, then Ps = PMC(Qs).")
        c1, c2 = st.columns(2)
        with c1:
            check("Qs (thousand students)", "qs", QS, "98 = 7Q.")
        with c2:
            check("Ps (hundreds of $)", "ps", PS, "Plug Qs into PMC = 16 + 2Q.")
    with s4:
        check("Under-provision = Qs − Qm", "gap", GAP, "subtract the market quantity from the social optimum.")
        st.caption("This is the BASE of the deadweight-loss triangle.")
    with s5:
        c1, c2 = st.columns(2)
        with c1:
            check("Private market price at Qs, PMB(Qs)", "pmbqs", PMB_AT_QS, "100 − 5 × 14.")
            check("Per-unit subsidy = Ps − PMB(Qs)", "sub", SUB, "it should equal the external benefit E.")
            check("Height of the triangle (SMB − PMB)", "h", E, "the vertical gap between SMB and PMB is the same at every Q.")
        with c2:
            check("Deadweight loss = ½ × base × height", "dwl", DWL, "the base is the under-provision; don't use the subsidy as the base.")
            check("Budget = subsidy × Qs (model units)", "bud", BUDGET, "multiply the subsidy by Qs, not Qm, and don't halve it.")
        st.markdown("Multiply each price unit by $100. For total dollar amounts, also multiply each quantity unit by 1,000 students.")
        entries = saved_entries()
        if all(entries.get(k) is not None and abs(entries[k] - v) < 1e-6
               for k, v in [("sub", SUB), ("dwl", DWL), ("bud", BUDGET)]):
            st.success(f"In dollars: subsidy $1,400 per student · deadweight loss {usd(DWL)} per year · budget {usd(BUDGET)} per year.")
    with s6:
        st.markdown("**Analyst II:** draw the graph to scale in the packet first. Then turn on each layer to check, and save a screenshot (camera icon) as **Figure 1**.")
        c1, c2, c3 = st.columns(3)
        pts = field(c1.toggle, "Show equilibrium points", "g_pts")
        dwl = field(c2.toggle, "Show deadweight loss", "g_dwl")
        sub = field(c3.toggle, "Show subsidy bracket", "g_sub")
        chart(figure(BASE, show_points=pts, show_dwl=dwl, show_subsidy=sub,
                     title="Figure 1 · Higher education in Philadelphia"), "figure1")


def exchange_page(role):
    role_box(role, 3)
    st.warning("**Laptops closed.** The Strand Exchange happens from your packets.")
    st.markdown("""1. **Project Manager** reads the quantitative results aloud: Qm, Qs, deadweight loss, subsidy and budget, **in dollars**.
2. **Legal Specialist** reads the Reigart summary and the “can tax-funded education be free?” answer.
3. **Implementation Specialist** reads the article annotation.
4. **Everyone** writes a 3–4 sentence summary of the *other* strand's findings and one question in their packet.
5. The Project Manager confirms everyone has written before Activity C begins.""")


def policy_page(role):
    role_box(role, 4)
    st.markdown("Step 1 is the first step of your policy brief. It tests a popular idea, **that free tuition is the same as the efficient subsidy**, using both strands' Activity B work.")
    field(st.radio, "1A · Prediction — Is free tuition the same policy as the Pigouvian subsidy?",
          "pred", options=["Yes", "No"], index=None, horizontal=True,
          help="Write your prediction in the packet first.")
    st.markdown("#### 1B · The cost of “free” (Project Manager leads, on paper first)")
    st.caption("Students pay $0, so set PMB = 0 and solve for Q. The City pays CCP's full cost, PMC at that Q.")
    c1, c2 = st.columns(2)
    with c1:
        check("Enrollment under free tuition, Q", "fq", QF, "100 − 5Q = 0.")
        check("City pays per student, PMC(Q)", "fc", CITY_F, "16 + 2 × 20.")
    with c2:
        check("City budget (model units)", "fb", BUDGET_F, "payment per student × Q.")
        check("New deadweight loss = ½ × (Q − Qs) × (PMC − SMB at that Q)", "fd", DWL_F, "base 20 − 14; height 56 − 14.")
    st.markdown("#### 1D · Add free tuition to your Step 6 graph (Analyst II, Laptop B)")
    pol = field(st.radio, "Policy", "pol",
                options=["Efficient subsidy ($1,400)", "Free tuition (students pay $0)"], horizontal=True)
    free = pol.startswith("Free")
    chart(figure(BASE, subsidy=None if free else SUB, free=free, show_subsidy=True,
                 title="Efficient subsidy vs. free tuition"), "policy_chart")
    if field(st.toggle, "Show the comparison table (after 1B is done by hand)", "show_tbl"):
        comparison_table((("Pigouvian subsidy", BASE.with_subsidy(SUB)), ("Free tuition", FREE)))
    st.markdown("#### 1C and 1E · Write in your packet")
    st.markdown("- **1C (Legal Specialist):** using Reigart, where does the money for free tuition come from, who pays it, and when?  \n"
                "- **1C (Implementation Specialist):** does your article give a reason to pay more than the efficient subsidy?  \n"
                "- **1E (everyone):** was your prediction right? Use one number from 1B and one idea from Reigart or your article.")
    reigart_link()
    explore_other_subsidies()


def brief_page(role):
    role_box(role, 5, "The Project Manager types; everyone else contributes from their packet.")
    st.caption("Fill in what your group wrote in the packet. Download the brief plan before closing this browser tab.")
    c1, c2 = st.columns(2)
    with c1:
        field(st.text_area, "Main findings", "find", height=110)
        field(st.number_input, "Recommended annual allocation ($ millions)", "amt",
              min_value=0.0, step=0.1, value=None)
        field(st.text_area, "Recommendation: efficient subsidy, free tuition, or in between, and why (use Step 1)", "rec", height=110)
    with c2:
        field(st.text_area, "1E reflection: what the numbers and the history tell us together", "refl", height=110)
        field(st.text_area, "Evidence: one number, Reigart, one article", "evid", height=110)
    st.markdown("#### Step 3 · Writing assignments")
    w = st.columns(4)
    heads = ["1 · The problem", "2 · What we measured (+ Figure 1)", "3 · Recommendation (opens with Step 1)", "4 · Limits and history (Reigart)"]
    defaults = ["Implementation Specialist", "Analyst I and Analyst II", "Project Manager and Implementation Specialist", "Legal Specialist"]
    for i, h in enumerate(heads):
        field(w[i].text_input, f"{h} · {defaults[i]}", f"w{i}", placeholder="Writer's name")
    g = saved_entries()
    amt = g.get("amt")
    md = f"""# Catto Policy Brief · planning notes
**Group:** {g.get('group', '')}  ·  **Date:** {dt.date.today():%B %d, %Y}

**Research question:** {RESEARCH_QUESTION}

**Hypothesis:** {g.get('hyp', '')}

## What we measured (Activity B.2)
- Market: {fmt(QM * Q_SCALE)} students at {money(PM * P_SCALE)}
- Social optimum: {fmt(QS * Q_SCALE)} students
- Under-provision: {fmt(GAP * Q_SCALE)} students. Deadweight loss: {usd(DWL)} per year
- Efficient subsidy: {money(SUB * P_SCALE)} per student. Students pay {money(PMB_AT_QS * P_SCALE)} and CCP receives {money(PS * P_SCALE)}
- Budget: {usd(BUDGET)} per year

## Step 1 · Test “free”
- Prediction: {g.get('pred') or '—'}
- Free tuition: {fmt(QF * Q_SCALE)} students at {money(CITY_F * P_SCALE)} in City funding per student
- Free tuition budget: {usd(BUDGET_F)} per year. Deadweight loss: {usd(DWL_F)} per year
- Reflection: {g.get('refl', '')}

## History and evidence (Activity B.1)
- Exchange notes: {g.get('qual_bring', '')}
- Article: {g.get('article') or '—'}
- Evidence: {g.get('evid', '')}

## Findings and recommendation
- Main findings: {g.get('find', '')}
- Recommended allocation: {f'${amt:,.1f} million per year' if amt is not None else '—'}
- Why: {g.get('rec', '')}

## Writing assignments
""" + "\n".join(f"- {h}: {g.get(f'w{i}', '') or defaults[i]}" for i, h in enumerate(heads))
    with st.expander("Preview"):
        st.markdown(md)
    group_slug = re.sub(r"[^a-zA-Z0-9_-]+", "_", g.get("group", "")).strip("_")[:80] or "group"
    st.download_button("Download brief plan (.md)", md, file_name=f"catto_brief_plan_{group_slug}.md",
                       mime="text/markdown", key="catto_v2_download")


def app():
    with st.sidebar:
        st.divider()
        st.markdown("### Catto Policy Lab")
        field(st.text_input, "Group name / number", "group")
        role = field(st.selectbox, "My role", "role", options=list(ROLES),
                     index=None, placeholder="Choose your role")
        only_mine = field(st.toggle, "Show only my pages", "only", value=True, disabled=role is None)
        assigned = ROLES[role]["pages"] if role else []
        options = [PAGES[i] for i in assigned] if only_mine and assigned else PAGES
        if saved_entries().get("page") not in options:
            saved_entries()["page"] = options[0]
        page = field(st.radio, "Lab page", "page", options=options)
        if role:
            assignment = ROLES[role]
            st.caption(f"{assignment['strand']} strand · {assignment['device']}")
        st.caption("Entries stay in this browser session. Share the downloaded notes with your group.")

    st.title("Module 12 Urban Policy Lab · The Catto Scholarship")
    st.caption(RESEARCH_QUESTION)
    st.caption("The lab uses simplified equations to compare policies.")
    st.subheader(page)
    renderers = (start_page, qualitative_page, quantitative_page, exchange_page, policy_page, brief_page)
    renderers[PAGES.index(page)](role)
