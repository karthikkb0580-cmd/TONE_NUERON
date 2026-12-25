import pytest




@pytest.mark.parametrize(
    "method,path,capacity",
    [
        ("POST", "/api/v1/auth/signup/start", 3),
        ("POST", "/api/v1/account/change-password", 5),
        ("DELETE", "/api/v1/account", 3),
        ("GET", "/api/v1/privacy/export", 3),
    ],
)
def test_independent_endpoint_quota(
    client,
    method,
    path,
    capacity,
):
    for _ in range(capacity):
        response = client.request(
            method,
            path,
        )

        assert response.status_code in {
            401, 403, 422
        }, response.text

    response = client.request(
        method,
        path,
    )

    assert response.status_code == 429, response.text
    assert int(response.headers["Retry-After"]) > 0


def test_login_independent_rate_limit(
    client,
):
    responses = []

    for _ in range(6):
        response = client.post(
            "/api/v1/auth/login",
            json={},
        )

        responses.append(response.status_code)

        if response.status_code == 429:
            assert int(response.headers["Retry-After"]) > 0
            break

    assert responses[0] == 422
    assert responses[-1] == 429


def test_endpoint_method_isolation(
    client,
):
    for _ in range(3):
        response = client.get(
            "/api/v1/privacy/export"
        )

        assert response.status_code in {401, 403}

    response = client.get(
        "/api/v1/privacy/export"
    )

    assert response.status_code == 429

    response = client.get(
        "/api/v1/privacy/summary"
    )

    assert response.status_code in {401, 403}
