import { drawChart } from "./chart.js";

const DEFAULT_DISTRIBUTION = "ZeroInflatedLognormal";
// Starting values for the form only. Distributions not listed here start empty.
const STARTING_VALUES = { ZeroInflatedLognormal: { p: 0.9, mu: 3, sigma: 1.5 } };

const $ = (id) => document.getElementById(id);
let distributions = [];
let result = null;
let latestRequest = 0;

async function request(url, options) {
  let response;
  try {
    response = await fetch(url, options);
  } catch {
    throw new Error("Cannot reach the server. Check that it is running.");
  }
  const body = await response.json().catch(() => null);
  if (!response.ok) {
    const detail = body?.detail;
    throw new Error(typeof detail === "string" ? detail : `Request failed (${response.status}).`);
  }
  return body;
}

function showError(message) {
  $("error").textContent = message;
  $("error").hidden = !message;
}

const selected = () => distributions.find((d) => d.name === $("distribution").value);

function showForm() {
  const distribution = selected();
  $("description").textContent = distribution.description;
  $("parameters").replaceChildren(...distribution.parameters.map(({ name, description }) => {
    const row = document.createElement("div");
    row.className = "parameter";
    const label = document.createElement("label");
    label.htmlFor = `parameter-${name}`;
    label.textContent = name;
    const hint = document.createElement("p");
    hint.className = "hint";
    hint.id = `hint-${name}`;
    hint.textContent = description;
    const input = document.createElement("input");
    Object.assign(input, { id: label.htmlFor, name, type: "number", step: "any", required: true });
    input.value = STARTING_VALUES[distribution.name]?.[name] ?? "";
    input.setAttribute("aria-describedby", hint.id);
    row.append(label, hint, input);
    return row;
  }));
  showError("");
}

function showResult() {
  drawChart($("chart"), result.x, result.y);
  $("data").querySelector("tbody").replaceChildren(...result.x.map((x, i) => {
    const row = document.createElement("tr");
    for (const value of [x, result.y[i]]) {
      row.insertCell().textContent = String(Number(value.toPrecision(5)));
    }
    return row;
  }));
  $("data").hidden = false;
}

$("distribution").addEventListener("change", showForm);

$("form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const { name } = selected();
  const inputs = [...$("parameters").querySelectorAll("input")];
  const parameters = Object.fromEntries(inputs.map((i) => [i.name, i.valueAsNumber]));
  const id = ++latestRequest;
  showError("");
  $("build").disabled = true;
  $("chart").classList.add("loading");
  try {
    const data = await request(`/api/distributions/${encodeURIComponent(name)}/draw`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ parameters }),
    });
    if (id !== latestRequest) return;
    result = data;
    const values = Object.entries(parameters).map(([k, v]) => `${k} = ${v}`).join(", ");
    $("subtitle").textContent = `${name}: ${values}`;
    showResult();
  } catch (error) {
    showError(error.message);
  } finally {
    $("build").disabled = false;
    $("chart").classList.remove("loading");
  }
});

let width = 0;
new ResizeObserver(([entry]) => {
  if (result && entry.contentRect.width !== width) drawChart($("chart"), result.x, result.y);
  width = entry.contentRect.width;
}).observe($("chart"));

try {
  distributions = await request("/api/distributions");
  if (!distributions.length) throw new Error("The engine has no distributions yet.");
  $("distribution").replaceChildren(...distributions.map(({ name }) => new Option(name, name)));
  if (distributions.some((d) => d.name === DEFAULT_DISTRIBUTION)) {
    $("distribution").value = DEFAULT_DISTRIBUTION;
  }
  showForm();
  $("build").disabled = false;
} catch (error) {
  showError(error.message);
}
