import os
import secrets
import subprocess
import sys
from pathlib import Path
from urllib.parse import quote_plus

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    project = "tone-check-" + secrets.token_hex(6)
    password = secrets.token_urlsafe(32)

    env = dict(
        os.environ,
        TONE_TEST_DB_PASSWORD=password,
    )

    base = [
        "docker",
        "compose",
        "-p",
        project,
        "-f",
        "compose.test.yaml",
    ]

    def compose(*args: str, capture: bool = False) -> str:
        result = subprocess.run(
            [*base, *args],
            cwd=ROOT,
            env=env,
            check=True,
            text=True,
            stdout=subprocess.PIPE if capture else None,
        )

        return (result.stdout or "").strip()

    def port(service: str, internal: int) -> str:
        address = compose(
            "port",
            service,
            str(internal),
            capture=True,
        )

        host, _, value = address.rpartition(":")

        if (
            host != "127.0.0.1"
            or not value.isdecimal()
            or not 0 < int(value) <= 65535
        ):
            raise RuntimeError(
                f"Unexpected port mapping for {service}"
            )

        return value

    compose("config", "--quiet")

    if sys.argv[1:] == ["--config-only"]:
        print("Docker Compose configuration is valid. No services started.")
        return 0

    if sys.argv[1:]:
        raise SystemExit(
            "Usage: python e2e/docker_check.py [--config-only]"
        )

    subprocess.run(
        ["docker", "info", "--format", "{{.ServerVersion}}"],
        check=True,
    )

    print(
        f"Starting PostgreSQL and Redis for {project}",
        flush=True,
    )

    try:
        compose(
            "up",
            "-d",
            "--wait",
            "--wait-timeout",
            "90",
            "postgres",
            "redis",
        )

        compose("ps")

        db = compose(
            "exec",
            "-T",
            "postgres",
            "psql",
            "-U",
            "tone_neuron",
            "-d",
            "tone_neuron_test",
            "-Atc",
            "SELECT current_database()",
            capture=True,
        )

        pong = compose(
            "exec",
            "-T",
            "redis",
            "redis-cli",
            "ping",
            capture=True,
        )

        if db != "tone_neuron_test" or pong != "PONG":
            raise RuntimeError(
                "Container readiness probes failed"
            )

        postgres_port = port("postgres", 5432)
        redis_port = port("redis", 6379)

        database_url = (
            "postgresql+psycopg://"
            f"tone_neuron:{quote_plus(password)}"
            f"@127.0.0.1:{postgres_port}/{db}"
        )

        redis_url = (
            f"redis://127.0.0.1:{redis_port}/0"
        )

        test_env = dict(
            os.environ,
            POSTGRES_USER="tone_neuron",
            POSTGRES_PASSWORD=password,
            POSTGRES_HOST="127.0.0.1",
            POSTGRES_PORT=postgres_port,
            POSTGRES_DB=db,
            TEST_DATABASE_URL=database_url,
            DATABASE_URL_OVERRIDE=database_url,
            REDIS_URL=redis_url,
            JWT_SECRET_KEY=secrets.token_urlsafe(48),
            ML_SERVICE_API_KEY=secrets.token_urlsafe(32),
            BREVO_API_KEY=secrets.token_urlsafe(32),
            EMAIL_FROM="tests@example.org",
            COACH_LLM_URL="",
        )

        print(
            "PostgreSQL SELECT and Redis PING passed.",
            flush=True,
        )

        print(
            f"PostgreSQL test port: {postgres_port}",
            flush=True,
        )

        print(
            f"Redis test port: {redis_port}",
            flush=True,
        )

        print(
            f"Test database: {db}",
            flush=True,
        )

        results = []

        for args in (
            ["-m", "pytest"],
            ["e2e/real_user_e2e.py"],
        ):
            print(
                "Running python",
                *args,
                flush=True,
            )

            result = subprocess.run(
                [sys.executable, *args],
                cwd=ROOT,
                env=test_env,
                check=False,
            )

            results.append(result.returncode)

        print(
            f"pytest exit {results[0]}, E2E exit {results[1]}",
            flush=True,
        )

        return int(any(results))

    finally:
        compose("down", "--volumes")


if __name__ == "__main__":
    try:
        raise SystemExit(main())

    except (
        OSError,
        subprocess.CalledProcessError,
        RuntimeError,
    ) as exc:
        print(
            f"Docker check failed: {exc}",
            file=sys.stderr,
        )

        raise SystemExit(1)