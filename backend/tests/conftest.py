import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import sessionmaker

from backend.app.database.session import Base, get_db
from backend.app.main import app
from backend.app.models.email_otp import EmailOTP
from backend.app.models.refresh_token import RefreshToken
from backend.app.models.security_event import SecurityEvent
from backend.app.models.used_refresh_token import UsedRefreshToken
from backend.app.models.user import User, UserPreferences
from backend.app.services import otp_service


TEST_DATABASE_NAME = "tone_neuron_test"


@pytest.fixture(scope="session")
def test_engine():

    database_url = os.environ.get("TEST_DATABASE_URL")

    if not database_url:
        raise RuntimeError(
            "TEST_DATABASE_URL is missing. "
            "Run python e2e/docker_check.py"
        )

    url = make_url(database_url)

    if url.get_backend_name() != "postgresql":
        raise RuntimeError(
            "Tests require PostgreSQL"
        )

    if url.database != TEST_DATABASE_NAME:
        raise RuntimeError(
            "Unsafe test database name"
        )

    if url.host not in {"127.0.0.1", "localhost"}:
        raise RuntimeError(
            "Tests require a local isolated database"
        )

    engine = create_engine(
        url,
        pool_pre_ping=True,
        connect_args={"connect_timeout": 5},
    )

    initialized = False

    try:
        with engine.connect() as connection:
            database_name = connection.execute(
                text("SELECT current_database()")
            ).scalar_one()

            if database_name != TEST_DATABASE_NAME:
                raise RuntimeError(
                    "Unsafe test database connection"
                )

        Base.metadata.drop_all(bind=engine)
        Base.metadata.create_all(bind=engine)

        initialized = True

        yield engine

    finally:
        try:
            if initialized:
                Base.metadata.drop_all(bind=engine)
        finally:
            engine.dispose()


@pytest.fixture
def db_session(test_engine):

    connection = test_engine.connect()
    transaction = connection.begin()

    testing_session = sessionmaker(
        bind=connection,
        autoflush=False,
        autocommit=False,
        join_transaction_mode="create_savepoint",
    )

    db = testing_session()

    try:
        yield db

    finally:
        db.close()

        if transaction.is_active:
            transaction.rollback()

        connection.close()


@pytest.fixture
def sent_otps():
    return []


@pytest.fixture
def client(db_session, monkeypatch, sent_otps):

    def fake_send_verification_email(
        recipient_email: str,
        otp: str,
    ):
        sent_otps.append(
            {
                "email": recipient_email,
                "otp": otp,
            }
        )

    monkeypatch.setattr(
        otp_service,
        "send_verification_email",
        fake_send_verification_email,
    )

    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client

    finally:
        app.dependency_overrides.pop(
            get_db,
            None,
        )

import os
from urllib.parse import urlsplit

import pytest
from redis import Redis

from backend.app.security.config import get_security_settings


@pytest.fixture(autouse=True)
def isolate_tone_shield_buckets():
    url = os.environ.get("TONE_TEST_REDIS_URL")

    if not url:
        pytest.fail("Dedicated test Redis is required")

    parsed = urlsplit(url)

    if parsed.hostname not in {
        "127.0.0.1",
        "localhost",
        "::1",
    }:
        pytest.fail("ToneShield tests require local test Redis")

    config = get_security_settings()

    prefix = config.security_key_prefix

    client = Redis.from_url(
        url,
        decode_responses=True,
        socket_timeout=3,
        socket_connect_timeout=3,
    )

    def clear_buckets():
        keys = list(
            client.scan_iter(
                match=f"{prefix}:*"
            )
        )

        if keys:
            client.delete(*keys)

    try:
        clear_buckets()

        yield

    finally:
        try:
            clear_buckets()
        finally:
            client.close()

@pytest.fixture
def concurrent_session_factory(test_engine):
    return sessionmaker(
        bind=test_engine,
        autoflush=False,
        autocommit=False,
        expire_on_commit=False,
    )


@pytest.fixture
def concurrent_client(
    concurrent_session_factory,
    monkeypatch,
    sent_otps,
):
    def fake_send_verification_email(
        recipient_email: str,
        otp: str,
    ):
        sent_otps.append(
            {
                "email": recipient_email,
                "otp": otp,
            }
        )

    monkeypatch.setattr(
        otp_service,
        "send_verification_email",
        fake_send_verification_email,
    )

    def override_get_db():
        with concurrent_session_factory() as db:
            yield db

    previous_override = app.dependency_overrides.get(get_db)

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client

    finally:
        if previous_override is None:
            app.dependency_overrides.pop(get_db, None)
        else:
            app.dependency_overrides[get_db] = previous_override


from backend.app.core.rate_limit import limiter


@pytest.fixture(autouse=True)
def isolate_legacy_rate_limits():
    test_url = os.environ.get("TONE_TEST_REDIS_URL")

    if not test_url:
        pytest.fail("Dedicated test Redis is required")

    if settings_redis_url() != test_url:
        pytest.fail("Unsafe rate limiter Redis configuration")

    limiter.reset()

    try:
        yield
    finally:
        limiter.reset()


def settings_redis_url():
    from backend.app.core.config import settings

    return str(settings.REDIS_URL)
