import pytest

from cases.nyc311 import publish


def test_reports_reproduce_and_reject_drift():
    data = dict(city=publish.CITY, leaders=publish.LEADERS, mix=publish.MIX)
    pages = publish.render(data)
    for name, html in pages.items():
        assert html == (publish.REPORTS / name).read_text(encoding="utf-8")
        assert "unique_key" not in html and "<script" not in html
    assert "7,048" in pages["executive.html"]
    assert "59.23%" in pages["technical.html"] and "57.05%" in pages["technical.html"]
    with pytest.raises(ValueError):
        publish.render({**data, "mix": {}})
