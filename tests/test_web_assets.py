from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"


def test_web_app_has_separate_html_css_and_javascript_assets():
    assert (WEB / "index.html").is_file()
    assert (WEB / "styles.css").is_file()
    assert (WEB / "app.js").is_file()


def test_dashboard_exposes_core_garden_workflows():
    html = (WEB / "index.html").read_text(encoding="utf-8")
    for required in (
        'id="plant-grid"',
        'id="growth-chart"',
        'id="task-list"',
        'id="plant-form"',
        'id="observation-form"',
        'aria-live="polite"',
        'id="export-json"',
        'id="export-csv"',
        'id="observation-feed"',
    ):
        assert required in html


def test_frontend_contains_interactive_persistence_and_safe_rendering():
    script = (WEB / "app.js").read_text(encoding="utf-8")
    assert "localStorage" in script
    assert "JSON.stringify" in script
    assert "escapeHtml" in script
    assert "URL.createObjectURL" in script
    assert "addEventListener" in script
    assert "renderObservationFeed" in script
    assert "bloom-observations.csv" in script


def test_styles_include_responsive_and_reduced_motion_support():
    css = (WEB / "styles.css").read_text(encoding="utf-8")
    assert "@media(max-width:720px)" in css
    assert "prefers-reduced-motion:reduce" in css
    assert ":focus" in css or "outline-color" in css
