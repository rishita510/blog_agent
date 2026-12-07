import os

os.environ.setdefault("OPENAI_API_KEY", "test-key")

from blog_backend import app, latest_verdicts, safe_slug


def test_safe_slug_cleans_title():
    assert safe_slug("Hello, World!") == "hello_world"


def test_safe_slug_falls_back_for_empty_title():
    assert safe_slug("   ") == "blog"


def test_latest_verdicts_keeps_highest_round():
    log = [
        {"id": 1, "round": 0, "passed": False},
        {"id": 1, "round": 1, "passed": True},
        {"id": 2, "round": 0, "passed": True},
    ]
    latest = latest_verdicts(log)
    assert latest[1]["passed"] is True
    assert latest[2]["passed"] is True


def test_graph_compiles_with_expected_nodes():
    nodes = set(app.get_graph().nodes)
    for name in ("router", "orchestrator", "worker", "critic_worker", "reducer"):
        assert name in nodes