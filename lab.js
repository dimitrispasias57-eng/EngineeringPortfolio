"use strict";
const elem = (id) => document.getElementById(id);
const app = elem("main").dataset.app;
const el = (tag, text) => {
  const node = document.createElement(tag);
  node.textContent = text;
  return node;
};
const paint = (node, tag, text) => node.appendChild(el(tag, text));
elem("example").onchange = () => {
  elem("question").value = elem("example").value;
};
function plot(series, target) {
  const box = el("div", ""),
    select = el("select", "");
  const label = el("label", "Inspect a plotted series");
  label.htmlFor = "curve";
  select.id = "curve";
  series.forEach((s, i) => select.add(new Option(s.label, i)));
  const canvas = document.createElement("canvas");
  canvas.width = 900;
  canvas.height = 240;
  canvas.className = "chart";
  const caption = el("p", "");
  caption.className = "small";
  function draw() {
    const s = series[Number(select.value)],
      p = s.points,
      xs = p.map((a) => a[0]),
      ys = p.map((a) => a[1]);
    const lo = Math.min(...ys),
      hi = Math.max(...ys),
      first = xs[0],
      last = xs[xs.length - 1];
    const g = canvas.getContext("2d");
    g.clearRect(0, 0, 900, 240);
    g.strokeStyle = "#086856";
    g.lineWidth = 3;
    g.beginPath();
    for (const [i, [x, y]] of p.entries()) {
      const a = 85 + (790 * (x - first)) / (last - first || 1),
        b = 205 - (172 * (y - lo)) / (hi - lo || 1);
      if (i) g.lineTo(a, b);
      else g.moveTo(a, b);
    }
    g.stroke();
    g.font = "16px sans-serif";
    g.fillStyle = "#172e32";
    g.fillText(hi.toFixed(3), 9, 38);
    g.fillText(lo.toFixed(3), 9, 205);
    g.fillText(String(first), 85, 230);
    g.textAlign = "right";
    g.fillText(String(last) + " " + s.x_unit, 880, 230);
    g.textAlign = "left";
    caption.textContent =
      s.label +
      " · " +
      p.length +
      " points · " +
      lo.toPrecision(6) +
      " to " +
      hi.toPrecision(6) +
      " " +
      s.y_unit;
    canvas.setAttribute("aria-label", caption.textContent);
  }
  select.onchange = draw;
  box.append(label, select, canvas, caption);
  target.append(box);
  draw();
}
function render(result, question) {
  const out = elem("out");
  out.replaceChildren();
  out.hidden = false;
  const code = result.status || result.action;
  paint(
    out,
    "h2",
    {
      ok: "Result",
      calculate: "Calculation",
      note: "From the notes",
      clarify: "More information needed",
      missing: "More information needed",
      unavailable: "Unavailable",
      unsupported: "Outside the supported scope",
      invalid: "Check the inputs",
      ambiguous: "Choose an application",
    }[code] || code,
  );
  const msg = result.message || result.answer;
  const paragraph = paint(
    out,
    "p",
    msg
      .replace(/\[([^\]]+)\]\(notes\/[\w-]+\.md\)/g, "$1")
      .replace(/^# Electrical energy estimate\s*/, "")
      .replaceAll("**", ""),
  );
  paragraph.className = "pre";
  if (code === "missing")
    paint(
      out,
      "p",
      "Add the missing quantities and units to your question, then run it again.",
    );
  const data = result.result || result;
  if (data.metrics?.length) {
    const row = el("div", "");
    row.className = "metrics";
    for (const m of data.metrics) {
      const tile = el("div", m.label);
      paint(tile, "b", Number(m.value.toPrecision(6)) + " " + m.unit);
      row.append(tile);
    }
    out.append(row);
  }
  if (data.series?.length) plot(data.series, out);
  if (data.details?.comparison) {
    paint(out, "h3", "Cooling comparison");
    for (const [name, v] of Object.entries(data.details.comparison))
      paint(
        out,
        "p",
        name +
          " · " +
          v.cooling_kwh.toFixed(2) +
          " kWh · " +
          v.violation_minutes +
          " minutes outside limits",
      );
  }
  if (result.limits) paint(out, "p", result.limits);
  const refs = el("div", "");
  refs.className = "links";
  for (const u of [result.source, ...(data.citations || [])].filter(Boolean)) {
    const a = el(
      "a",
      u.includes("/notes/") ? u.split("/").pop() : "Project source",
    );
    a.href = u;
    refs.append(a);
  }
  out.append(refs);
  const download = el(
    "button",
    "Download " + (app === "copilot" ? "Markdown" : "JSON") + " report",
  );
  download.className = "actions";
  download.onclick = () =>
    app === "copilot"
      ? saveReport(
          "engineering-report.md",
          [
            "# Engineering question",
            question,
            msg.replace(
              /\(notes\/([\w-]+\.md)\)/g,
              "(https://github.com/dimitrispasias57-eng/EngineeringAICopilot/blob/main/notes/$1)",
            ),
            "Engine: deterministic rules",
          ].join("\n\n"),
        )
      : saveReport("engineering-run.json", JSON.stringify(result, null, 2));
  out.append(download);
}
elem("form").onsubmit = async (e) => {
  e.preventDefault();
  const question = elem("question").value.trim();
  if (!question) return;
  elem("submit").disabled = true;
  elem("out").hidden = true;
  elem("status").textContent =
    "Loading the scientific runtime and running your request…";
  try {
    const scope = elem("scope").value;
    const r = await browserCompute(
      app,
      app === "copilot"
        ? { question, document: scope }
        : { question, tool: scope },
    );
    render(r, question);
    elem("status").textContent = "Request complete.";
  } catch (error) {
    elem("status").textContent = "Could not complete the run. " + error.message;
  } finally {
    elem("submit").disabled = false;
  }
};
elem("submit").disabled = false;
