import subprocess
import sys
from unittest.mock import Mock

import pytest
from sqlalchemy.engine import make_url

from e2e import docker_check


@pytest.fixture
def runner(monkeypatch: pytest.MonkeyPatch) -> Mock:
    monkeypatch.setattr(sys, "argv", ["docker_check.py"])
    run = Mock()
    monkeypatch.setattr(docker_check.subprocess, "run", run)
    return run


def scenario(
    pytest_code: int = 0, e2e_code: int = 0, pong: str = "PONG", host: str = "127.0.0.1"
):
    def run(args: list[str], **kwargs: object) -> subprocess.CompletedProcess:
        output = ""
        code = 0
        if "port" in args:
            output = f"{host}:{'35501' if args[-2] == 'postgres' else '35502'}"
        elif "psql" in args:
            output = "tone_neuron_test"
        elif "redis-cli" in args:
            output = pong
        elif args[0] == sys.executable:
            code = pytest_code if args[-1] == "pytest" else e2e_code
        return subprocess.CompletedProcess(args, code, output)

    return run


@pytest.mark.parametrize("pytest_code, e2e_code", [(0, 0), (1, 0), (0, 1)])
def test_runs_both_checks_and_propagates_failure(
    runner: Mock, pytest_code: int, e2e_code: int
) -> None:
    runner.side_effect = scenario(pytest_code, e2e_code)
    assert docker_check.main() == int(bool(pytest_code or e2e_code))
    calls = runner.call_args_list
    tests = [call for call in calls if call.args[0][0] == sys.executable]
    assert [call.args[0][1:] for call in tests] == [
        ["-m", "pytest"],
        ["e2e/real_user_e2e.py"],
    ]
    for call in tests:
        env = call.kwargs["env"]
        assert env["TONE_TEST_REDIS_URL"] == env["REDIS_URL"]
        assert env["REDIS_URL"] == "redis://127.0.0.1:35502/0"
        assert len(env["OTP_HASH_SECRET"]) >= 32
        assert env["POSTGRES_DB"] == "tone_neuron_test"
        assert env["POSTGRES_PORT"] == "35501"
        assert env["TEST_DATABASE_URL"]
        assert env["DATABASE_URL_OVERRIDE"] == env["TEST_DATABASE_URL"]
        database_url = make_url(env["TEST_DATABASE_URL"])
        assert database_url.get_backend_name() == "postgresql"
        assert database_url.database == env["POSTGRES_DB"]
        assert database_url.username == env["POSTGRES_USER"]
        assert database_url.password == env["POSTGRES_PASSWORD"]
        assert database_url.host == env["POSTGRES_HOST"]
        assert database_url.port == int(env["POSTGRES_PORT"])
        assert env["REDIS_URL"] == "redis://127.0.0.1:35502/0"
        assert calls[-1].args[0][-2:] == ["down", "--volumes"]
        assert calls[-1].args[0][3] == calls[0].args[0][3]
        assert calls[-1].args[0][3].startswith("tone-check-")


@pytest.mark.parametrize("failure", [{"pong": "ERR"}, {"host": "0.0.0.0"}])
def test_failed_probe_or_exposed_port_stops_tests_and_cleans_up(
    runner: Mock, failure: dict[str, str]
) -> None:
    runner.side_effect = scenario(**failure)
    with pytest.raises(RuntimeError):
        docker_check.main()
    assert all(call.args[0][0] != sys.executable for call in runner.call_args_list)
    assert runner.call_args.args[0][-2:] == ["down", "--volumes"]


def test_failed_start_cleans_up(runner: Mock) -> None:
    runner.side_effect = [
        Mock(stdout=""),
        Mock(),
        subprocess.CalledProcessError(1, "up"),
        Mock(stdout=""),
    ]
    with pytest.raises(subprocess.CalledProcessError):
        docker_check.main()
    assert runner.call_args.args[0][-2:] == ["down", "--volumes"]
