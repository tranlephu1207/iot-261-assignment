(function () {
  "use strict";

  const POLL_MS = 2000;
  const HOT_ABOVE = 30;
  const COOL_BELOW = 29;
  const BAND_TEXT = {
    hot: "Nóng: luật tự động sẽ bật quạt",
    hold: "Vùng giữ: quạt giữ nguyên",
    cool: "Mát: luật tự động sẽ tắt quạt",
    none: "",
  };
  const ERROR_TEXT = {
    adapter_timeout: "không module quạt nào trả lời",
    fan_unreachable: "không liên lạc được với quạt",
    superseded: "bị một lệnh mới hơn thay thế",
    busy: "module quạt đang bận",
  };
  const SOURCE_TEXT = { local: "giao diện này", remote: "CoreIOT" };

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
    return (ms / 1000).toFixed(1) + " s trước";
  }

  function onOff(value) {
    return value ? "bật" : "tắt";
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
    card.querySelector(".status").textContent = node.online ? "Trực tuyến" : "Mất kết nối";
    card.querySelector(".value").textContent = hasReading ? node.temperature.toFixed(1) : "--.-";
    card.querySelector(".band").textContent = BAND_TEXT[band];
    card.querySelector(".humidity").textContent = hasReading ? node.humidity.toFixed(1) + " %" : "--.- %";
    card.querySelector(".age").textContent = node.age_ms === null ? "chưa có" : seconds(node.age_ms);
    card.querySelector(".led").textContent = node.led_on === null ? "—" : onOff(node.led_on);
    card.dataset.anomaly = node.anomaly === null ? "unknown" : String(node.anomaly);
    card.querySelector(".ai").textContent = aiText(node);
  }

  function aiText(node) {
    if (node.anomaly === null) { return "chưa có"; }
    return (node.anomaly ? "BẤT THƯỜNG" : "bình thường") + " (" + node.score.toFixed(2) + ")";
  }

  function renderFan(fan) {
    const known = fan.fan_on !== null;
    fanPanel.dataset.online = String(fan.online);
    fanPanel.dataset.on = known ? String(fan.fan_on) : "unknown";
    fanState.textContent = known ? (fan.fan_on ? "BẬT" : "TẮT") : "—";
    fanStatus.textContent = fan.online ? "Trực tuyến" : "Mất kết nối";
    fanAge.textContent = fan.age_ms === null ? "Chưa có báo cáo từ quạt" : "Báo cáo cuối " + seconds(fan.age_ms);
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
      return { text: "Lệnh " + onOff(event.on) + " quạt từ " + (SOURCE_TEXT[event.source] || event.source) };
    }
    if (event.kind === "result") {
      return event.success
        ? { text: "Quạt xác nhận lệnh", tone: "good" }
        : { text: "Lệnh thất bại: " + errorText(event.error), tone: "bad" };
    }
    if (event.kind === "anomaly") {
      return { text: "AI phát hiện số đo bất thường tại " + event.device, tone: "bad" };
    }
    if (event.kind === "fan") {
      return { text: "Quạt chuyển sang " + onOff(event.fan_on) };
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
      time.textContent = when.toLocaleTimeString("vi-VN", { hour12: false });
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
      setLink("ok", "Đang đọc bus nội bộ · cập nhật mỗi " + POLL_MS / 1000 + " giây");
    } catch (error) {
      setLink("error", "Không đọc được gateway: " + error.message);
    }
  }

  async function sendFan(on) {
    fanButtons.forEach(function (button) { button.disabled = true; });
    setResult("pending", "Đang gửi lệnh " + onOff(on) + "…");
    try {
      const response = await fetch("/api/fan", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ on: on }),
      });
      const data = await readEnvelope(response);
      setResult("ok", "Quạt đã " + onOff(data.fan_on));
    } catch (error) {
      setResult("error", "Lệnh thất bại: " + errorText(error.message));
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
