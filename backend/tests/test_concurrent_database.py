from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

from sqlalchemy import text


def test_independent_concurrent_sessions(
    concurrent_session_factory,
):
    workers = 4
    barrier = Barrier(workers, timeout=15)

    def execute():
        with concurrent_session_factory() as db:
            connection_id = db.execute(
                text("SELECT pg_backend_pid()")
            ).scalar_one()

            barrier.wait()

            database_name = db.execute(
                text("SELECT current_database()")
            ).scalar_one()

            return connection_id, database_name

    with ThreadPoolExecutor(max_workers=workers) as executor:
        results = list(
            executor.map(lambda _: execute(), range(workers))
        )

    assert len({result[0] for result in results}) == workers

    assert all(
        result[1] == "tone_neuron_test"
        for result in results
    )


def test_concurrent_sessions_are_distinct(
    concurrent_session_factory,
):
    with concurrent_session_factory() as first:
        with concurrent_session_factory() as second:
            assert first is not second
            assert first.connection() is not second.connection()
