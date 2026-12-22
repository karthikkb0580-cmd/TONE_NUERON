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

@pytest.mark.parametrize(
    "network",
    ["0.0.0.0/0", "::/0"],
)
def test_universal_proxy_trust_rejected(network):
    with pytest.raises(ValueError):
        ClientIdentityResolver([network])


def test_untrusted_private_network():
    resolver = ClientIdentityResolver(
        ["10.10.0.0/24"]
    )

    assert resolver.resolve(
        "10.20.0.1",
        "192.0.2.100",
    ) == "10.20.0.1"


def test_forwarded_header_rotation_cannot_change_identity():
    resolver = ClientIdentityResolver()

    addresses = {
        resolver.resolve(
            "192.0.2.10",
            f"198.51.100.{index}",
        )
        for index in range(1, 101)
    }

    assert addresses == {"192.0.2.10"}


def test_trusted_ipv6_proxy():
    resolver = ClientIdentityResolver(
        ["2001:db8:1::/48"]
    )

    assert resolver.resolve(
        "2001:db8:1::1",
        "2001:db8:2::10",
    ) == "2001:db8:2::10"


def test_mixed_proxy_chain():
    resolver = ClientIdentityResolver(
        ["10.10.0.0/24"]
    )

    assert resolver.resolve(
        "10.10.0.1",
        "198.51.100.99, 192.0.2.10, 10.10.0.2",
    ) == "192.0.2.10"
