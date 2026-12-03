"""Names of the AI result fields, shared by the engine that writes them and the page that reads them."""


def _field(device_id: str, suffix: str) -> str:
    return f"{device_id.replace('-', '_')}_{suffix}"


def anomaly_key(device_id: str) -> str:
    return _field(device_id, "anomaly")


def score_key(device_id: str) -> str:
    return _field(device_id, "score")
