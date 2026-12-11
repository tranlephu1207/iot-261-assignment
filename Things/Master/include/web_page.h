#ifndef __WEB_PAGE_H__
#define __WEB_PAGE_H__

#include <Arduino.h>

// Served to clients of the Master's own access point, which has no internet:
// everything is inline and the fonts are whatever the client already has.
const char WEB_PAGE[] PROGMEM = R"HTML(<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Master · Bedroom</title>
<style>
:root {
  --paper: #f2ede2;
  --card: #fbf8f1;
  --ink: #1d1a16;
  --muted: #6f675a;
  --rule: #d8cfbd;
  --cool: #1f5f8b;
  --hold: #9a6a00;
  --hot: #b3261e;
  --on: #1f7a4d;
  --mono: ui-monospace, "SF Mono", Menlo, Consolas, monospace;
  --sans: ui-rounded, "Avenir Next", "Segoe UI", system-ui, sans-serif;
  --fast: 140ms;
}
* { box-sizing: border-box; }
body {
  margin: 0;
  background: var(--paper);
  color: var(--ink);
  font: 16px/1.45 var(--sans);
}
header, main, footer { max-width: 60rem; margin: 0 auto; padding: 0 1rem; }
header { padding-top: 2rem; padding-bottom: 1.25rem; border-bottom: 2px solid var(--ink); }
header p { margin: 0; font: 0.75rem var(--mono); letter-spacing: 0.14em; text-transform: uppercase; color: var(--muted); }
h1 { margin: 0.2rem 0 0; font-size: clamp(1.9rem, 1.2rem + 3.5vw, 3.4rem); line-height: 1; letter-spacing: -0.03em; }
#link { margin-top: 0.9rem; font: 0.8rem var(--mono); color: var(--muted); }
#link[data-state="error"] { color: var(--hot); font-weight: 700; }
main { display: grid; gap: 1rem; grid-template-columns: 1.35fr 1fr; padding-top: 1.5rem; padding-bottom: 2.5rem; }
article {
  background: var(--card);
  border: 1px solid var(--rule);
  border-top: 6px solid var(--muted);
  padding: 1.1rem 1.2rem 1.3rem;
  box-shadow: 0 1px 0 var(--rule), 0 14px 28px -22px rgba(29, 26, 22, 0.55);
}
article[data-band="cool"] { border-top-color: var(--cool); }
article[data-band="hold"] { border-top-color: var(--hold); }
article[data-band="hot"] { border-top-color: var(--hot); }
article[data-online="false"] { opacity: 0.62; }
.head { display: flex; justify-content: space-between; align-items: baseline; gap: 0.75rem; }
h2 { margin: 0; font-size: 1rem; letter-spacing: 0.02em; }
.status { font: 0.72rem var(--mono); letter-spacing: 0.1em; text-transform: uppercase; color: var(--muted); }
article[data-online="true"] .status { color: var(--on); }
.temp { margin: 0.9rem 0 0; font: 700 clamp(3rem, 2rem + 6vw, 5.5rem)/0.95 var(--mono); font-variant-numeric: tabular-nums; letter-spacing: -0.05em; }
article[data-band="cool"] .temp { color: var(--cool); }
article[data-band="hold"] .temp { color: var(--hold); }
article[data-band="hot"] .temp { color: var(--hot); }
.temp small { font-size: 0.32em; letter-spacing: 0; margin-left: 0.15em; color: var(--muted); }
.band { margin: 0.35rem 0 0; font-size: 0.85rem; color: var(--muted); min-height: 1.3em; }
dl { display: grid; grid-template-columns: auto 1fr; gap: 0.3rem 1rem; margin: 1.1rem 0 0; padding-top: 0.9rem; border-top: 1px dashed var(--rule); font-size: 0.9rem; }
dt { color: var(--muted); }
dd { margin: 0; font-family: var(--mono); font-variant-numeric: tabular-nums; text-align: right; }
.swatch { display: inline-block; width: 0.8em; height: 0.8em; margin-right: 0.4em; border: 1px solid var(--ink); border-radius: 50%; vertical-align: -0.05em; }
.controls { display: flex; flex-wrap: wrap; gap: 0.5rem; margin-top: 1.1rem; }
button {
  flex: 1 1 8rem;
  padding: 0.7rem 0.8rem;
  font: 600 0.9rem var(--sans);
  color: var(--ink);
  background: transparent;
  border: 1.5px solid var(--ink);
  border-radius: 2px;
  cursor: pointer;
  transition: transform var(--fast), background-color var(--fast), color var(--fast);
}
button:hover { background: var(--ink); color: var(--card); }
button:active { transform: translateY(2px); }
button:focus-visible { outline: 3px solid var(--cool); outline-offset: 2px; }
button[aria-pressed="true"] { background: var(--on); border-color: var(--on); color: #fff; }
button:disabled { opacity: 0.45; cursor: progress; }
footer { padding-bottom: 2rem; font: 0.75rem var(--mono); color: var(--muted); }
@media (max-width: 640px) { main { grid-template-columns: 1fr; } }
@media (prefers-reduced-motion: reduce) { button { transition: none; } }
</style>
</head>
<body>
<header>
  <p>Master YoloUNO · ESP-NOW</p>
  <h1>Bedroom</h1>
  <div id="link" role="status" aria-live="polite" data-state="idle">Connecting…</div>
</header>
<main id="nodes"></main>
<footer>Thresholds: above 30 °C is hot, below 29 °C is cool. Readings refresh every 2 s.</footer>

<template id="node-template">
  <article data-online="false" data-band="none">
    <div class="head"><h2></h2><span class="status">Offline</span></div>
    <p class="temp"><span class="value">--.-</span><small>°C</small></p>
    <p class="band"></p>
    <dl>
      <dt>Humidity</dt><dd class="humidity">--.- %</dd>
      <dt>Last packet</dt><dd class="age">none yet</dd>
      <dt>NeoPixel</dt><dd><span class="swatch"></span><span class="rgb">-</span></dd>
    </dl>
    <div class="controls">
      <button type="button" data-kind="LED" aria-pressed="false">LED</button>
      <button type="button" data-kind="NEO" aria-pressed="false">NeoPixel</button>
    </div>
  </article>
</template>

<script>
(function () {
  "use strict";

  var POLL_MS = 2000;
  var HOT_ABOVE = 30;
  var COOL_BELOW = 29;
  var NODE_LABELS = { 1: "Node 1 · DHT20", 2: "Node 2 · simulated data" };
  var BAND_TEXT = { hot: "Hot: the fan should be on", hold: "Hold band: the fan state does not change", cool: "Cool: the fan should be off", none: "" };

  var link = document.getElementById("link");
  var container = document.getElementById("nodes");
  var template = document.getElementById("node-template");
  var cards = {};

  function bandOf(node) {
    if (!node.hasReading) { return "none"; }
    if (node.temperature > HOT_ABOVE) { return "hot"; }
    if (node.temperature < COOL_BELOW) { return "cool"; }
    return "hold";
  }

  function setLink(state, text) {
    link.dataset.state = state;
    link.textContent = text;
  }

  function sendLed(nodeId, action, button) {
    button.disabled = true;
    var body = new URLSearchParams({ node: String(nodeId), action: action });
    fetch("/api/led", { method: "POST", body: body })
      .then(function (response) {
        return response.json().then(function (result) {
          if (!response.ok || !result.success) {
            throw new Error(result.error || "HTTP " + response.status);
          }
        });
      })
      .then(refresh)
      .catch(function (error) { setLink("error", "Command failed: " + error.message); })
      .finally(function () { button.disabled = false; });
  }

  function cardFor(nodeId) {
    if (cards[nodeId]) { return cards[nodeId]; }
    var card = template.content.firstElementChild.cloneNode(true);
    card.querySelector("h2").textContent = NODE_LABELS[nodeId] || "Node " + nodeId;
    card.querySelectorAll("button").forEach(function (button) {
      button.addEventListener("click", function () {
        var turnOn = button.getAttribute("aria-pressed") !== "true";
        sendLed(nodeId, button.dataset.kind + (turnOn ? "_ON" : "_OFF"), button);
      });
    });
    container.appendChild(card);
    cards[nodeId] = card;
    return card;
  }

  function renderNode(node) {
    var card = cardFor(node.id);
    var band = bandOf(node);
    var rgb = "rgb(" + node.rgb.join(",") + ")";

    card.dataset.online = String(node.online);
    card.dataset.band = band;
    card.querySelector(".status").textContent = node.online ? "Online" : "Offline";
    card.querySelector(".value").textContent = node.hasReading ? node.temperature.toFixed(1) : "--.-";
    card.querySelector(".band").textContent = node.online && !node.hasReading ? "Sensor cannot be read" : BAND_TEXT[band];
    card.querySelector(".humidity").textContent = node.hasReading ? node.humidity.toFixed(1) + " %" : "--.- %";
    card.querySelector(".age").textContent = node.online ? (node.ageMs / 1000).toFixed(1) + " s ago" : "none yet";
    card.querySelector(".rgb").textContent = node.neoOn ? node.rgb.join(", ") : "off";
    card.querySelector(".swatch").style.background = node.neoOn ? rgb : "transparent";
    card.querySelector('[data-kind="LED"]').setAttribute("aria-pressed", String(node.ledOn));
    card.querySelector('[data-kind="NEO"]').setAttribute("aria-pressed", String(node.neoOn));
  }

  function refresh() {
    return fetch("/api/state", { cache: "no-store" })
      .then(function (response) {
        if (!response.ok) { throw new Error("HTTP " + response.status); }
        return response.json();
      })
      .then(function (state) {
        state.nodes.forEach(renderNode);
        setLink("ok", "Master up for " + Math.round(state.uptimeMs / 1000) + " s");
      })
      .catch(function (error) { setLink("error", "Cannot read the Master: " + error.message); });
  }

  refresh();
  setInterval(refresh, POLL_MS);
})();
</script>
</body>
</html>
)HTML";

#endif //__WEB_PAGE_H__
