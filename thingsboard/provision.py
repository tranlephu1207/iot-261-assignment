"""Recreate the CoreIOT setup (rule chain, profile, devices, dashboard) on a local ThingsBoard."""
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

EXPORTS = Path(__file__).resolve().parent.parent / "CoreIOT-Integrate"
BASE_URL = os.getenv("TB_URL", "http://127.0.0.1:8090")
RULE_CHAIN_FILE = EXPORTS / "room_environment_rule_chain.json"
DASHBOARD_FILE = EXPORTS / "dashboard_room_monitor.json"
PROFILE_NAME = "BTL Room Environment"
GATEWAY_NAME = "BTL Room Gateway"
PROFILED_DEVICE = "Room-Environment"
CHILD_DEVICES = ("Room-Environment", "Room-Environment-2", "Room-Fan", "Room-AI")


class Api:
    def __init__(self, base_url):
        self.base_url = base_url
        self.token = None

    def call(self, method, path, body=None):
        request = urllib.request.Request(
            self.base_url + path,
            method=method,
            data=None if body is None else json.dumps(body).encode(),
            headers={"Content-Type": "application/json"},
        )
        if self.token:
            request.add_header("X-Authorization", "Bearer " + self.token)
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                text = response.read().decode()
        except urllib.error.HTTPError as error:
            detail = error.read().decode()[:300]
            raise SystemExit(f"{method} {path} failed: HTTP {error.code} {detail}")
        except urllib.error.URLError as error:
            raise SystemExit(f"Cannot reach ThingsBoard at {self.base_url}: {error.reason}")
        return json.loads(text) if text else None

    def login(self, username, password):
        self.token = self.call("POST", "/api/auth/login", {"username": username, "password": password})["token"]

    def find(self, path, name):
        query = urllib.parse.urlencode({"pageSize": 100, "page": 0, "textSearch": name})
        page = self.call("GET", f"{path}?{query}")
        return next((item for item in page["data"] if item.get("name", item.get("title")) == name), None)


def ensure_rule_chain(api):
    export = json.loads(RULE_CHAIN_FILE.read_text(encoding="utf-8"))
    name = export["ruleChain"]["name"]
    existing = api.find("/api/ruleChains", name)
    if existing:
        return existing["id"], False
    chain = api.call("POST", "/api/ruleChain", {"name": name, "type": "CORE"})
    # The export carries the version counter of the server it came from; a
    # mismatch with the new chain's own counter is rejected as a conflict.
    metadata = {**export["metadata"], "ruleChainId": chain["id"], "version": chain.get("version")}
    api.call("POST", "/api/ruleChain/metadata", metadata)
    return chain["id"], True


def ensure_profile(api, rule_chain_id):
    existing = api.find("/api/deviceProfiles", PROFILE_NAME)
    if existing:
        return existing["id"], False
    profile = api.call("POST", "/api/deviceProfile", {
        "name": PROFILE_NAME,
        "type": "DEFAULT",
        "transportType": "DEFAULT",
        "defaultRuleChainId": rule_chain_id,
        "profileData": {
            "configuration": {"type": "DEFAULT"},
            "transportConfiguration": {"type": "DEFAULT"},
        },
    })
    return profile["id"], True


def ensure_device(api, name, profile_id=None, gateway=False):
    existing = api.find("/api/tenant/devices", name)
    if existing:
        return existing["id"], False
    device = {"name": name}
    if profile_id:
        device["deviceProfileId"] = profile_id
    if gateway:
        device["additionalInfo"] = {"gateway": True, "overwriteActivityTime": True}
    return api.call("POST", "/api/device", device)["id"], True


def ensure_dashboard(api):
    export = json.loads(DASHBOARD_FILE.read_text(encoding="utf-8"))
    existing = api.find("/api/tenant/dashboards", export["title"])
    if existing:
        return existing["id"], False
    dashboard = api.call("POST", "/api/dashboard", {
        "title": export["title"],
        "configuration": export["configuration"],
    })
    return dashboard["id"], True


def report(kind, name, created):
    print(f'{"created" if created else "exists "}  {kind}: {name}')


def main():
    api = Api(BASE_URL)
    api.login(os.getenv("TB_USERNAME", "tenant@thingsboard.org"), os.getenv("TB_PASSWORD", "tenant"))

    rule_chain_id, created = ensure_rule_chain(api)
    report("rule chain", PROFILE_NAME, created)
    profile_id, created = ensure_profile(api, rule_chain_id)
    report("device profile", PROFILE_NAME, created)
    for name in CHILD_DEVICES:
        _, created = ensure_device(api, name, profile_id if name == PROFILED_DEVICE else None)
        report("device", name, created)
    gateway_id, created = ensure_device(api, GATEWAY_NAME, gateway=True)
    report("gateway", GATEWAY_NAME, created)
    dashboard_id, created = ensure_dashboard(api)
    report("dashboard", dashboard_id["id"], created)

    credentials = api.call("GET", f'/api/device/{gateway_id["id"]}/credentials')
    if "--show-token" in sys.argv:
        print(credentials["credentialsId"])
    else:
        print("Gateway token hidden; rerun with --show-token to print it.")


if __name__ == "__main__":
    main()
