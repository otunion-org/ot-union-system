from app.main import app


def test_governance_task_routes_are_registered():
    routes = {
        (route.path, tuple(sorted(route.methods or [])))
        for route in app.routes
    }
    assert ("/api/v1/governance/tasks", ("GET",)) in routes
    assert ("/api/v1/governance/tasks/summary", ("GET",)) in routes
    assert ("/api/v1/governance/tasks/decisions/{decision_id}", ("POST",)) in routes
    assert ("/api/v1/governance/tasks/{task_id}/progress", ("PATCH",)) in routes


def test_task_summary_is_a_read_only_governance_endpoint():
    route = next(
        route for route in app.routes
        if route.path == "/api/v1/governance/tasks/summary"
    )
    assert "GET" in route.methods
    assert route.response_model == dict[str, int | float]
