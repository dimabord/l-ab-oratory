const SVG = "http://www.w3.org/2000/svg";
const MARGIN = { top: 12, right: 16, bottom: 28, left: 60 };

function node(tag, attributes, text) {
  const element = document.createElementNS(SVG, tag);
  for (const [key, value] of Object.entries(attributes)) element.setAttribute(key, value);
  if (text !== undefined) element.textContent = text;
  return element;
}

function ticks(min, max, count) {
  const rough = (max - min) / count;
  const power = 10 ** Math.floor(Math.log10(rough));
  const step = [1, 2, 5, 10].find((m) => m * power >= rough) * power;
  const result = [];
  for (let i = Math.ceil(min / step); i * step <= max + step * 1e-9; i++) result.push(i * step);
  return result;
}

const format = (v) => (v !== 0 && Math.abs(v) < 1e-4
  ? v.toExponential(1)
  : v.toLocaleString("en", { maximumSignificantDigits: 4 }));

/** Draw a density curve with a crosshair. Arrow keys move the crosshair too. */
export function drawChart(container, xs, ys) {
  const width = container.clientWidth;
  const height = container.clientHeight;
  const right = width - MARGIN.right;
  const bottom = height - MARGIN.bottom;
  const minX = xs[0];
  const maxX = xs.at(-1) > minX ? xs.at(-1) : minX + 1;
  const maxY = ys.reduce((a, b) => Math.max(a, b), 0) || 1;
  const px = (x) => MARGIN.left + ((x - minX) / (maxX - minX)) * (right - MARGIN.left);
  const py = (y) => bottom - (y / maxY) * (bottom - MARGIN.top);

  const svg = node("svg", {
    viewBox: `0 0 ${width} ${height}`, tabindex: 0, role: "img",
    "aria-label": "Density curve. Use the arrow keys to read values.",
  });
  for (const t of ticks(0, maxY, 5)) {
    svg.append(
      node("line", { class: "grid", x1: MARGIN.left, x2: right, y1: py(t), y2: py(t) }),
      node("text", { class: "tick", x: MARGIN.left - 8, y: py(t) + 4, "text-anchor": "end" }, format(t)),
    );
  }
  for (const t of ticks(minX, maxX, Math.max(2, Math.floor(width / 110)))) {
    svg.append(node("text", { class: "tick", x: px(t), y: height - 8, "text-anchor": "middle" }, format(t)));
  }
  const line = xs.map((x, i) => `${i ? "L" : "M"}${px(x).toFixed(1)},${py(ys[i]).toFixed(1)}`).join("");
  svg.append(
    node("path", { class: "area", d: `${line}L${px(xs.at(-1))},${bottom}L${px(minX)},${bottom}Z` }),
    node("line", { class: "baseline", x1: MARGIN.left, x2: right, y1: bottom, y2: bottom }),
    node("path", { class: "curve", d: line }),
  );

  const hair = node("line", { class: "hair", y1: MARGIN.top, y2: bottom });
  const dot = node("circle", { class: "dot", r: 5 });
  const cursor = node("g", { visibility: "hidden" });
  cursor.append(hair, dot);
  svg.append(cursor);

  const tooltip = document.createElement("div");
  tooltip.className = "tooltip";
  tooltip.hidden = true;
  const density = document.createElement("strong");
  const value = document.createElement("span");
  tooltip.append(density, value);

  let index = 0;
  function show(i) {
    index = Math.min(xs.length - 1, Math.max(0, i));
    const x = px(xs[index]);
    hair.setAttribute("x1", x);
    hair.setAttribute("x2", x);
    dot.setAttribute("cx", x);
    dot.setAttribute("cy", py(ys[index]));
    cursor.setAttribute("visibility", "visible");
    density.textContent = `Density ${format(ys[index])}`;
    value.textContent = `Value ${format(xs[index])}`;
    tooltip.hidden = false;
    const flip = x + 12 + tooltip.offsetWidth > width;
    tooltip.style.left = `${flip ? x - 12 - tooltip.offsetWidth : x + 12}px`;
  }
  function hide() {
    cursor.setAttribute("visibility", "hidden");
    tooltip.hidden = true;
  }

  svg.addEventListener("pointermove", (event) => {
    const position = event.clientX - svg.getBoundingClientRect().left;
    const target = minX + ((position - MARGIN.left) / (right - MARGIN.left)) * (maxX - minX);
    let low = 0;
    let high = xs.length - 1;
    while (low < high) {
      const middle = (low + high) >> 1;
      if (xs[middle] < target) low = middle + 1; else high = middle;
    }
    show(low > 0 && target - xs[low - 1] < xs[low] - target ? low - 1 : low);
  });
  svg.addEventListener("pointerleave", hide);
  svg.addEventListener("focus", () => { if (svg.matches(":focus-visible")) show(index); });
  svg.addEventListener("blur", hide);
  svg.addEventListener("keydown", (event) => {
    const step = { ArrowLeft: -1, ArrowRight: 1 }[event.key];
    if (!step) return;
    event.preventDefault();
    show(index + step * (event.shiftKey ? 50 : 5));
  });
  container.replaceChildren(svg, tooltip);
}
