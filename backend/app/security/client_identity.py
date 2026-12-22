import ipaddress
from dataclasses import dataclass


@dataclass(frozen=True)
class ClientIdentity:
    address: str
    user_id: str | None = None


class ClientIdentityResolver:
    def __init__(
        self,
        trusted_proxies: list[str] | None = None,
    ):
        self.trusted_proxies = tuple(
            ipaddress.ip_network(
                network,
                strict=False,
            )
            for network in (trusted_proxies or [])
        )

        if any(
            network.prefixlen == 0
            for network in self.trusted_proxies
        ):
            raise ValueError(
                "Universal proxy trust is prohibited"
            )

    def parse_address(self, value):
        try:
            address = ipaddress.ip_address(
                value.strip()
            )

            if isinstance(
                address,
                ipaddress.IPv6Address,
            ):
                if address.ipv4_mapped:
                    return address.ipv4_mapped

            return address

        except (ValueError, AttributeError):
            return None

    def is_trusted(self, address):
        return any(
            address.version == network.version
            and address in network
            for network in self.trusted_proxies
        )

    def resolve(
        self,
        peer_address: str,
        forwarded_for: str | None = None,
    ) -> str:

        peer = self.parse_address(peer_address)

        if peer is None:
            return "unknown"

        if not self.is_trusted(peer):
            return peer.compressed

        if not forwarded_for:
            return peer.compressed

        if len(forwarded_for) > 2048:
            return peer.compressed

        values = forwarded_for.split(",")

        if len(values) > 16:
            return peer.compressed

        addresses = []

        for value in values:
            address = self.parse_address(value)

            if address is None:
                return peer.compressed

            addresses.append(address)

        addresses.append(peer)

        for address in reversed(addresses):
            if not self.is_trusted(address):
                return address.compressed

        return addresses[0].compressed