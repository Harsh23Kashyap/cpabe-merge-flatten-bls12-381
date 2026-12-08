import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";

interface Ops { pairing?: number; exp_g1?: number; exp_g2?: number; exp_gt?: number }
interface Tree {
  seed: number; leaves: number; order: string[];
  seconds: { flatten: number; merge: number };
  ops: { flatten: Ops; merge: Ops };
  correct: boolean; log_ratio: number; pairings_saved: number; seconds_saved: number;
  paper_units_merge_ge_flatten: boolean;
}
interface Summary { n: number; mean_log_ratio: number; ci95: [number, number]; merge_faster_trees: number }

const PREFS_KEY = "cpabe-merge-prefs";
const SVG = "http://www.w3.org/2000/svg";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

const exps = (o: Ops) => (o.exp_g1 ?? 0) + (o.exp_g2 ?? 0) + (o.exp_gt ?? 0);
const total = (o: Ops) => (o.pairing ?? 0) + exps(o);
const fmt = (x: number, d = 2) => x.toFixed(d);

function el<K extends keyof HTMLElementTagNameMap>(tag: K, attrs: Record<string, string> = {}, text?: string): HTMLElementTagNameMap[K] {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
  if (text !== undefined) e.textContent = text;
  return e;
}
function svg(tag: string, attrs: Record<string, string | number>): SVGElement {
  const e = document.createElementNS(SVG, tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, String(v));
  return e;
}

// One blade per strategy: a deep notch per pairing, then a shallow notch per exponentiation.
function blade(ops: Ops, maxOps: number, cls: string): SVGElement {
  const step = 14, bow = 34, w = bow + 24 + maxOps * step + 20, h = 48, top = 12, bh = 24;
  const s = svg("svg", { viewBox: `0 0 ${w} ${h}`, class: `blade ${cls}`, "aria-hidden": "true" });
  s.appendChild(svg("circle", { cx: 18, cy: top + bh / 2, r: 14, class: "bow" }));
  s.appendChild(svg("circle", { cx: 18, cy: top + bh / 2, r: 5, class: "hole" }));
  const n = total(ops), len = 24 + n * step + 12;
  let d = `M ${bow} ${top} H ${bow + len - 8} L ${bow + len} ${top + bh / 2} L ${bow + len - 8} ${top + bh} H ${bow} Z`;
  s.appendChild(svg("path", { d, class: "shank" }));
  const p = ops.pairing ?? 0;
  for (let i = 0; i < n; i++) {
    const depth = i < p ? bh * 0.6 : bh * 0.25, x = bow + 24 + i * step;
    d = `M ${x} ${top - 1} L ${x + 5} ${top + depth} L ${x + 10} ${top - 1} Z`;
    s.appendChild(svg("path", { d, class: i < p ? "cut deep" : "cut shallow" }));
  }
  return s;
}

function bladePair(t: Tree, maxOps: number): HTMLElement {
  const wrap = el("div", { class: "blades" });
  for (const k of ["flatten", "merge"] as const) {
    const row = el("div", { class: "blade-row" });
    row.appendChild(el("p", { class: "blade-label" }, k));
    row.appendChild(blade(t.ops[k], maxOps, k));
    const o = t.ops[k];
    row.appendChild(el("p", { class: "code" }, `${o.pairing ?? 0} pairings, ${exps(o)} exponentiations, ${fmt(t.seconds[k])} s`));
    wrap.appendChild(row);
  }
  return wrap;
}

function chart(trees: Tree[], s: Summary): { root: SVGElement; ring: (seed: number) => void } {
  const W = 640, H = 170, padL = 24, padR = 24, base = 120;
  const lo = Math.min(...trees.map((t) => t.log_ratio), s.ci95[0]) - 0.1, hi = 0.1;
  const x = (v: number) => padL + ((v - lo) / (hi - lo)) * (W - padL - padR);
  const root = svg("svg", { viewBox: `0 0 ${W} ${H}`, class: "dots", role: "img", "aria-label": `Dot plot of ${trees.length} per-tree log ratios` });
  root.appendChild(svg("rect", { x: x(s.ci95[0]), y: 16, width: x(s.ci95[1]) - x(s.ci95[0]), height: base - 12, class: "band" }));
  root.appendChild(svg("line", { x1: padL, x2: W - padR, y1: base + 8, y2: base + 8, class: "axis" }));
  root.appendChild(svg("line", { x1: x(0), x2: x(0), y1: 12, y2: base + 14, class: "zero" }));
  for (let v = Math.ceil(lo * 4) / 4; v <= hi + 1e-9; v += 0.25) {
    root.appendChild(svg("line", { x1: x(v), x2: x(v), y1: base + 8, y2: base + 13, class: "axis" }));
    const lab = svg("text", { x: x(v), y: base + 28, class: "tick", "text-anchor": "middle" });
    lab.textContent = v.toFixed(2);
    root.appendChild(lab);
  }
  const zl = svg("text", { x: x(0) + 4, y: 24, class: "tick" });
  zl.textContent = "equal time";
  root.appendChild(zl);
  root.appendChild(svg("line", { x1: x(s.mean_log_ratio), x2: x(s.mean_log_ratio), y1: 12, y2: base + 14, class: "mean" }));
  const bins = new Map<number, number>();
  const pos = new Map<number, [number, number]>();
  for (const t of [...trees].sort((a, b) => a.log_ratio - b.log_ratio)) {
    const b = Math.round(x(t.log_ratio) / 9);
    const k = bins.get(b) ?? 0;
    bins.set(b, k + 1);
    const cx = x(t.log_ratio), cy = base - 4 - k * 9;
    pos.set(t.seed, [cx, cy]);
    root.appendChild(svg("circle", { cx, cy, r: 4, class: "dot" }));
  }
  const ring = svg("circle", { r: 8, class: "ring", cx: -20, cy: -20 });
  root.appendChild(ring);
  return { root, ring: (seed) => { const p = pos.get(seed); if (p) { ring.setAttribute("cx", String(p[0])); ring.setAttribute("cy", String(p[1])); } } };
}

function render(data: StudyData): void {
  const trees = data.trees as Tree[];
  const s = data.summary as Summary;
  const maxOps = Math.max(...trees.flatMap((t) => [total(t.ops.flatten), total(t.ops.merge)]));
  const prefs = readPrefs(PREFS_KEY, { seed: trees[0].seed });
  let current = trees.find((t) => t.seed === prefs.seed) ?? trees[0];

  const example = trees[0];
  document.querySelector("#hero-cap")!.textContent = `Saved example: tree seed ${example.seed}, ${example.leaves} leaves, on BLS12-381. Deep cuts are pairings, shallow cuts exponentiations.`;
  document.querySelector("#hero-blades")!.replaceChildren(bladePair(example, maxOps));

  const c = chart(trees, s);
  document.querySelector("#chart")!.replaceChildren(c.root);
  document.querySelector("#chart-text")!.textContent =
    `Each dot is one of ${s.n} trees. Left of the zero line means merge was faster: ${s.merge_faster_trees} of ${s.n}. The brass line is the mean, ${fmt(s.mean_log_ratio, 3)}; the shaded band is the 95% interval, ${fmt(s.ci95[0], 3)} to ${fmt(s.ci95[1], 3)}.`;

  const list = document.querySelector<HTMLElement>("#trees")!;
  const detail = document.querySelector<HTMLElement>("#detail")!;
  const buttons = new Map<number, HTMLButtonElement>();
  for (const t of trees) {
    const b = el("button", { type: "button", class: "tree", "data-seed": String(t.seed), "aria-pressed": "false" });
    b.appendChild(el("span", { class: "code" }, String(t.seed)));
    b.appendChild(el("span", { class: "muted" }, `${t.leaves} leaves`));
    b.addEventListener("click", () => select(t));
    list.appendChild(b);
    buttons.set(t.seed, b);
  }

  function select(t: Tree, save = true): void {
    current = t;
    for (const [seed, b] of buttons) b.setAttribute("aria-pressed", String(seed === t.seed));
    c.ring(t.seed);
    if (save) writePrefs(PREFS_KEY, { seed: t.seed });
    const faster = t.seconds.merge < t.seconds.flatten ? "merge" : "flatten";
    detail.replaceChildren();
    detail.appendChild(el("h3", { id: "result" }, `Tree ${t.seed} on BLS12-381: ${faster} faster`));
    detail.appendChild(bladePair(t, maxOps));
    const dl = el("dl", { class: "pair-list" });
    const add = (k: string, v: string) => { dl.appendChild(el("dt", {}, k)); dl.appendChild(el("dd", { class: "code" }, v)); };
    add("Leaves", String(t.leaves));
    add("Run order", t.order.join(" then "));
    add("Pairings saved by merge", String(t.pairings_saved));
    add("Seconds saved by merge", fmt(t.seconds_saved));
    add("ln(t_merge / t_flatten)", fmt(t.log_ratio, 3));
    add("Both decryptions correct", t.correct ? "yes" : "no");
    add("Paper unit costs predict merge at least as slow", t.paper_units_merge_ge_flatten ? "yes" : "no");
    detail.appendChild(dl);
    const ex = el("button", { type: "button", class: "btn", id: "export" }, "Export this tree record");
    ex.addEventListener("click", () => downloadJson(`cpabe-tree-${t.seed}.json`, { kind: "cpabe-tree-comparison", faster, tree: t }, data, data.claim_ids_for_export as string[]));
    detail.appendChild(ex);
    detail.appendChild(el("p", { class: "muted small" }, "The file carries the data hash and claim ids. Check it with: python3 website/tools/check_export.py <file>"));
  }
  select(current, false);

  const playBtn = document.querySelector<HTMLButtonElement>("#play")!;
  const pauseBtn = document.querySelector<HTMLButtonElement>("#pause")!;
  const playState = document.querySelector<HTMLElement>("#playstate")!;
  const pb = new Playback(trees.length, 600, (i) => select(trees[i], false), (st) => { playState.textContent = st; });
  const syncMotion = () => { const r = reducedMotion.matches; playBtn.hidden = r; pauseBtn.hidden = r; playState.hidden = r; };
  syncMotion();
  reducedMotion.addEventListener("change", syncMotion);
  playBtn.addEventListener("click", () => { pb.jump(0); pb.play(); });
  pauseBtn.addEventListener("click", () => pb.pause());
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  status.hidden = false;
  errorBox.hidden = true;
  try {
    const data = await loadData();
    if (!Array.isArray(data.trees) || !data.summary) throw new Error("unexpected data shape");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    status.hidden = true;
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
