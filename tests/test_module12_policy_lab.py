"""Smoke tests for the Module 12 Urban Policy Lab page. Run: pytest tests/test_module12_policy_lab.py
Set M12_APP_PATH to override the course entry point."""
import os
from pathlib import Path

from streamlit.testing.v1 import AppTest

APP_PATH = os.environ.get("M12_APP_PATH", str(Path(__file__).resolve().parents[1] / "streamlit_app.py"))
ROLES = ["Project Manager", "Analyst I", "Analyst II", "Implementation Specialist", "Legal Specialist"]


def _app():
    at = AppTest.from_file(APP_PATH, default_timeout=60)
    at.query_params["model"] = "Catto Policy Lab"
    at.run()
    assert not at.exception, at.exception
    return at


def test_every_role_and_page_renders_without_text_boxes():
    at = _app()
    pages = at.radio(key="p_page").options
    assert len(pages) == 4
    for r in ROLES:
        at.selectbox(key="p_role").set_value(r).run()
        expected = pages[1] if r in ("Implementation Specialist", "Legal Specialist") else pages[2]
        assert at.radio(key="p_page").value == expected
        for p in pages:
            at.radio(key="p_page").set_value(p).run()
            assert not at.exception, (r, p, at.exception)
            assert len(at.text_input) == 0 and len(at.text_area) == 0
            assert not at.get("download_button")


def test_answer_checks():
    at = _app()
    at.radio(key="p_page").set_value("B.2 · Quantitative research").run()
    for k, v in [("p_qm", 12), ("p_pm", 40), ("p_qs", 14), ("p_ps", 44), ("p_gap", 2), ("p_pmbqs", 30),
                 ("p_sub", 14), ("p_h", 14), ("p_dwl", 14), ("p_bud", 196)]:
        at.number_input(key=k).set_value(v)
    at.run()
    assert len(at.success) >= 10
    at.radio(key="p_page").set_value("C · Share, test and plan").run()
    for k, v in [("p_fq", 20), ("p_fc", 56), ("p_fb", 1120), ("p_fd", 126)]:
        at.number_input(key=k).set_value(v)
    at.run()
    assert len(at.success) >= 4 and not at.exception


def test_archive_photographs_load():
    at = _app()
    at.radio(key="p_page").set_value("B.1 · Qualitative research").run()
    at.radio(key="p_arch").set_value("All three pages").run()
    assert not at.exception
    assert not any("not installed" in w.value for w in at.warning), "reigart_archive/ folder not found"
    assert [image.caption for group in at.get("imgs") for image in group.proto.imgs] == [
        "Reigart (1835), title page",
        "Reigart (1835), page 4",
        "Reigart (1835), page 5",
    ]
