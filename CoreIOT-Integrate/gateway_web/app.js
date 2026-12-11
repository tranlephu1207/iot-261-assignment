const byId = id => document.getElementById(id);
const entries = byId("entries");
const filters = [...document.querySelectorAll("[data-filter]")];
let selected = "all";
let snapshot;
let signature;
let busy = false;
let requestVersion = 0;
const number = new Intl.NumberFormat("en-US",{ maximumFractionDigits: 2 });

function notify(message) {
  byId("notice").textContent = message;
  byId("notice").hidden = !message;
}

function eventRow(event, openIds) {
  const row = document.createElement("details");
  row.className = "event " + event.direction;
  row.dataset.id = event.id;
  row.open = openIds.has(String(event.id));
  const title = document.createElement("summary");
  for (const [tag, name, text] of [
    ["time", "", event.time],
    ["span", "tag", {tx: "↗ Sent", rx: "↙ Received", error: "Error", system: "System"}[event.direction]],
    ["span", "topic", event.label],
  ]) {
    const element = document.createElement(tag);
    element.className = name;
    element.textContent = text;
    title.append(element);
  }
  const details = document.createElement("span");
  details.className = "row-meta";
  if (event.mode === "preview") {
    const badge = document.createElement("span");
    badge.className = "mode-tag";
    badge.textContent = "Simulated";
    details.append(badge);
  }
  if (event.payload !== null) {
    const arrow = document.createElement("span");
    arrow.className = "expand-arrow";
    arrow.setAttribute("aria-hidden", "true");
    arrow.textContent = "›";
    details.append(arrow);
  }
  title.append(details);
  row.append(title);
  if (event.payload !== null) {
    const payload = document.createElement("pre");
    payload.textContent = JSON.stringify(event.payload, null, 2);
    row.append(payload);
  }
  return row;
}

function render() {
  if (!snapshot) return;
  const {mode, status, fan_on: fanOn, last_sample: lastSample, events} = snapshot;
  const connected = status === "connected";
  const label = {
    offline: "Not connected", connecting: "Connecting", error: "Connection refused",
    connected: mode === "preview" ? "Local simulation" : "MQTT connected",
  }[status];
  byId("connection-status").textContent = label;
  byId("connection-status").dataset.active = connected;
  byId("connection-status").dataset.status = status;
  byId("connection-status").dataset.mode = mode;
  byId("send").disabled = !connected || busy;
  byId("disconnect").hidden = mode === "idle";
  byId("fan").textContent = fanOn === null ? "—" : fanOn ? "ON" : "OFF";
  byId("fan").dataset.on = fanOn === true;
  for (const key of ["temperature", "humidity", "pm25"]) {
    byId("latest-" + key).textContent = lastSample ? number.format(lastSample[key]) : "—";
  }
  byId("journal-mode").textContent = {
    idle: "Start the simulation or connect to CoreIOT.",
    preview: "Messages simulated on this machine. Click a row to see its JSON.",
    live: "Sent means the message was queued to MQTT. Click a row to see its JSON.",
  }[mode];
  const packets = events.filter(event => event.direction === "tx" || event.direction === "rx");
  for (const direction of ["tx", "rx"]) {
    byId(direction + "-count").textContent = packets.filter(event => event.direction === direction && event.mode === mode).length;
  }
  byId("count").textContent = packets.length + (packets.length === 1 ? " message" : " messages");
  const nextSignature = selected + ":" + events.at(-1)?.id;
  if (signature === nextSignature) return;
  signature = nextSignature;
  const wasAtTop = entries.scrollTop < 8;
  const openIds = new Set([...entries.querySelectorAll("details[open]")].map(row => row.dataset.id));
  const rows = events.filter(event => selected === "all" ||
    event.direction === selected || (selected === "system" && event.direction === "error")).reverse();
  if (!rows.length) {
    const empty = document.createElement("div");
    empty.className = "empty";
    const symbol = document.createElement("span");
    symbol.setAttribute("aria-hidden", "true");
    symbol.textContent = "›_";
    const label = document.createElement("strong");
    label.textContent = selected === "all" ? "No messages yet" : "No messages match this filter";
    empty.append(symbol, label);
    entries.replaceChildren(empty);
  } else {
    entries.replaceChildren(...rows.map(event => eventRow(event, openIds)));
  }
  if (wasAtTop) entries.scrollTop = 0;
}

async function refresh() {
  const version = ++requestVersion;
  try {
    const response = await fetch("/api/state");
    if (!response.ok) throw new Error();
    const next = await response.json();
    if (version !== requestVersion) return;
    snapshot = next;
    render();
  } catch {
    if (version === requestVersion) notify("Lost the connection to the Python server. Check the Terminal.");
  }
}

async function post(path, body) {
  if (busy) return;
  busy = true;
  notify("");
  render();
  try {
    const response = await fetch("/api/" + path, {
      method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(body),
    });
    const result = await response.json();
    if (!response.ok) throw new Error(result.error);
    if (path === "connect" && body.mode === "live") byId("token").value = "";
  } catch (error) {
    notify(error.message || "Could not reach the Python server.");
  } finally {
    busy = false;
    await refresh();
  }
}

byId("connect").addEventListener("submit", event => {
  event.preventDefault();
  post("connect", {
    mode: "live", token: byId("token").value, host: byId("host").value,
    port: Number(byId("port").value), tls: byId("tls").checked,
  });
});
byId("tls").addEventListener("change", () => {
  if (["1883", "8883"].includes(byId("port").value)) byId("port").value = byId("tls").checked ? "8883" : "1883";
});
byId("preview").addEventListener("click", () => post("connect", {mode: "preview"}));
byId("disconnect").addEventListener("click", () => post("disconnect", {}));
byId("telemetry").addEventListener("submit", event => {
  event.preventDefault();
  post("send", Object.fromEntries(["temperature", "humidity", "pm25"].map(key => [key, byId(key).value])));
});
for (const button of document.querySelectorAll("[data-temperature]")) {
  button.addEventListener("click", () => { byId("temperature").value = button.dataset.temperature; });
}
for (const button of filters) {
  button.addEventListener("click", () => {
    selected = button.dataset.filter;
    for (const item of filters) item.setAttribute("aria-pressed", String(item === button));
    render();
  });
}
refresh();
setInterval(refresh, 800);
