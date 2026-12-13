from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import create_app


def test_cors_preflight_allows_configured_vite_origin(test_engine) -> None:
    app = create_app(initialize_schema=False)
    with TestClient(app) as client:
        response = client.options(
            "/api/events",
            headers={
                "Origin": "http://127.0.0.1:5173",
                "Access-Control-Request-Method": "GET",
                "Access-Control-Request-Headers": "authorization,content-type",
            },
        )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://127.0.0.1:5173"
    assert "authorization" in response.headers["access-control-allow-headers"].lower()


def test_openapi_exposes_all_eleven_assessment_routes(test_engine) -> None:
    app = create_app(initialize_schema=False)
    with TestClient(app) as client:
        paths = client.get("/openapi.json").json()["paths"]

    route_pairs = {
        ("post", "/api/auth/register"),
        ("post", "/api/auth/login"),
        ("post", "/api/events"),
        ("get", "/api/events"),
        ("get", "/api/events/search"),
        ("put", "/api/events/{event_id}"),
        ("delete", "/api/events/{event_id}"),
        ("post", "/api/events/{event_id}/book"),
        ("post", "/api/events/{event_id}/add-seats"),
        ("get", "/api/bookings/me"),
        ("post", "/api/bookings/{booking_id}/cancel"),
    }

    exposed = {
        (method, path)
        for path, operations in paths.items()
        for method in operations
        if (method, path) in route_pairs
    }
    assert route_pairs == exposed
