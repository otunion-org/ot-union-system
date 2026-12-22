from app.routers.members import router


def test_member_directory_router_is_read_only():
    methods = {
        method
        for route in router.routes
        for method in (route.methods or set())
        if method not in {"HEAD", "OPTIONS"}
    }

    assert methods == {"GET"}
