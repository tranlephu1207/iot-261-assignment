import json

import pytest

from cloud_connector import Outbox, merge_telemetry

TOPIC = "v1/gateway/telemetry"


def sample(device, ts, temperature):
    return {device: [{"ts": ts, "values": {"temperature": temperature}}]}


@pytest.fixture
def outbox(tmp_path):
    box = Outbox(tmp_path / "outbox.sqlite3", max_rows=100)
    yield box
    box.close()


def test_merge_keeps_every_sample_grouped_by_device_in_order():
    payloads = [
        json.dumps(sample("Room-Environment", 1, 28.0)),
        json.dumps(sample("Room-AI", 2, 0.0)),
        json.dumps(sample("Room-Environment", 3, 28.5)),
    ]

    merged = json.loads(merge_telemetry(payloads))

    assert [s["ts"] for s in merged["Room-Environment"]] == [1, 3]
    assert [s["ts"] for s in merged["Room-AI"]] == [2]


def test_batch_returns_oldest_rows_up_to_the_limit(outbox):
    for ts in range(5):
        outbox.append(TOPIC, sample("Room-Environment", ts, 28.0))

    ids, topic, payloads = outbox.batch(3)

    assert topic == TOPIC
    assert len(ids) == 3
    assert [json.loads(p)["Room-Environment"][0]["ts"] for p in payloads] == [0, 1, 2]


def test_batch_is_none_when_the_outbox_is_empty(outbox):
    assert outbox.batch(3) is None


def test_batch_stops_where_the_topic_changes(outbox):
    outbox.append(TOPIC, sample("Room-Environment", 0, 28.0))
    outbox.append("v1/gateway/other", sample("Room-Environment", 1, 28.0))
    outbox.append(TOPIC, sample("Room-Environment", 2, 28.0))

    ids, topic, _payloads = outbox.batch(10)

    assert topic == TOPIC
    assert len(ids) == 1


def test_remove_deletes_only_the_acknowledged_rows(outbox):
    for ts in range(5):
        outbox.append(TOPIC, sample("Room-Environment", ts, 28.0))
    ids, _topic, _payloads = outbox.batch(3)

    outbox.remove(ids)

    _ids, _topic, payloads = outbox.batch(10)
    assert [json.loads(p)["Room-Environment"][0]["ts"] for p in payloads] == [3, 4]
