import "./base.css";
import "./style.css";
import { loadData, type Arm, type Condition, type StudyData } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";

const PREFS_KEY = "ivqs-drift-sheet";
const SVG_NS = "http://www.w3.org/2000/svg";
const BOXES = ["box999", "box1"] as const;
const STEPS = [100, 400, 1600] as const;
const ARMS: { arm: Arm; kept: string }[] = [
  { arm: "A", kept: "Nothing (the paper's float32 setting)" },
  { arm: "B", kept: "Vertex state only (the control)" },
  { arm: "C", kept: "Constants Mc, V0 and Vc only" },
  { arm: "D", kept: "Everything (reimplementation check)" },
];

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const $ = <T extends Element>(sel: string) => document.querySelector<T>(sel)!;

interface State { box: (typeof BOXES)[number]; steps: (typeof STEPS)[number]; pair: number }

const fmtE = (x: number): string => {
  const [m, e] = x.toExponential(1).split("e");
  const n = Number(e);
  return `${m}E${n < 0 ? "-" : "+"}${String(Math.abs(n)).padStart(2, "0")}`;
};
const fmtD = (x: number, digits: number): string => (Math.abs(x) < 0.5 * 10 ** -digits ? (0).toFixed(digits) : x.toFixed(digits));
const fmtSteps = (n: number): string => n.toLocaleString("en-US");
const boxLabel = (b: [number, number]): string => `[${b[0]}, ${b[1]}]`;

function el<K extends keyof SVGElementTagNameMap>(tag: K, attrs: Record<string, string | number>, text?: string): SVGElementTagNameMap[K] {
  const node = document.createElementNS(SVG_NS, tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
  if (text !== undefined) node.textContent = text;
  return node;
}

function setDesc(svg: SVGSVGElement, text: string): void {
  svg.replaceChildren();
  svg.append(el("desc", { id: `${svg.id}-desc` }, text));
}

function renderClaims(data: StudyData): void {
  const byId = new Map(data.claims.map((c) => [c.id, c]));
  document.querySelectorAll<HTMLElement>("[data-claim]").forEach((li) => {
    const c = byId.get(li.dataset.claim!);
    if (!c) return;
    const text = document.createElement("p");
    text.className = "claim-text";
    text.textContent = c.text;
    const meta = document.createElement("p");
    meta.className = "claim-meta";
    meta.textContent = `Claim ${c.id}, ${c.label}`;
    li.replaceChildren(text, meta);
  });
}

function renderEvidence(data: StudyData): void {
  const list = $<HTMLUListElement>("#evidence-list");
  list.replaceChildren(...data.claims.map((c) => {
    const li = document.createElement("li");
    const head = document.createElement("p");
    head.textContent = `${c.id}, ${c.label}`;
    const files = document.createElement("ul");
    files.className = "files";
    for (const ev of c.evidence) {
      const item = document.createElement("li");
      const code = document.createElement("code");
      code.textContent = ev;
      item.append(code);
      files.append(item);
    }
    li.append(head, files);
    return li;
  }));
}

function ratios(cond: Condition, num: Arm): number[] {
  return cond.errors.A.map((a, i) => Math.log10(cond.errors[num][i] / a));
}

function renderStrip(cond: Condition, pair: number, onPick: (i: number) => void): void {
  const svg = $<SVGSVGElement>("#strip");
  const ca = ratios(cond, "C");
  const ba = ratios(cond, "B");
  const n = ca.length;
  setDesc(svg, `For ${n} pairs, log10(e_C / e_A) from ${fmtD(Math.min(...ca), 2)} to ${fmtD(Math.max(...ca), 2)} decades, median ${fmtD(cond.median_C_over_A, 2)}; the control log10(e_B / e_A) from ${fmtD(Math.min(...ba), 4)} to ${fmtD(Math.max(...ba), 4)}. Pair ${pair + 1} is at ${fmtD(ca[pair], 2)}.`);
  const lo = Math.min(-1.6, Math.floor(Math.min(...ca) * 10) / 10 - 0.1);
  const hi = Math.max(0.3, Math.ceil(Math.max(...ca, ...ba) * 10) / 10 + 0.1);
  const x0 = 24, x1 = 616;
  const x = (v: number) => x0 + ((v - lo) / (hi - lo)) * (x1 - x0);
  const target = -0.7;

  svg.append(el("rect", { class: "band", x: x(-0.1), y: 172, width: x(0.1) - x(-0.1), height: 36 }));
  svg.append(el("text", { class: "row-label", x: x0, y: 18 }, "Float64 constants, log10(e_C / e_A)"));
  svg.append(el("text", { class: "row-label", x: x0, y: 164 }, "Control, log10(e_B / e_A), with the tie margin shaded"));
  for (let t = Math.ceil(lo * 2) / 2; t <= hi + 1e-9; t += 0.5) {
    svg.append(el("line", { class: t === 0 ? "zero" : "grid", x1: x(t), x2: x(t), y1: 28, y2: 216 }));
    svg.append(el("text", { class: "tick-label", x: x(t), y: 234, "text-anchor": "middle" }, fmtD(t, 1)));
  }
  svg.append(el("line", { class: "axis", x1: x0, x2: x1, y1: 216, y2: 216 }));
  svg.append(el("line", { class: "target", x1: x(target), x2: x(target), y1: 28, y2: 112 }));
  svg.append(el("line", { class: "median", x1: x(cond.median_C_over_A), x2: x(cond.median_C_over_A), y1: 34, y2: 112 }));
  svg.append(el("line", { class: "interval", x1: x(cond.ci95_C_over_A[0]), x2: x(cond.ci95_C_over_A[1]), y1: 120, y2: 120 }));
  const medLeft = cond.median_C_over_A < target;
  svg.append(el("text", { class: "line-label", x: x(cond.median_C_over_A) + (medLeft ? -6 : 6), y: 134, "text-anchor": medLeft ? "end" : "start" }, `median ${fmtD(cond.median_C_over_A, 2)}, interval ${fmtD(cond.ci95_C_over_A[0], 2)} to ${fmtD(cond.ci95_C_over_A[1], 2)}`));
  svg.append(el("text", { class: "line-label", x: x(target) + (medLeft ? 6 : -6), y: 34, "text-anchor": medLeft ? "start" : "end" }, "sealed target"));

  // Beeswarm: each dot takes the nearest free level to the row's centre line so all 50 stay visible.
  const r = 4.5, gap = 2 * r + 1, centre = 74;
  const levels = [0, -1, 1, -2, 2, -3, 3];
  const placed: { x: number; level: number }[] = [];
  const order = ca.map((v, i) => ({ v, i })).sort((a, b) => a.v - b.v);
  const ys: number[] = new Array(n);
  for (const { v, i } of order) {
    const px = x(v);
    const level = levels.find((lv) => !placed.some((p) => p.level === lv && Math.abs(p.x - px) < gap)) ?? 3;
    placed.push({ x: px, level });
    ys[i] = centre + level * gap;
  }
  const dots = el("g", { class: "dots" });
  ca.forEach((v, i) => {
    if (i === pair) return;
    const c = el("circle", { class: "dot", cx: x(v), cy: ys[i], r });
    c.append(el("title", {}, `Pair ${i + 1}: ${fmtD(v, 2)} decades`));
    c.addEventListener("click", () => onPick(i));
    dots.append(c);
  });
  ba.forEach((v, i) => {
    if (i !== pair) dots.append(el("line", { class: "rug", x1: x(v), x2: x(v), y1: 180, y2: 200 }));
  });
  svg.append(dots);
  svg.append(el("line", { class: "rug sel", x1: x(ba[pair]), x2: x(ba[pair]), y1: 174, y2: 206 }));
  const sel = el("circle", { class: "dot sel", cx: x(ca[pair]), cy: ys[pair], r: 6.5 });
  sel.append(el("title", {}, `Pair ${pair + 1}: ${fmtD(ca[pair], 2)} decades`));
  svg.append(sel);
}

function renderTiming(cond: Condition, pair: number): void {
  const svg = $<SVGSVGElement>("#timing");
  const k = cond.steps / 100;
  const eA = cond.errors.A[pair], eC = cond.errors.C[pair];
  const every = k === 1 ? "every in-between drawn" : `every ${k}th in-between drawn`;
  setDesc(svg, `Timing chart of pair ${pair + 1}: key 0 to key 1 in ${fmtSteps(cond.steps)} steps, ${every}. At key 1 the float32 error is ${fmtE(eA)} and the float64-constants error is ${fmtE(eC)}.`);
  const a = 40, b = 600, y = 56;
  svg.append(el("line", { class: "timing-bar", x1: a, x2: b, y1: y, y2: y }));
  for (let j = 1; j < 100; j++) {
    const px = a + (j / 100) * (b - a);
    const major = j % 10 === 0;
    svg.append(el("line", { class: major ? "inbetween major" : "inbetween", x1: px, x2: px, y1: y - (major ? 10 : 6), y2: y + (major ? 10 : 6) }));
  }
  for (const [px, label] of [[a, "key 0"], [b, "key 1"]] as const) {
    svg.append(el("circle", { class: "key", cx: px, cy: y, r: 11 }));
    svg.append(el("text", { class: "key-label", x: px, y: y + 32, "text-anchor": "middle" }, label));
  }
  svg.append(el("text", { class: "timing-note", x: (a + b) / 2, y: y + 32, "text-anchor": "middle" }, `${fmtSteps(cond.steps)} steps, ${every}`));
  svg.append(el("text", { class: "timing-drift", x: b, y: 22, "text-anchor": "end" }, `At key 1: arm A ${fmtE(eA)}, arm C ${fmtE(eC)}`));
}

function renderLedger(cond: Condition, pair: number): void {
  const body = $<HTMLTableSectionElement>("#ledger-body");
  const eA = cond.errors.A[pair];
  body.replaceChildren(...ARMS.map(({ arm, kept }) => {
    const tr = document.createElement("tr");
    if (arm === "C") tr.className = "focus-row";
    const e = cond.errors[arm][pair];
    const vs = arm === "A" ? "reference" : fmtD(Math.log10(e / eA), arm === "B" ? 4 : 2);
    for (const [text, cls] of [[`Arm ${arm}`, ""], [kept, ""], [fmtE(e), "num"], [vs, "num"]] as const) {
      const cell = document.createElement(text === `Arm ${arm}` ? "th" : "td");
      if (cell.tagName === "TH") cell.setAttribute("scope", "row");
      if (cls) cell.className = cls;
      cell.textContent = text;
      tr.append(cell);
    }
    return tr;
  }));
}

function verdictFor(cond: Condition): string {
  if (cond.primary) return "This is the primary setting. By the rule sealed before the run, H1 is supported (claim C4).";
  if (cond.id.startsWith("box999")) return "This is a secondary setting. The interval is wider than the precision floor of 0.15 decades, so it is inconclusive (claim C9).";
  return "This is a secondary setting. The median misses the target of 0.70 decades below arm A, so it is mixed (claim C10).";
}

function claimIdsFor(cond: Condition): string[] {
  if (cond.primary) return ["C1", "C2", "C3", "C5", "C7"];
  return cond.id.startsWith("box999") ? ["C9", "C7"] : ["C10", "C7"];
}

function render(data: StudyData): void {
  renderClaims(data);
  renderEvidence(data);
  const n = data.cohort.pairs;
  const fallback: State = { box: "box999", steps: 100, pair: data.example_pair };
  const saved = readPrefs<State>(PREFS_KEY, fallback);
  const state: State = {
    box: BOXES.includes(saved.box) ? saved.box : fallback.box,
    steps: STEPS.includes(saved.steps) ? saved.steps : fallback.steps,
    pair: Number.isInteger(saved.pair) && saved.pair >= 0 && saved.pair < n ? saved.pair : fallback.pair,
  };
  const select = $<HTMLSelectElement>("#pair");
  select.replaceChildren(...Array.from({ length: n }, (_, i) => new Option(`Pair ${i + 1}`, String(i))));
  const prev = $<HTMLButtonElement>("#prev");
  const next = $<HTMLButtonElement>("#next");
  const cond = () => data.conditions.find((c) => c.id === `${state.box}-n${state.steps}`)!;

  const update = () => {
    const c = cond();
    $<HTMLInputElement>(`#box-${state.box}`).checked = true;
    $<HTMLInputElement>(`#steps-${state.steps}`).checked = true;
    select.value = String(state.pair);
    prev.disabled = state.pair === 0;
    next.disabled = state.pair === n - 1;
    $("#result-title").textContent = `Pair ${state.pair + 1}, vertices in ${boxLabel(c.box)}, ${fmtSteps(c.steps)} steps`;
    renderStrip(c, state.pair, (i) => { state.pair = i; update(); });
    renderTiming(c, state.pair);
    renderLedger(c, state.pair);
    const r = Math.log10(c.errors.C[state.pair] / c.errors.A[state.pair]);
    const change = r <= 0 ? `cut the drift by ${fmtD(-r, 2)} decades` : `raised the drift by ${fmtD(r, 2)} decades`;
    $("#compare").textContent = `For pair ${state.pair + 1}, float64 constants ${change}. Over all ${n} pairs at this setting the median is ${fmtD(c.median_C_over_A, 2)} decades (95% interval ${fmtD(c.ci95_C_over_A[0], 2)} to ${fmtD(c.ci95_C_over_A[1], 2)}), and arm C is lower than arm A in ${c.pairs_C_below_A} of ${n}.`;
    $("#verdict").textContent = verdictFor(c);
    writePrefs(PREFS_KEY, state);
  };

  document.querySelectorAll<HTMLInputElement>("input[name=box]").forEach((input) => input.addEventListener("change", () => { state.box = input.value as State["box"]; update(); }));
  document.querySelectorAll<HTMLInputElement>("input[name=steps]").forEach((input) => input.addEventListener("change", () => { state.steps = Number(input.value) as State["steps"]; update(); }));
  select.addEventListener("change", () => { state.pair = Number(select.value); update(); });
  prev.addEventListener("click", () => { if (state.pair > 0) { state.pair -= 1; update(); } });
  next.addEventListener("click", () => { if (state.pair < n - 1) { state.pair += 1; update(); } });

  $("#export").addEventListener("click", () => {
    const c = cond();
    const i = state.pair;
    const errors = Object.fromEntries(ARMS.map(({ arm }) => [arm, c.errors[arm][i]]));
    downloadJson(`vqs-drift-pair-${i + 1}-${c.id}.json`, {
      kind: "vqs-drift-pair-report", mode: "replay of saved outputs",
      condition: c.id, box: c.box, steps: c.steps, pair: i + 1, errors,
      log10_C_over_A: Math.log10(c.errors.C[i] / c.errors.A[i]),
      log10_B_over_A: Math.log10(c.errors.B[i] / c.errors.A[i]),
      C_below_A: c.errors.C[i] < c.errors.A[i],
      cohort_median_C_over_A: c.median_C_over_A,
    }, data, claimIdsFor(c));
  });

  const play = $<HTMLButtonElement>("#play");
  const playState = $<HTMLElement>("#playstate");
  let playing: "playing" | "paused" | "done" | "idle" = "idle";
  const pb = new Playback(n, 600, (i) => { state.pair = i; update(); }, (s) => {
    playing = s;
    playState.textContent = { playing: "Playing", paused: "Paused", done: "Done, all pairs shown" }[s];
    play.textContent = s === "playing" ? "Pause" : s === "paused" ? "Resume flipping" : "Flip through the pairs";
  });
  play.addEventListener("click", () => {
    if (playing === "playing") pb.pause();
    else {
      if (playing !== "paused") pb.jump(0);
      pb.play();
    }
  });
  const syncMotion = () => {
    play.hidden = reducedMotion.matches;
    playState.hidden = reducedMotion.matches;
    if (reducedMotion.matches) pb.pause();
  };
  reducedMotion.addEventListener("change", syncMotion);
  syncMotion();
  update();
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  status.hidden = false;
  errorBox.hidden = true;
  try {
    const data = await loadData();
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Loaded";
    status.classList.add("loaded");
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
