from fastapi.testclient import TestClient

from app.main import create_app


def test_cors_allows_configured_frontend_origin(test_engine) -> None:
    app = create_app(initialize_schema=False)

    with TestClient(app) as client:
        response = client.options(
            "/api/auth/login",
            headers={
                "Origin": "http://127.0.0.1:5173",
                "Access-Control-Request-Method": "POST",
            },
        )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://127.0.0.1:5173"
