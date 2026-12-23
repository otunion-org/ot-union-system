from app.routers.governance_tasks import router


def test_governance_task_routes_are_registered():
    routes = {
        (route.path, tuple(sorted(route.methods or [])))
        for route in router.routes
    }
    assert ("/governance/tasks", ("GET",)) in routes
    assert ("/governance/tasks/summary", ("GET",)) in routes
    assert ("/governance/tasks/decisions/{decision_id}", ("POST",)) in routes
    assert ("/governance/tasks/{task_id}/progress", ("PATCH",)) in routes
    assert ("/governance/tasks/{task_id}/review", ("PATCH",)) in routes
    assert ("/governance/tasks/{task_id}/history", ("GET",)) in routes
