from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = Path(__file__).resolve().parents[1] / "app.py"


def test_dashboard_renders_every_tab_without_errors():
    at = AppTest.from_file(str(APP), default_timeout=60).run()
    assert not at.exception
    assert [tab.label for tab in at.tabs] == ["Overview", "Revenue Insights", "Customer Segments", "Purchase Behavior"]
    metrics = {metric.label: metric.value for metric in at.metric}
    assert metrics["Customers"] == "3,900"
    assert metrics["Total Revenue"].startswith("$")
    assert len(at.dataframe) == 1
