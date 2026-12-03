(function () {
  "use strict";

  const POLL_MS = 2000;
  const HOT_ABOVE = 30;
  const COOL_BELOW = 29;
  const BAND_TEXT = {
    hot: "Hot: the automatic rule will turn the fan on",
    hold: "Hold band: the fan stays as it is",
    cool: "Cool: the automatic rule will turn the fan off",
    none: "",
  };
  const ERROR_TEXT = {
    adapter_timeout: "no fan module answered",
    fan_unreachable: "the fan could not be reached",
    superseded: "replaced by a newer command",
    busy: "the fan module is busy",
  };
  const SOURCE_TEXT = { local: "this page", remote: "CoreIOT" };

  const link = document.getElementById("link");
  const fanPanel = document.querySelector(".fan");
  const fanState = document.getElementById("fan-state");
  const fanStatus = document.getElementById("fan-status");
  const fanAge = document.getElementById("fan-age");
  const fanResult = document.getElementById("fan-result");
  const fanButtons = Array.from(fanPanel.querySelectorAll("button"));
  const nodesBox = document.getElementById("nodes");
  const nodeTemplate = document.getElementById("node-template");
  const modulesList = document.getElementById("modules");
  const modulesEmpty = document.getElementById("modules-empty");
  const eventsList = document.getElementById("events");
  const eventsEmpty = document.getElementById("events-empty");
  const nodeCards = new Map();

  function seconds(ms) {
    return (ms / 1000).toFixed(1) + " s ago";
  }

  function onOff(value) {
    return value ? "on" : "off";
  }

  function errorText(code) {
    return ERROR_TEXT[code] || code;
  }

  function setLink(state, text) {
    link.dataset.state = state;
    link.textContent = text;
  }

  function setResult(state, text) {
    fanResult.dataset.state = state;
    fanResult.textContent = text;
  }

  function bandOf(node) {
    if (!node.online || node.temperature === null) { return "none"; }
    if (node.temperature > HOT_ABOVE) { return "hot"; }
    if (node.temperature < COOL_BELOW) { return "cool"; }
    return "hold";
  }

  function cardFor(nodeId) {
    const existing = nodeCards.get(nodeId);
    if (existing) { return existing; }
    const card = nodeTemplate.content.firstElementChild.cloneNode(true);
    card.querySelector("h3").textContent = nodeId;
    nodesBox.appendChild(card);
    nodeCards.set(nodeId, card);
    return card;
  }

  function renderNode(node) {
    const card = cardFor(node.id);
    const band = bandOf(node);
    const hasReading = node.temperature !== null;

    card.dataset.online = String(node.online);
    card.dataset.band = band;
    card.querySelector(".status").textContent = node.online ? "Online" : "Offline";
    card.querySelector(".value").textContent = hasReading ? node.temperature.toFixed(1) : "--.-";
    card.querySelector(".band").textContent = BAND_TEXT[band];
    card.querySelector(".humidity").textContent = hasReading ? node.humidity.toFixed(1) + " %" : "--.- %";
    card.querySelector(".age").textContent = node.age_ms === null ? "none yet" : seconds(node.age_ms);
    card.querySelector(".led").textContent = node.led_on === null ? "—" : onOff(node.led_on);
    card.dataset.anomaly = node.anomaly === null ? "unknown" : String(node.anomaly);
    card.querySelector(".ai").textContent = aiText(node);
    card.dataset.edge = node.edge_anomaly === null ? "unknown" : String(node.edge_anomaly);
    card.querySelector(".edge").textContent = edgeText(node);
  }

  function edgeText(node) {
    if (node.edge_anomaly === null) { return "—"; }
    return (node.edge_anomaly ? "ANOMALY" : "normal") + " (" + node.edge_score.toFixed(2) + ")";
  }

  function aiText(node) {
    if (node.anomaly === null) { return "none yet"; }
    return (node.anomaly ? "ANOMALY" : "normal") +" (" + node.score.toFixed(2) + ")";
  }

  function renderFan(fan) {
    const known = fan.fan_on !== null;
    fanPanel.dataset.online = String(fan.online);
    fanPanel.dataset.on = known ? String(fan.fan_on) : "unknown";
    fanState.textContent = known ? (fan.fan_on ? "ON" : "OFF") : "—";
    fanStatus.textContent = fan.online ? "Online" : "Offline";
    fanAge.textContent = fan.age_ms === null ? "No report from the fan yet" : "Last report " + seconds(fan.age_ms);
    fanButtons.forEach(function (button) {
      button.setAttribute("aria-pressed", String(known && String(fan.fan_on) === button.dataset.on));
    });
  }

  function renderModules(modules) {
    modulesEmpty.hidden = modules.length > 0;
    modulesList.replaceChildren(...modules.map(function (module) {
      const item = document.createElement("li");
      const name = document.createElement("span");
      const status = document.createElement("span");
      item.dataset.status = module.status;
      name.textContent = module.name;
      status.textContent = module.status;
      item.append(name, status);
      return item;
    }));
  }

  function describe(event) {
    if (event.kind === "command") {
      return { text: "Fan " + onOff(event.on) + " command from " + (SOURCE_TEXT[event.source] || event.source) };
    }
    if (event.kind === "result") {
      return event.success
        ? { text: "Fan confirmed the command", tone: "good" }
        : { text: "Command failed: " + errorText(event.error), tone: "bad" };
    }
    if (event.kind === "anomaly") {
      return { text: "AI flagged an anomalous reading on " + event.device, tone: "bad" };
    }
    if (event.kind === "edge_anomaly") {
      return { text: "On-device model flagged an anomalous reading on " + event.device, tone: "bad" };
    }
    if (event.kind === "fan") {
      return { text: "Fan switched " + onOff(event.fan_on) };
    }
    return { text: "Module " + event.module + " " + event.status, tone: event.status === "online" ? "good" : "bad" };
  }

  function renderEvents(events) {
    eventsEmpty.hidden = events.length > 0;
    eventsList.replaceChildren(...events.map(function (event) {
      const item = document.createElement("li");
      const time = document.createElement("time");
      const text = document.createElement("span");
      const described = describe(event);
      const when = new Date(event.ts);
      time.dateTime = when.toISOString();
      time.textContent = when.toLocaleTimeString("en-GB",{ hour12: false });
      text.textContent = described.text;
      item.dataset.tone = described.tone || "plain";
      item.append(time, text);
      return item;
    }));
  }

  async function readEnvelope(response) {
    const body = await response.json();
    if (!body.success) { throw new Error(body.error || "HTTP " + response.status); }
    return body.data;
  }

  async function refresh() {
    try {
      const state = await readEnvelope(await fetch("/api/state", { cache: "no-store" }));
      state.nodes.forEach(renderNode);
      renderFan(state.fan);
      renderModules(state.modules);
      renderEvents(state.events);
      setLink("ok", "Reading the local bus · refreshed every " + POLL_MS / 1000 + " s");
    } catch (error) {
      setLink("error", "Cannot read the gateway: " + error.message);
    }
  }

  async function sendFan(on) {
    fanButtons.forEach(function (button) { button.disabled = true; });
    setResult("pending", "Sending fan " + onOff(on) + " command…");
    try {
      const response = await fetch("/api/fan", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ on: on }),
      });
      const data = await readEnvelope(response);
      setResult("ok", "Fan is now " + onOff(data.fan_on));
    } catch (error) {
      setResult("error", "Command failed: " + errorText(error.message));
    } finally {
      fanButtons.forEach(function (button) { button.disabled = false; });
      refresh();
    }
  }

  fanButtons.forEach(function (button) {
    button.addEventListener("click", function () { sendFan(button.dataset.on === "true"); });
  });

  refresh();
  setInterval(refresh, POLL_MS);
})();
