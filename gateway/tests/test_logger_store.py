import pytest

from logger.store import BusLog


NOW = 1_900_000_000_000


@pytest.fixture
def log(tmp_path):
    with BusLog(tmp_path / "data" / "bus.sqlite3") as bus_log:
        yield bus_log


def test_creates_the_database_folder(tmp_path):
    path = tmp_path / "nested" / "bus.sqlite3"

    with BusLog(path):
        pass

    assert path.exists()


def test_readings_return_one_topic_in_arrival_order(log):
    log.append(NOW, "iot/env-02/telemetry", {"temperature": 26.5, "humidity": 65.1})
    log.append(NOW + 1, "iot/env-01/telemetry", {"temperature": 30.0, "humidity": 60.0})
    log.append(NOW + 2, "iot/env-02/telemetry", {"temperature": 48.5, "humidity": 22.1})
    log.commit()

    assert log.readings("iot/env-02/telemetry") == [
        (NOW, {"temperature": 26.5, "humidity": 65.1}),
        (NOW + 2, {"temperature": 48.5, "humidity": 22.1}),
    ]


def test_count_covers_every_topic(log):
    log.append(NOW, "iot/env-02/telemetry", {"temperature": 26.5, "humidity": 65.1})
    log.append(NOW, "sys/serial-bridge/status", {"status": "online"})

    assert log.count() == 2


def test_rows_survive_reopening(tmp_path):
    path = tmp_path / "bus.sqlite3"
    with BusLog(path) as first:
        first.append(NOW, "iot/fan-01/telemetry", {"fan_on": True})
        first.commit()

    with BusLog(path) as second:
        assert second.readings("iot/fan-01/telemetry") == [(NOW, {"fan_on": True})]


def test_uncommitted_rows_are_saved_on_close(tmp_path):
    path = tmp_path / "bus.sqlite3"
    with BusLog(path) as first:
        first.append(NOW, "iot/fan-01/telemetry", {"fan_on": False})

    with BusLog(path) as second:
        assert second.count() == 1
