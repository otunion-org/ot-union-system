def test_application_imports_with_declared_runtime_dependencies():
    from app.main import app

    assert app.title
