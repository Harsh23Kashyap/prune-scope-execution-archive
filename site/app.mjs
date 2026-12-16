import {
  decodeProgram,
  indexForControls,
  inspectStep,
  unpackOutcomes,
  savedStep,
  relationText,
} from "./semantics.mjs?v=3c99f1c926a5";
const DATA_HASH =
  "6b0e7c23a0e79aa41157577e0bdba8039835a7d14367edd93699814bd2716b94";
const $ = (id) => document.getElementById(id);
let data,
  outcomes,
  sourceCases,
  index = 6181,
  interpretation = 28,
  phase = 0,
  timer = null,
  observer = null,
  note = "",
  undo = null,
  sourceIndex = 0;
const phaseText = [
  "Choose an interpretation",
  "Apply the rule",
  "Keep each group’s extremum",
  "Compare the two results",
];
async function checkedJSON(path, hash) {
  const r = await fetch(path, { cache: "no-store" });
  if (!r.ok) throw Error(`Request failed (${r.status})`);
  const bytes = await r.arrayBuffer();
  const digest = Array.from(
    new Uint8Array(await crypto.subtle.digest("SHA-256", bytes)),
    (b) => b.toString(16).padStart(2, "0"),
  ).join("");
  if (digest !== hash)
    throw Error("Checksum mismatch. Results were not loaded.");
  return JSON.parse(new TextDecoder().decode(bytes));
}
function stop() {
  clearInterval(timer);
  timer = null;
  if ($("play")) $("play").textContent = "Follow the facts";
}
function facts(mask) {
  return mask
    ? relationText(mask)
        .split(", ")
        .map((t) => `<span class="fact">${t}</span>`)
        .join("")
    : '<span class="empty">∅</span>';
}
function stage(label, mask, n) {
  return `<div class="stage ${phase === n ? "active" : ""}"><h3>${label}</h3><div>${facts(mask)}</div></div>`;
}
const arrow =
  '<svg class="arrow" viewBox="0 0 40 30" aria-hidden="true"><path d="M2 15h31m-9-9 9 9-9 9" fill="none" stroke="currentColor" stroke-width="2"/></svg>';
function select(i, state) {
  stop();
  index = i;
  const p = decodeProgram(data, index);
  interpretation = state ?? p.witness ?? 0;
  phase = 0;
  render();
}
function render() {
  const p = decodeProgram(data, index),
    s = inspectStep(p, interpretation),
    saved = savedStep(outcomes, index, interpretation);
  if (s.left !== saved.left || s.right !== saved.right)
    throw Error("Application result differs from the saved reference.");
  $("case-id").textContent = p.id;
  $("program-id").value = p.id;
  $("cohort").value = p.cohort;
  $("mode").value = p.mode;
  $("seed").value = p.seed;
  p.mapping.forEach((v, i) => {
    $("map" + i).value = v === null ? "disabled" : String(v);
  });
  for (let i = 0; i < 4; i++)
    $("edge" + i).checked = !!((p.edges ?? 0) & (1 << i));
  $("edge-controls").hidden = p.cohort !== "unary";
  $("join-controls").hidden = p.cohort === "unary";
  $("trigger").value = p.trigger ?? 0;
  $("target").value = p.target ?? 0;
  $("interpretation").value = interpretation;
  for (let i = 0; i < 6; i++)
    $("atom" + i).checked = !!(interpretation & (1 << i));
  $("rule").textContent =
    p.cohort === "unary"
      ? "p(v, f(c)) ← p(u, c), edge(u, v)"
      : "p(target, f(x)) ← p(A, x), p(B, y), y = trigger";
  $("mapping-summary").textContent =
    `f: ${p.mapping.map((v, i) => `${i} → ${v === null ? "disabled" : v}`).join("; ")}. Exit facts: ${relationText(p.seed)}. Keep ${p.mode} per group.`;
  $("original-lane").innerHTML = [
    stage("I", interpretation, 0),
    stage("T(I)", s.raw, 1),
    stage(`${p.mode} after rule`, s.left, 2),
  ].join(arrow);
  $("pruned-lane").innerHTML = [
    stage("I", interpretation, 0),
    stage(`${p.mode} before rule`, s.reduced, 0),
    stage("T(pruned I)", s.rawAfterPruning, 1),
    stage(`${p.mode} after rule`, s.right, 2),
  ].join(arrow);
  $("result").className = s.equal ? "result agrees" : "result differs";
  $("result").textContent = s.equal
    ? `This interpretation agrees: ${relationText(s.left)}.`
    : `A consequence is lost: original ${relationText(s.left)}; pruned ${relationText(s.right)}.`;
  $("scope-result").textContent = p.failures
    ? `${p.failures} of 64 interpretations violate the equality. This program fails the finite universal contract.`
    : "All 64 interpretations agree. This program passes this six-atom contract.";
  const rows = [
    ["Exhaustive reference", 64, p.failures === 0],
    ["Same-group pairs", 6, p.pairWitness === null],
    ["Pairs with context", 24, p.contextWitness === null],
    [
      "This exit-fact run",
      new Set(p.fullTrace.states).size,
      p.reachableWitness === null,
    ],
  ];
  $("decisions").innerHTML = rows
    .map(
      ([name, n, pass]) =>
        `<tr><th scope="row">${name}</th><td>${n}</td><td>${pass ? "All tested states agree" : "A tested state fails"}</td></tr>`,
    )
    .join("");
  $("scope-warning").textContent =
    p.cohort === "binary_join"
      ? "The pair-only shortcut was designed for unary rules. This join needs context; a pair pass is not a universal certificate."
      : "The pair result matches exhaustive checking throughout the registered unary catalog. Larger domains and other rule forms are outside this study.";
  $("run-note").textContent =
    `Unpruned run: ${p.fullTrace.states.map(relationText).join(" → ")}. Pruned run ends in a ${p.prunedTrace.terminal === "cycle" ? "cycle" : "fixed point"}. A run-only pass concerns these exit facts, not every interpretation.`;
  $("phase").textContent = `${phase + 1} / 4 · ${phaseText[phase]}`;
  $("witness").disabled = p.witness === null;
  $("reachable").disabled = p.reachableWitness === null;
  $("note").value = note;
}
function controlsChanged() {
  const old = decodeProgram(data, index);
  const cohort = $("cohort").value;
  const mapping = [0, 1, 2].map((i) =>
    $("map" + i).value === "disabled" ? 0 : Number($("map" + i).value) + 1,
  );
  const mapId = mapping[0] * 16 + mapping[1] * 4 + mapping[2];
  const edges = [0, 1, 2, 3].reduce(
    (n, i) => n | ($("edge" + i).checked ? 1 << i : 0),
    0,
  );
  select(
    indexForControls(data, {
      cohort,
      mapId,
      edges: cohort === "unary" && old.cohort !== "unary" ? 2 : edges,
      trigger: Number($("trigger").value),
      target: Number($("target").value),
      seed: Number($("seed").value),
      mode: $("mode").value,
    }),
    interpretation,
  );
}
function snapshot() {
  return { index, interpretation, note, sourceIndex };
}
function restore(s) {
  if (
    !Number.isInteger(s.index) ||
    s.index < 0 ||
    s.index >= data.programs.length ||
    !Number.isInteger(s.interpretation) ||
    s.interpretation < 0 ||
    s.interpretation > 63
  )
    throw Error("Saved review is outside this catalog.");
  note = typeof s.note === "string" ? s.note : "";
  sourceIndex =
    Number.isInteger(s.sourceIndex) &&
    s.sourceIndex >= 0 &&
    s.sourceIndex < 2916
      ? s.sourceIndex
      : 0;
  select(s.index, s.interpretation);
  if (sourceCases) renderSource();
}
function exportReview() {
  const p = decodeProgram(data, index),
    step = inspectStep(p, interpretation);
  const report = {
    schema: 1,
    data_sha256: DATA_HASH,
    program: p,
    interpretation,
    relations: step,
    relation_labels: Object.fromEntries(
      [
        "interpretation",
        "reduced",
        "raw",
        "rawAfterPruning",
        "left",
        "right",
      ].map((k) => [k, relationText(step[k])]),
    ),
    note,
    scope:
      "Exact saved six-atom grammar; interpretation may be unreachable from exits; no arbitrary Datalog certificate",
    source_case: sourceCases ? sourceCases[sourceIndex] : null,
  };
  const blob = new Blob([JSON.stringify(report, null, 2)], {
      type: "application/json",
    }),
    url = URL.createObjectURL(blob),
    a = document.createElement("a");
  a.href = url;
  a.download = `prune-scope-${p.id}-state-${interpretation}.json`;
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}
async function loadSource() {
  try {
    $("source-status").textContent = "Verifying source cases…";
    sourceCases = await checkedJSON(
      data.source_file.path,
      data.source_file.sha256,
    );
    if (sourceCases.length !== 2916) throw Error("Incomplete source cohort.");
    $("source-view").hidden = false;
    $("source-status").textContent = "All 2,916 saved source cases verified.";
    renderSource();
  } catch (e) {
    $("source-status").textContent =
      e.message + " Use Load / retry source cases to retry.";
  }
}
function renderSource() {
  if (!sourceCases) return;
  const c = sourceCases[sourceIndex];
  $("source-number").value = sourceIndex;
  $("source-id").textContent = c.id;
  const edges = c.edges
    .map(([u, v, w]) => {
      const x = 80 + u * 190,
        y = 80 + v * 190;
      return `<path d="M${x} 150Q${(x + y) / 2} ${20 + 30 * (v - u)} ${y} 150" fill="none" stroke="currentColor" stroke-width="2"/>`;
    })
    .join("");
  $("source-graph").innerHTML =
    `<svg viewBox="0 0 740 210" role="img" aria-label="Four-node directed acyclic source graph">${edges}${[0, 1, 2, 3].map((i) => `<circle cx="${80 + i * 190}" cy="150" r="26" fill="${i === c.source ? "#be4c31" : "#315a91"}"/><text x="${80 + i * 190}" y="160" text-anchor="middle" fill="white" font-size="30">${i}</text>`).join("")}</svg>`;
  $("source-edges").textContent = c.edges.length
    ? c.edges.map(([u, v, w]) => `${u} → ${v} (weight ${w})`).join("; ")
    : "No edges.";
  $("source-answer").textContent =
    `Source ${c.source}. Stratified, pushed-min and conventional reference all return ${c.stratified_min.map(([v, w]) => `${v}: ${w}`).join(", ") || "no derived paths"}.`;
  $("source-counts").textContent =
    `Candidate derivations: all-path ${c.all_paths.candidate_derivations_including_repeats}; pushed-min ${c.pushed_min.candidate_derivations_including_repeats}. Counts include repeated proposals and the final stable round; they are not DeALS timings.`;
  $("source-traces").textContent = JSON.stringify(
    {
      all_paths: c.all_paths.trace,
      pushed_min: c.pushed_min.trace,
      conventional: c.conventional_shortest_paths,
    },
    null,
    2,
  );
}
function charts() {
  const entries = Object.entries(data.summary.cohorts);
  $("cohort-chart").innerHTML = entries
    .map(
      ([name, c]) =>
        `<section class="chart-row"><h3>${name === "unary" ? "Unary rules" : "Binary joins"} · ${c.invalid.toLocaleString()} invalid programs</h3><p>Pair probes missed <strong>${c.pair_false_safe.toLocaleString()}</strong>; contextual probes missed <strong>${c.contextual_false_safe}</strong>.</p><svg viewBox="0 0 600 22" role="img" aria-label="${c.pair_false_safe} of ${c.invalid} invalid programs missed by pair probes"><rect width="600" height="22" fill="#d8e1e8"/><rect width="${(600 * c.pair_false_safe) / c.invalid}" height="22" fill="#be4c31"/></svg></section>`,
    )
    .join("");
}
function bind() {
  if (observer) observer.disconnect();
  observer = new IntersectionObserver(([e]) => {
    if (!e.isIntersecting) stop();
  });
  observer.observe($("pipelines"));
  $("program-form").onchange = controlsChanged;
  $("atoms").onchange = () => {
    stop();
    interpretation = [0, 1, 2, 3, 4, 5].reduce(
      (n, i) => n | ($("atom" + i).checked ? 1 << i : 0),
      0,
    );
    render();
  };
  $("interpretation").oninput = (e) => {
    stop();
    interpretation = Number(e.target.value);
    render();
  };
  $("go").onclick = () => {
    const match = $("program-id")
      .value.trim()
      .match(/^(unary|join)-(\d{1,5})$/);
    if (!match) {
      $("navigation-status").textContent = "Use a saved ID such as join-00038.";
      return;
    }
    const number = Number(match[2]);
    const max = match[1] === "unary" ? 6144 : 2304;
    if (number < 1 || number > max) {
      $("navigation-status").textContent =
        "That program is outside this catalog.";
      return;
    }
    $("navigation-status").textContent = "";
    select((match[1] === "unary" ? 0 : 6144) + number - 1);
  };
  $("previous").onclick = () =>
    select((index + data.programs.length - 1) % data.programs.length);
  $("next").onclick = () => select((index + 1) % data.programs.length);
  $("examples").onclick = (e) => {
    const key = e.target.dataset.example;
    if (data.presentation_examples[key]) {
      const x = data.presentation_examples[key];
      select(x.index, x.witness);
    }
  };
  $("cycle").onclick = () => {
    const i = data.programs.findIndex((r) => r[12].terminal === "cycle");
    select(i);
  };
  $("witness").onclick = () => {
    const p = decodeProgram(data, index);
    if (p.witness !== null) {
      stop();
      interpretation = p.witness;
      render();
    }
  };
  $("reachable").onclick = () => {
    const p = decodeProgram(data, index);
    if (p.reachableWitness !== null) {
      stop();
      interpretation = p.reachableWitness;
      render();
    }
  };
  $("step").onclick = () => {
    stop();
    phase = (phase + 1) % 4;
    render();
  };
  $("reset").onclick = () => {
    stop();
    phase = 0;
    render();
  };
  $("play").onclick = () => {
    if (timer) {
      stop();
      return;
    }
    if (matchMedia("(prefers-reduced-motion: reduce)").matches) {
      $("step").click();
      return;
    }
    phase = 0;
    render();
    $("play").textContent = "Pause";
    timer = setInterval(() => {
      phase++;
      render();
      if (phase === 3) stop();
    }, 850);
  };
  $("note").oninput = () => {
    note = $("note").value;
  };
  $("save").onclick = () => {
    try {
      localStorage.setItem(
        "prune-scope-review",
        JSON.stringify({ hash: DATA_HASH, ...snapshot() }),
      );
      $("review-status").textContent = "Saved in this browser.";
    } catch (e) {
      $("review-status").textContent = "Local save unavailable: " + e.message;
    }
  };
  $("restore").onclick = () => {
    try {
      const s = JSON.parse(localStorage.getItem("prune-scope-review"));
      if (!s || s.hash !== DATA_HASH)
        throw Error("No saved review for this data revision.");
      undo = snapshot();
      restore(s);
      $("review-status").textContent = "Review restored.";
    } catch (e) {
      $("review-status").textContent = e.message;
    }
  };
  $("undo").onclick = () => {
    if (undo) {
      restore(undo);
      undo = null;
      $("review-status").textContent = "Restore undone.";
    }
  };
  $("clear").onclick = () => {
    try {
      localStorage.removeItem("prune-scope-review");
      $("review-status").textContent = "Saved review cleared.";
    } catch (e) {
      $("review-status").textContent = e.message;
    }
  };
  $("export").onclick = exportReview;
  $("load-source").onclick = loadSource;
  $("source-number").onchange = (e) => {
    const n = Number(e.target.value);
    if (Number.isInteger(n) && n >= 0 && n < 2916) {
      sourceIndex = n;
      renderSource();
    }
  };
  $("source-next").onclick = () => {
    sourceIndex = (sourceIndex + 1) % 2916;
    renderSource();
  };
}
async function load() {
  try {
    $("status").textContent = "Verifying the complete saved study…";
    data = await checkedJSON("data.json", DATA_HASH);
    outcomes = unpackOutcomes(data.packed_outcomes_base64);
    if (outcomes.length !== 8448 * 64) throw Error("Incomplete outcome table.");
    $("workbench").hidden = false;
    $("status").textContent =
      "8,448 programs · all 64 interpretations checked for each";
    bind();
    charts();
    render();
  } catch (e) {
    $("workbench").hidden = true;
    $("status").textContent = e.message + " ";
    const b = document.createElement("button");
    b.textContent = "Retry study";
    b.onclick = load;
    $("status").append(b);
  }
}
document.addEventListener("visibilitychange", () => {
  if (document.hidden) stop();
});
document.addEventListener("study:restore", () => {
  stop();
  if (data) {
    bind();
    charts();
    render();
    if (sourceCases) renderSource();
  }
});
load();
