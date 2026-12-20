import pytest

from backend.app.security.client_identity import (
    ClientIdentityResolver,
)


def test_direct_client():
    resolver = ClientIdentityResolver()

    assert resolver.resolve(
        "192.0.2.10"
    ) == "192.0.2.10"


def test_untrusted_forwarded_header():
    resolver = ClientIdentityResolver()

    assert resolver.resolve(
        "192.0.2.10",
        "198.51.100.20",
    ) == "192.0.2.10"


def test_trusted_proxy():
    resolver = ClientIdentityResolver(
        ["10.0.0.0/8"]
    )

    assert resolver.resolve(
        "10.0.0.1",
        "192.0.2.10",
    ) == "192.0.2.10"


def test_multiple_trusted_proxies():
    resolver = ClientIdentityResolver(
        ["10.0.0.0/8"]
    )

    assert resolver.resolve(
        "10.0.0.1",
        "192.0.2.10, 10.0.0.2",
    ) == "192.0.2.10"


def test_spoofed_forwarded_chain():
    resolver = ClientIdentityResolver(
        ["10.0.0.0/8"]
    )

    assert resolver.resolve(
        "10.0.0.1",
        "198.51.100.99, 192.0.2.10",
    ) == "192.0.2.10"


def test_invalid_forwarded_header():
    resolver = ClientIdentityResolver(
        ["10.0.0.0/8"]
    )

    assert resolver.resolve(
        "10.0.0.1",
        "invalid",
    ) == "10.0.0.1"


def test_invalid_peer():
    resolver = ClientIdentityResolver()

    assert resolver.resolve(
        "invalid"
    ) == "unknown"


def test_ipv6_normalization():
    resolver = ClientIdentityResolver()

    assert resolver.resolve(
        "0:0:0:0:0:0:0:1"
    ) == "::1"


def test_ipv4_mapped_ipv6():
    resolver = ClientIdentityResolver()

    assert resolver.resolve(
        "::ffff:192.0.2.10"
    ) == "192.0.2.10"


def test_oversized_forwarded_header():
    resolver = ClientIdentityResolver(
        ["10.0.0.0/8"]
    )

    assert resolver.resolve(
        "10.0.0.1",
        "x" * 3000,
    ) == "10.0.0.1"


def test_excessive_proxy_chain():
    resolver = ClientIdentityResolver(
        ["10.0.0.0/8"]
    )

    chain = ",".join(
        ["10.0.0.2"] * 20
    )

    assert resolver.resolve(
        "10.0.0.1",
        chain,
    ) == "10.0.0.1"


def test_invalid_proxy_configuration():
    with pytest.raises(ValueError):
        ClientIdentityResolver(
            ["invalid-network"]
        )