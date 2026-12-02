"""
Module 12 Policy Lab — The Catto Scholarship
Intro to Microeconomics | Prof. Velazquez | Saint Joseph's University

One market, one model: tuition support at Community College of Philadelphia (CCP).
Simplified, illustrative linear equations chosen so every answer is a whole number.

    PMB = 100 − 5Q          (students' willingness to pay; demand)
    PMC = 16 + 2Q           (CCP's cost of serving one more student; supply)
    SMB = PMB + E           (E = marginal external benefit; default 14)

    Q = thousands of full-time students per year
    P = hundreds of dollars per student per year
"""

import datetime as dt
from dataclasses import dataclass

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# ---------------------------------------------------------------------------
# Model
# ---------------------------------------------------------------------------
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
                "budget": s * q, "dwl": 0.5 * (B + D) * (q - self.qs) ** 2,
                "student_change": p_student - self.pm, "college_change": p_college - self.pm}


def dollars(model_units):
    return model_units * P_SCALE * Q_SCALE


def fmt(x):
    return f"{int(round(x)):,}" if abs(x - round(x)) < 1e-9 else f"{x:,.2f}"


def money(x):
    return f"${x:,.0f}"


RESEARCH_QUESTION = ("How much should the City of Philadelphia allocate to community college subsidies "
                     "through the Octavius Catto Scholarship?")

NAVY, TEAL, GOLD, RED = "#1C2B4A", "#2C6E7F", "#C9922E", "#A4432C"


def figure(m: Catto, subsidy=None, free=False, reveal=True, title=""):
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
    if reveal:
        if abs(q_now - m.qs) > 1e-9:
            lo, hi = sorted([q_now, m.qs])
            xs = [lo, hi, lo, lo] if q_now < m.qs else [m.qs, q_now, q_now, m.qs]
            ys = ([m.pmc(lo), m.pmc(hi), m.smb(lo), m.pmc(lo)] if q_now < m.qs
                  else [m.pmc(m.qs), m.pmc(q_now), m.smb(q_now), m.pmc(m.qs)])
            fig.add_trace(go.Scatter(x=xs, y=ys, fill="toself", fillcolor="rgba(164,67,44,0.28)",
                                     line=dict(color=RED, width=1), name="Deadweight loss"))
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
    fig.update_layout(title=title, height=470, margin=dict(l=10, r=10, t=50, b=10), plot_bgcolor="white",
                      xaxis_title=f"Q ({Q_UNIT})", yaxis_title=f"P ({P_UNIT})",
                      legend=dict(orientation="h", y=-0.22))
    fig.update_xaxes(range=[0, qmax], gridcolor="#eee")
    fig.update_yaxes(range=[-5, max(A + m.E, A + (subsidy or 0), 115) + 5], gridcolor="#eee")
    return fig


def app():
    st.markdown(f"""<style>
    .catto-banner {{background:{NAVY};color:white;padding:14px 18px;border-radius:6px;margin-bottom:10px}}
    .catto-banner h2 {{margin:0;font-size:1.4rem}} .catto-banner p {{margin:3px 0 0 0;opacity:.9}}
    .catto-equations {{font-family:'Courier New',monospace;font-size:1.05rem;background:#F5F0E8;color:{NAVY};padding:10px 14px;border-radius:4px}}
    </style>""", unsafe_allow_html=True)

    with st.sidebar:
        st.divider()
        st.markdown("### Policy Research Group")
        group = st.text_input("Group name / number", key="catto_group")
        members = st.text_area("Members and roles", key="catto_members", height=110,
                               placeholder="e.g. Jordan — Project Manager\nAva — Analyst I ...")
        st.markdown("**Research question**")
        st.caption(RESEARCH_QUESTION)
        st.divider()
        st.caption("Simplified, illustrative equations chosen for whole-number answers. "
                   "They teach the logic of policy, not real-world estimates.")

    st.markdown(f"""<div class="catto-banner"><h2>Module 12 Policy Lab · The Catto Scholarship</h2>
    <p>{RESEARCH_QUESTION}</p></div>""",
                unsafe_allow_html=True)

    tabs = st.tabs(["① Measure the Externality (Steps 1–5)", "② Test the Policy (Step 6)", "③ Policy Brief Builder"])

    base = Catto()

    # ===================================================================== TAB 1
    with tabs[0]:
        left, right = st.columns([1, 1.3])
        with left:
            st.markdown("#### The equations")
            st.markdown(f"<div class='catto-equations'>Equation A · PMB = 100 − 5Q<br>Equation B · PMC = 16 + 2Q<br>"
                        f"Equation C · SMB = 114 − 5Q</div>", unsafe_allow_html=True)
            st.caption(f"Q = {Q_UNIT}; P = {P_UNIT}. The external benefit is E = 14, or $1,400 per student per year: the gap between SMB and PMB.")
            st.markdown("#### Solve, then check")
            c1, c2 = st.columns(2)
            a_qm = c1.number_input("Step 1 · Qm", value=None, step=1.0, key="catto_a_qm")
            a_pm = c2.number_input("Step 1 · Pm", value=None, step=1.0, key="catto_a_pm")
            a_qs = c1.number_input("Step 2 · Q*", value=None, step=1.0, key="catto_a_qs")
            a_gap = c2.number_input("Step 3 · Under-provision", value=None, step=1.0, key="catto_a_gap")
            a_dwl = c1.number_input("Step 4 · Deadweight loss", value=None, step=1.0, key="catto_a_dwl")
            a_sub = c2.number_input("Step 5 · Per-student subsidy", value=None, step=1.0, key="catto_a_sub")
            a_bud = c1.number_input("Step 5 · Total budget (model units)", value=None, step=1.0, key="catto_a_bud")
            if st.button("Check my work", key="catto_check"):
                truth = {"Qm": (a_qm, base.qm), "Pm": (a_pm, base.pm), "Q*": (a_qs, base.qs),
                         "Under-provision": (a_gap, base.gap), "Deadweight loss": (a_dwl, base.dwl),
                         "Subsidy": (a_sub, base.E), "Total budget": (a_bud, base.E * base.qs)}
                for name, (given, true) in truth.items():
                    if given is None:
                        st.info(f"{name}: not answered yet.")
                    elif abs(given - true) < 0.05:
                        st.success(f"{name}: ✓")
                    else:
                        st.error(f"{name}: not yet. Check which two equations you set equal.")
        with right:
            reveal = st.toggle("Show equilibrium points and deadweight loss", value=False, key="catto_reveal",
                               help="Sketch first in Desmos or on paper, then check.")
            st.plotly_chart(figure(base, reveal=reveal, title="The education market: private vs. social"),
                            use_container_width=True)
            with st.expander("Hints"):
                st.markdown(
                    "1. **Market:** PMB = PMC → solve for Q, then plug Q into PMB for Pm.  \n"
                    "2. **Social optimum:** SMB = PMC → solve for Q*.  \n"
                    "3. **Under-provision** = Q* − Qm. This is the **base** of the DWL triangle (Q is on the x-axis).  \n"
                    "4. **Height** = SMB − PMB = 14 at every Q (the curves are parallel).  \n"
                    "5. **DWL** = ½ × base × height.  \n"
                    "6. **Subsidy** = SMB(Q*) − PMB(Q*) = 14. Do not multiply by ½.  \n"
                    "7. **Total budget** = subsidy × Q*. Convert: × $100 × 1,000 students."
                )

    # ===================================================================== TAB 2
    with tabs[1]:
        st.markdown("#### Step 6 · Test the policy")
        st.info("Every group completes both tasks. Task A: switch between the Pigouvian subsidy and free tuition and record "
                "enrollment, City budget and deadweight loss for each. Task B: read the sensitivity table, which re-runs the "
                "subsidy with an external benefit of $1,000 and $2,000. For context, Catto's actual budget is about "
                "$47 million over five years, serving about 1,700 students in 2023–24.")
        c1, c2 = st.columns(2)
        E = c1.slider("Marginal external benefit E (hundreds of $ per student)", 0.0, 28.0, E_DEFAULT, 1.0, key="catto_E",
                      help="Economists disagree about how big the spillovers from education are. Test how sensitive your answer is.")
        m = Catto(E)
        mode = c2.radio("Policy", ["Per-student subsidy", "Free tuition (students pay $0)"], horizontal=True, key="catto_mode")
        if mode == "Per-student subsidy":
            s = st.slider("Per-student subsidy (hundreds of $)", 0.0, 40.0, float(m.E), 1.0, key="catto_s")
            r = m.with_subsidy(s)
        else:
            r = m.free_tuition()
            s = r["subsidy"]

        k = st.columns(5)
        k[0].metric("Enrollment", f"{fmt(r['q'] * 1000)} students", delta=f"{fmt((r['q'] - m.qm) * 1000)} vs. market")
        k[1].metric("Students pay", money(r["p_student"] * 100), delta=money((r["student_change"]) * 100), delta_color="inverse")
        k[2].metric("CCP receives", money(r["p_college"] * 100), delta=money(r["college_change"] * 100))
        k[3].metric("Remaining DWL", money(dollars(r["dwl"])))
        k[4].metric("City budget", money(dollars(r["budget"])) + " / yr")

        g, t = st.columns([1.3, 1])
        with g:
            st.plotly_chart(figure(m, subsidy=s if mode == "Per-student subsidy" else None,
                                   free=(mode != "Per-student subsidy"), reveal=True,
                                   title="With your policy"), use_container_width=True)
        with t:
            if mode == "Per-student subsidy" and abs(s - m.E) < 1e-9:
                st.success("This is the Pigouvian subsidy: enrollment reaches the social optimum and DWL is zero.")
            elif r["q"] < m.qs - 1e-9:
                st.info("Enrollment is still below the social optimum: some students whose enrollment would benefit society don't enroll.")
            else:
                st.warning("Enrollment is now above the social optimum: the last students served cost more than their full social value. "
                           "Policy can overshoot.")
            st.markdown("##### Compare designs at this E")
            piv = m.with_subsidy(m.E)
            ft = m.free_tuition()
            comp = pd.DataFrame([
                ["No policy", fmt(m.qm * 1000), money(m.pm * 100), money(0), money(dollars(m.dwl))],
                ["Pigouvian subsidy", fmt(piv["q"] * 1000), money(piv["p_student"] * 100), money(dollars(piv["budget"])), money(dollars(piv["dwl"]))],
                ["Free tuition", fmt(ft["q"] * 1000), money(0), money(dollars(ft["budget"])), money(dollars(ft["dwl"]))],
            ], columns=["Design", "Enrollment", "Student price", "City budget / yr", "DWL / yr"])
            st.dataframe(comp, hide_index=True, use_container_width=True)
            st.markdown("##### Who captures the subsidy?")
            st.caption(f"Students capture b ÷ (b + d) = 5 ÷ 7 ≈ {m.buyer_share:.0%} of a per-student subsidy; CCP captures the rest. "
                       "This is true whether the City pays students or pays the college, because the slopes, not the law, decide incidence.")
            st.markdown("##### Task B · Sensitivity (subsidy = E)")
            sens = pd.DataFrame([[f"${int(e * 100):,}", fmt(Catto(e).qs * 1000), money(dollars(e * Catto(e).qs))]
                                 for e in (10.0, 14.0, 20.0)], columns=["External benefit E", "Enrollment at Q*", "City budget / yr"])
            st.dataframe(sens, hide_index=True, use_container_width=True)
            recommendation = st.text_area(
                "Draft recommendation: how much should the City allocate per year, and why? "
                "(2–3 sentences, with at least one number from this tab)",
                key="catto_rec",
                height=110,
            )

    # ===================================================================== TAB 3
    with tabs[2]:
        st.markdown("#### Policy brief builder: draft the four sections of your brief")
        problem = st.text_area("1 · The problem: why does the market under-provide community college?", key="catto_hyp", height=80)
        brief_recommendation = st.text_area("3 · Recommendation (also drafted in Tab ②): how much, and what design?", key="catto_rec_brief", height=80)
        history = st.text_area("4 · Limits and history: one model limitation, and what Reigart (1835) adds", key="catto_hist", height=80)
        st.caption("Section 2 (what we measured) is filled in automatically below from your model results.")
        lines = [
            "# Catto Policy Lab: Brief Results",
            f"Group: {group or '—'}  ",
            f"Members: {members.replace(chr(10), '; ') if members else '—'}  ",
            f"Generated: {dt.date.today().isoformat()}",
            "",
            f"**Research question:** {RESEARCH_QUESTION}",
            "",
            "## 2 · What we measured (base case, E = 14)",
            "- PMB = 100 − 5Q; PMC = 16 + 2Q; SMB = 114 − 5Q (Q = thousands of students; P = $100s per year)",
            f"- Market: Qm = {fmt(base.qm)} ({fmt(base.qm * 1000)} students), Pm = {fmt(base.pm)} ({money(base.pm * 100)})",
            f"- Social optimum: Q* = {fmt(base.qs)} ({fmt(base.qs * 1000)} students)",
            f"- Under-provision = {fmt(base.gap)}; DWL = {fmt(base.dwl)} ({money(dollars(base.dwl))} per year)",
            f"- Pigouvian subsidy = {fmt(base.E)} ({money(base.E * 100)} per student); budget = {money(dollars(base.E * base.qs))} per year",
            f"- Students capture {base.buyer_share:.0%} of the subsidy",
            "",
            "## Step 6 · Test the policy",
            f"- Free tuition: {fmt(base.free_tuition()['q'] * 1000)} students; budget {money(dollars(base.free_tuition()['budget']))} per year; "
            f"DWL {money(dollars(base.free_tuition()['dwl']))} per year (over-provision)",
            f"- Sensitivity: E = $1,000 → budget {money(dollars(10 * Catto(10).qs))}; E = $2,000 → budget {money(dollars(20 * Catto(20).qs))}",
            "- Context: Catto's actual budget is about $47 million over five years (≈ $9.5 million per year), serving about 1,700 students in 2023–24",
            "",
            "## Group writing",
            f"**1 · Problem:** {problem}",
            "",
            f"**3 · Recommendation:** {brief_recommendation or recommendation}",
            "",
            f"**4 · Limits and history:** {history}",
        ]
        md = "\n".join(lines)
        st.markdown("##### Preview")
        st.markdown(md)
        st.download_button("⬇ Download results (.md)", md, file_name=f"catto_lab_{(group or 'group').replace(' ', '_')}.md",
                           mime="text/markdown")
        st.caption("The app does not save your work. Download before closing the tab. Screenshot the graphs (camera icon) for Figure 1.")
