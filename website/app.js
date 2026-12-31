const byId = (id) => document.getElementById(id);
let data,
  selected = 0,
  look = 0,
  timer = null;
const names = [
  "airplane",
  "automobile",
  "bird",
  "cat",
  "deer",
  "dog",
  "frog",
  "horse",
  "ship",
  "truck",
];
const fmt = (n) => n.toLocaleString("en-US");
const percent = (n) => `${(100 * n).toFixed(1)}%`;
const correctCertificate = (r, e) =>
  e.status === "certified" && r.selected_class === r.label;

function stop() {
  if (timer) clearInterval(timer);
  timer = null;
  if (typeof document !== "undefined")
    document.body.removeAttribute("data-playing");
  if (byId("play")) byId("play").textContent = "Play recorded looks";
}

function choose(index) {
  stop();
  selected = index;
  look = 0;
  render();
}

export function evidenceExport(payload, index, stage) {
  const item = payload.cases[index];
  return {
    study: "Certificate Stop",
    schema_version: 1,
    source_manifest: payload.source,
    protocol_freeze_commit: payload.freeze_commit,
    raw_case_sha256: item.raw_sha256,
    selected_recorded_look: stage,
    recorded_look: item.record.stopped_looks[stage],
    record: item.record,
    scope: payload.summary.scope,
  };
}

function plot(row) {
  const width = Math.max(300, Math.round(byId("interval-plot").clientWidth));
  const scale =
    Number(
      getComputedStyle(document.documentElement).getPropertyValue(
        "--font-scale",
      ),
    ) || 1;
  const left = 66 * scale,
    right = width - 24 * scale,
    x = (p) => left + p * (right - left);
  let svg = `<svg viewBox="0 0 ${width} ${282 * scale}" role="img" aria-labelledby="interval-title interval-desc"><title id="interval-title">Chosen-class confidence intervals at recorded stopping looks</title><desc id="interval-desc">The target is 84.13 percent. The active row has ${row.stopped_looks[look].k} chosen-class votes of ${row.stopped_looks[look].n}. Exact numerical bounds appear in the text below.</desc><g font-family="Trebuchet MS,sans-serif" font-size="${12 * scale}" fill="#526660">`;
  for (const p of [0, 0.5, 1]) {
    svg += `<line x1="${x(p)}" x2="${x(p)}" y1="${29 * scale}" y2="${246 * scale}" stroke="#dce6e0"/><text x="${x(p)}" y="${271 * scale}" text-anchor="middle">${p * 100}%</text>`;
  }
  const target = 0.8413447460685429;
  svg += `<line x1="${x(target)}" x2="${x(target)}" y1="${29 * scale}" y2="${246 * scale}" stroke="#8e394d" stroke-dasharray="5 5"/><text x="${x(target)}" y="${17 * scale}" text-anchor="end" fill="#8e394d">Target 84.13%</text>`;
  [64, 256, 1024, 4096].forEach((n, i) => {
    const y = (53 + i * 56) * scale;
    svg += `<text x="${left - 12 * scale}" y="${y + 5 * scale}" text-anchor="end">${fmt(n)}</text><line x1="${left}" x2="${right}" y1="${y}" y2="${y}" stroke="#dce6e0"/>`;
    const e = row.stopped_looks[i];
    if (e && i <= look) {
      const color = i === look ? "#233c39" : "#71877e";
      svg += `<g class="interval-fill"><line x1="${x(e.lower)}" x2="${x(e.upper)}" y1="${y}" y2="${y}" stroke="${color}" stroke-width="8" stroke-linecap="round"/><circle cx="${x(e.k / e.n)}" cy="${y}" r="5" fill="#fafcfb" stroke="${color}" stroke-width="2"/></g>`;
    }
  });
  svg += "</g></svg>";
  byId("interval-plot").innerHTML = svg;
}

function render() {
  if (!data) return;
  const row = data.cases[selected].record;
  const end = row.stopped_looks.at(-1),
    active = row.stopped_looks[look];
  byId("case-select").value = selected;
  byId("run-title").textContent =
    `Image ${row.index} · noise replicate ${row.replicate + 1}`;
  byId("selection-note").textContent =
    `Independent selection chose ${names[row.selected_class]}; dataset label: ${names[row.label]}. ${row.selection_predictions.filter((c) => c === row.selected_class).length}/100 selection votes.`;
  byId("steps").innerHTML = row.stopped_looks
    .map(
      (e, i) =>
        `<button data-look="${i}" aria-pressed="${i === look}">${fmt(e.n)} votes</button>`,
    )
    .join("");
  plot(row);
  byId("decision").textContent =
    active.status === "certified"
      ? "The requested radius is certified."
      : active.status === "futile"
        ? "This run stops for futility."
        : "The interval is still undecided.";
  const boundary =
    active.status === "certified"
      ? "Its lower bound reaches the target."
      : active.status === "futile"
        ? "Its upper bound is below the target; this does not demonstrate an attack."
        : look === row.stopped_looks.length - 1
          ? "The full budget ended without a target certificate."
          : "Continue to the next recorded look.";
  byId("decision-detail").textContent =
    `${active.k}/${fmt(active.n)} estimation votes chose ${names[row.selected_class]}. Probability interval ${percent(active.lower)}–${percent(active.upper)}. ${boundary} ${row.selected_class !== row.label ? "The selected class does not match the dataset label." : ""}`;
  byId("step-note").textContent =
    `Look ${look + 1} of ${row.stopped_looks.length}; circle = observed vote fraction.`;
  byId("previous").disabled = look === 0;
  byId("next").disabled = look === row.stopped_looks.length - 1;
  byId("play").disabled = row.stopped_looks.length === 1;
  byId("stopped-cost").textContent =
    `${fmt(100 + row.stopped_predictions.length)} evaluations`;
  byId("stopped-cert").textContent =
    `${correctCertificate(row, end) ? "Correctly classified target certificate" : end.status === "certified" ? "Target certificate for the wrong class" : "No target certificate"} · ${end.status}`;
  byId("fixed-cert").textContent = correctCertificate(row, row.fixed)
    ? "Correctly classified target certificate"
    : row.fixed.status === "certified"
      ? "Target certificate for the wrong class"
      : "No target certificate";
  byId("frontier").innerHTML = row.frontier_replay
    .map(
      (e) =>
        `<tr><td>${fmt(e.n)}</td><td>${fmt(e.k)}</td><td>${e.lower.toFixed(6)}</td><td>${e.radius.toFixed(4)}</td><td>${e.status === "certified" ? "Yes" : "No"}</td></tr>`,
    )
    .join("");
  byId("matched-note").textContent =
    `Matched-terminal control: all 4,096 votes, tighter tail 0.000125. Lower bound ${row.matched_terminal.lower.toFixed(6)}, radius ${row.matched_terminal.radius.toFixed(4)}; ${row.matched_terminal.status === "certified" ? "target certified" : "no target certificate"}.`;
  document
    .querySelectorAll("[data-case]")
    .forEach((button) =>
      button.setAttribute(
        "aria-pressed",
        Number(button.dataset.case) === selected,
      ),
    );
}

function overview() {
  const s = data.summary;
  const short = s.frontier_saved_prefix_replays.find((e) => e.n === 256);
  byId("finding").innerHTML =
    `<p>Fewer evaluations than the 4,096-vote control</p><p class="result-number">${percent(s.mean_evaluated_example_saving)}</p><p>Stopping and the long control both certified <strong>${s.stopped_correct_certificates}/32</strong> cases correctly.</p><p><strong>But a short fixed control does as well for less.</strong> The registered 256-vote replay also gets ${short.correct_certificates}/32, with ${fmt(32 * 356)} budgeted evaluations versus ${fmt(s.actual_stopped_evaluations_including_selection)} actually executed by stopping.</p><p class="small">Savings interval ${s.saving_image_cluster_bootstrap_95.map(percent).join(" to ")}. Only 16 images, two replicates each. ${s.wrong_class_certificates} stopped certificate was for the wrong class.</p>`;
  byId("cohort-note").textContent =
    `${s.status_counts.certified} stopped certified · ${s.status_counts.futile} stopped futile · ${s.status_counts.unresolved} unresolved. Bar height = stopped evaluations; cranberry marks a certificate for the wrong class.`;
  byId("case-select").innerHTML = data.cases
    .map(
      ({ record: r }, i) =>
        `<option value="${i}">Image ${r.index} · replicate ${r.replicate + 1}</option>`,
    )
    .join("");
  byId("case-rail").innerHTML = data.cases
    .map(
      ({ record: r }, i) =>
        `<button data-case="${i}" aria-pressed="${i === selected}">Image ${r.index}<span>Replicate ${r.replicate + 1}</span></button>`,
    )
    .join("");
  byId("cohort-plot").innerHTML = data.cases
    .map(
      ({ record: r }, i) =>
        `<div class="case-bar" data-loss="${r.selected_class !== r.label && r.stopped_looks.at(-1).status === "certified"}" role="img" aria-label="Image ${r.index}, replicate ${r.replicate + 1}, ${100 + r.stopped_predictions.length} stopped evaluations"><span class="cost-bar" style="--height:${(100 * (100 + r.stopped_predictions.length)) / 4196}%"></span><span class="ordinal">${i + 1}</span></div>`,
    )
    .join("");
  byId("policy-table").innerHTML =
    `<tr><td>Confidence-spent stopping · executed</td><td>${fmt(s.actual_stopped_evaluations_including_selection)}</td><td>${s.stopped_correct_certificates}/32</td></tr>` +
    s.frontier_saved_prefix_replays
      .map(
        (e) =>
          `<tr><td>Fixed ${fmt(e.n)} votes · ${e.n === 4096 ? "executed" : "prefix replay"}</td><td>${fmt(32 * (100 + e.n))}</td><td>${e.correct_certificates}/32</td></tr>`,
      )
      .join("");
  byId("preflight-note").textContent =
    `CPU/MPS preflight used one excluded image: maximum logit difference ${data.preflight.max_absolute_logit_difference.toExponential(2)}, ${data.preflight.argmax_disagreements} prediction disagreements across 16 noisy inputs. This is a small device-compatibility check, not general numerical equivalence.`;
  byId("validation-note").textContent =
    `Frozen protocol ${data.freeze_commit.slice(0, 7)} preceded model evaluation. The independent checker passed ${data.validation.independent_binomial_inversions} binomial inversions and all 32 stopped/full prefix checks. Correct-certificate change: ${(100 * s.correct_certificate_rate_change).toFixed(2)} percentage points; image-cluster interval ${s.change_image_cluster_bootstrap_95.map((x) => (100 * x).toFixed(2)).join(" to ")} points. ${s.wrong_class_certificates} stopped certificate${s.wrong_class_certificates === 1 ? "" : "s"} used the wrong class. All 32 paired indicators tie; a zero-width bootstrap interval does not establish future equivalence.`;
}

async function load(retrying = false) {
  const retry = byId("retry");
  if (retrying && retry.getAttribute("aria-disabled") === "true") return;
  if (retrying) retry.setAttribute("aria-disabled", "true");
  stop();
  data = undefined;
  byId("desk").hidden = true;
  byId("cohort").hidden = true;
  if (!retrying) retry.hidden = true;
  byId("load-state").textContent =
    "Loading saved predictions. No model runs in your browser.";
  byId("finding").textContent = "Loading the recorded study…";
  try {
    const response = await fetch("evidence.json");
    if (!response.ok) throw Error(`HTTP ${response.status}`);
    const payload = await response.json();
    if (payload.cases.length !== 32 || !payload.validation.pass)
      throw Error("Incomplete saved study");
    data = payload;
    overview();
    byId("desk").hidden = false;
    byId("cohort").hidden = false;
    byId("load-state").textContent =
      "32 recorded runs loaded. No uploads, model execution or messages are sent.";
    render();
    const focusResults = document.activeElement === retry;
    retry.hidden = true;
    if (focusResults) {
      const heading = document.querySelector("h1");
      heading.tabIndex = -1;
      heading.focus();
    }
  } catch (error) {
    byId("load-state").textContent =
      `Saved evidence could not load (${error.message}). Restore the connection and retry; no stale case is displayed.`;
    byId("finding").textContent = "Evidence unavailable.";
    retry.hidden = false;
  } finally {
    retry.removeAttribute("aria-disabled");
    const initialLoad = document.documentElement.hasAttribute("data-evidence-loading");
    document.documentElement.removeAttribute("data-evidence-loading");
    if (initialLoad && (location.hash === "#study" || location.hash === "#desk")) {
      document.getElementById(location.hash.slice(1)).scrollIntoView({ behavior: "instant" });
    }
  }
}

if (typeof document !== "undefined") {
  document.addEventListener("click", (event) => {
    const c = event.target.closest("[data-case]"),
      l = event.target.closest("[data-look]");
    if (c) choose(Number(c.dataset.case));
    if (l) {
      stop();
      look = Number(l.dataset.look);
      render();
    }
    if (event.target.closest("#retry")) load(true);
    if (event.target.closest("#previous") && look > 0) {
      stop();
      look--;
      render();
    }
    if (
      event.target.closest("#next") &&
      data &&
      look < data.cases[selected].record.stopped_looks.length - 1
    ) {
      stop();
      look++;
      render();
    }
    if (event.target.closest("#play") && data) {
      if (timer) {
        stop();
        return;
      }
      const last = data.cases[selected].record.stopped_looks.length - 1;
      if (look === last) look = 0;
      if (matchMedia("(prefers-reduced-motion:reduce)").matches) {
        look = Math.min(last, look + 1);
        render();
        return;
      }
      document.body.setAttribute("data-playing", "true");
      render();
      byId("play").textContent = "Pause";
      timer = setInterval(() => {
        look++;
        render();
        if (look >= last) stop();
      }, 900);
    }
    if (event.target.closest("#export") && data) {
      const blob = new Blob(
        [JSON.stringify(evidenceExport(data, selected, look), null, 2) + "\n"],
        { type: "application/json" },
      );
      const url = URL.createObjectURL(blob),
        a = document.createElement("a");
      a.href = url;
      a.download = `certificate-stop-${data.cases[selected].record.index}-${data.cases[selected].record.replicate + 1}.json`;
      a.click();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
    }
  });
  document.addEventListener("change", (event) => {
    if (event.target.id === "case-select") choose(Number(event.target.value));
  });
  document.addEventListener("presentation-restored", () => {
    stop();
    render();
  });
  document.addEventListener("visibilitychange", () => {
    if (document.hidden) stop();
  });
  let resizeTimer;
  window.addEventListener("resize", () => {
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(render, 120);
  });
  load();
}
