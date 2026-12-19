import pytest

from backend.app.memory.otp_config import OTPSettings
from backend.app.memory.otp_crypto import OTPCrypto


@pytest.fixture
def crypto():
    return OTPCrypto(
        OTPSettings(
            otp_hash_secret="x" * 64,
            otp_length=6,
        )
    )


def test_otp_length(crypto):
    assert len(crypto.generate()) == 6


def test_otp_numeric(crypto):
    assert crypto.generate().isdigit()


def test_digest_length(crypto):
    digest = crypto.digest("user1", "email", "challenge1", "123456")

    assert len(digest) == 64


def test_correct_otp(crypto):
    digest = crypto.digest("user1", "email", "challenge1", "123456")

    assert crypto.verify("user1", "email", "challenge1", "123456", digest)


def test_incorrect_otp(crypto):
    digest = crypto.digest("user1", "email", "challenge1", "123456")

    assert not crypto.verify("user1", "email", "challenge1", "654321", digest)


def test_user_isolation(crypto):
    digest = crypto.digest("user1", "email", "challenge1", "123456")

    assert not crypto.verify("user2", "email", "challenge1", "123456", digest)


def test_purpose_isolation(crypto):
    digest = crypto.digest("user1", "email", "challenge1", "123456")

    assert not crypto.verify("user1", "reset", "challenge1", "123456", digest)


def test_challenge_isolation(crypto):
    digest = crypto.digest("user1", "email", "challenge1", "123456")

    assert not crypto.verify("user1", "email", "challenge2", "123456", digest)


def test_different_secrets(crypto):
    another = OTPCrypto(
        OTPSettings(
            otp_hash_secret="y" * 64,
        )
    )

    first = crypto.digest("user1", "email", "challenge1", "123456")

    second = another.digest("user1", "email", "challenge1", "123456")

    assert first != second


def test_reject_weak_secret():
    with pytest.raises(ValueError):
        OTPCrypto(
            OTPSettings(
                otp_hash_secret="weak",
            )
        )


def test_configurable_otp_length():
    crypto = OTPCrypto(
        OTPSettings(
            otp_hash_secret="x" * 64,
            otp_length=8,
        )
    )

    assert len(crypto.generate()) == 8
