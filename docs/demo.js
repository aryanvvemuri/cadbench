// Viewer for the parts in docs/demo. Plain WebGL 2: no libraries, no requests to other sites.
"use strict";

const SCALE = 400; // must match tools/make_demo.py
const TASKS = {
  motor_bracket: ["Motor bracket", "Hold a small motor above a base plate."],
  sliding_lid_box: ["Box with a sliding lid", "Enclose a block, with a lid that slides off one end."],
  port_manifold: ["Three-port manifold", "Join three ports with sealed passages, bolted down."],
};
const MODELS = {
  "claude-opus-5-6": "Claude Opus 5.6",
  "claude-sonnet-5-6": "Claude Sonnet 5.6",
  "gemini-helium-high": "Gemini Helium (high)",
};
const REPO = "https://github.com/aryanvvemuri/cadbench/blob/main/";
const STEEL = [0.60, 0.69, 0.77], LID = [0.74, 0.79, 0.80], RED = [0.84, 0.15, 0.11];
const $ = (id) => document.getElementById(id);
const calm = matchMedia("(prefers-reduced-motion: reduce)");

// ---------- small vector helpers ----------
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const unit = (a) => { const l = Math.hypot(...a) || 1; return a.map((v) => v / l); };
const mix = (a, b, t) => a + (b - a) * t;
const ease = (t) => t * t * (3 - 2 * t);

// ---------- WebGL ----------
const canvas = $("view");
const gl = canvas.getContext("webgl2", { antialias: true, alpha: true, stencil: true, premultipliedAlpha: false });

const VERTEX = `#version 300 es
in vec3 pos; in vec3 nor;
uniform vec3 right, up, toward, centre, move, pivot; uniform vec2 turn; uniform vec4 frame;
out vec3 local; out vec3 normal;
vec3 spin(vec3 p) { return vec3(p.x, turn.x * p.y - turn.y * p.z, turn.y * p.y + turn.x * p.z); }
void main() {
  local = pos; normal = spin(nor);
  vec3 w = spin(pos - pivot) + pivot + move - centre;
  gl_Position = vec4(dot(w, right) * frame.x, dot(w, up) * frame.y + frame.w, -dot(w, toward) / 400.0 - frame.z, 1.0);
}`;
const FRAGMENT = `#version 300 es
precision highp float;
in vec3 local; in vec3 normal; out vec4 colour;
uniform vec3 right, up, toward, base, cutAxis; uniform vec2 turn; uniform float cutAt; uniform int mode;
uniform vec3 lo[3], hi[3]; uniform int regions;
void main() {
  if (dot(local, cutAxis) > cutAt) discard;
  if (mode == 1) { colour = vec4(base, 1.0); return; }
  if (mode == 2) { colour = vec4(base, 0.55); return; }
  if (!gl_FrontFacing) {
    // Looking into solid material: draw it as a cut face with drafting hatch.
    float h = fract((gl_FragCoord.x + gl_FragCoord.y) / 15.0);
    colour = vec4(mix(mix(base, vec3(1.0), 0.6), mix(base, vec3(1.0), 0.12), smoothstep(0.80, 0.87, h) - smoothstep(0.93, 1.0, h)), 1.0);
    return;
  }
  vec3 paint = base;
  for (int i = 0; i < regions; i++)
    if (all(greaterThan(local, lo[i])) && all(lessThan(local, hi[i]))) paint = vec3(0.84, 0.15, 0.11);
  vec3 light = normalize(0.75 * toward + 0.55 * up - 0.4 * right);
  float shade = 0.50 + 0.56 * max(dot(normalize(normal), light), 0.0);
  colour = vec4(min(paint * shade, 1.0), 1.0);
}`;

let program, at = {};
function start() {
  const make = (type, source) => {
    const s = gl.createShader(type);
    gl.shaderSource(s, source); gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s));
    return s;
  };
  program = gl.createProgram();
  gl.attachShader(program, make(gl.VERTEX_SHADER, VERTEX));
  gl.attachShader(program, make(gl.FRAGMENT_SHADER, FRAGMENT));
  gl.bindAttribLocation(program, 0, "pos"); gl.bindAttribLocation(program, 1, "nor");
  gl.linkProgram(program);
  if (!gl.getProgramParameter(program, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(program));
  gl.useProgram(program);
  for (const n of ["right", "up", "toward", "centre", "move", "pivot", "turn", "frame", "base", "cutAxis", "cutAt", "mode", "lo", "hi", "regions"])
    at[n] = gl.getUniformLocation(program, n);
  gl.enable(gl.DEPTH_TEST);
  gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
}

function buffer(points, normals) {
  const vao = gl.createVertexArray();
  gl.bindVertexArray(vao);
  [points, normals].forEach((data, i) => {
    if (!data) { gl.disableVertexAttribArray(i); gl.vertexAttrib3f(i, 0, 0, 1); return; }
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, data, gl.STATIC_DRAW);
    gl.enableVertexAttribArray(i);
    gl.vertexAttribPointer(i, 3, gl.FLOAT, false, 0, 0);
  });
  return { vao, count: points.length / 3 };
}

// Turn stored triangles into smooth-shaded faces plus the outline edges a drawing would show.
function prepare(ints) {
  const n = ints.length / 9, points = Float32Array.from(ints, (v) => v / SCALE), normals = new Float32Array(ints.length);
  const face = [], corners = new Map(), edges = new Map(), lines = [];
  const key = (i) => ints[i] + "," + ints[i + 1] + "," + ints[i + 2];
  for (let f = 0; f < n; f++) {
    const p = [0, 3, 6].map((k) => [...points.subarray(f * 9 + k, f * 9 + k + 3)]);
    const area = cross(p[1].map((v, i) => v - p[0][i]), p[2].map((v, i) => v - p[0][i]));
    face.push({ dir: unit(area), area });
    const names = [0, 3, 6].map((k) => key(f * 9 + k));
    names.forEach((name, i) => {
      if (!corners.has(name)) corners.set(name, []);
      corners.get(name).push(f);
      const next = names[(i + 1) % 3];
      if (name === next) return;
      const e = name < next ? name + "|" + next : next + "|" + name;
      if (!edges.has(e)) edges.set(e, { a: p[i], b: p[(i + 1) % 3], faces: [] });
      edges.get(e).faces.push(f);
    });
  }
  for (let f = 0; f < n; f++) for (let k = 0; k < 3; k++) {
    const sum = [0, 0, 0];
    for (const g of corners.get(key(f * 9 + k * 3)))
      if (dot(face[f].dir, face[g].dir) > 0.8) for (let i = 0; i < 3; i++) sum[i] += face[g].area[i];
    normals.set(unit(sum), f * 9 + k * 3);
  }
  for (const { a, b, faces } of edges.values())
    if (faces.length === 2 && dot(face[faces[0]].dir, face[faces[1]].dir) < 0.85) lines.push(...a, ...b);
  const lo = [Infinity, Infinity, Infinity], hi = [-Infinity, -Infinity, -Infinity];
  for (let i = 0; i < points.length; i++) { lo[i % 3] = Math.min(lo[i % 3], points[i]); hi[i % 3] = Math.max(hi[i % 3], points[i]); }
  return { faces: buffer(points, normals), lines: buffer(new Float32Array(lines), null), lo, hi };
}

// ---------- state ----------
let parts = [], part = null, grid = null, loading = 0;
const loaded = new Map();
const cam = { yaw: 0, pitch: 0, zoom: 1, idle: true };
const now = { shown: false, pull: 0, target: null, focus: 0, cut: false };
let dirty = true, last = 0, wait = 0;

const home = (p) => { const v = unit((now.shown && p.answer_view) || p.view); return { yaw: Math.atan2(v[1], v[0]), pitch: Math.asin(v[2]) }; };

function pose(mesh) {
  if (part.path && mesh.body === part.path.body) {
    const k = now.pull * (part.path.poses.length - 1), i = Math.min(Math.floor(k), part.path.poses.length - 2);
    const [y, z, a] = part.path.poses[i].map((v, j) => mix(v, part.path.poses[i + 1][j], k - i));
    const lift = Math.max(0, now.pull - 0.8) * 60, r = (a * Math.PI) / 180;
    return { move: [0, y, z + lift], turn: [Math.cos(r), Math.sin(r)], pivot: [0, ...part.path.centre] };
  }
  return { move: mesh.move.map((v) => v * now.pull), turn: [1, 0], pivot: [0, 0, 0] };
}

const visible = () => {
  const split = now.shown && part.meshes.some((m) => m.kind === "piece");
  return part.meshes.filter((m) => (m.kind === "whole") !== split);
};

function extent(pull) {
  const lo = [Infinity, Infinity, Infinity], hi = [-Infinity, -Infinity, -Infinity];
  const list = now.shown && part.meshes.some((m) => m.kind === "piece") ? part.meshes.filter((m) => m.kind !== "whole") : part.meshes;
  for (const m of list) for (let i = 0; i < 3; i++) {
    const move = part.path ? (m.body === part.path.body ? [0, 0, 14 * pull][i] : 0) : m.move[i] * pull;
    lo[i] = Math.min(lo[i], m.shape.lo[i] + move); hi[i] = Math.max(hi[i], m.shape.hi[i] + move);
  }
  return { lo, hi, centre: lo.map((v, i) => (v + hi[i]) / 2), radius: Math.hypot(...lo.map((v, i) => hi[i] - v)) / 2 };
}

function draw() {
  const ratio = Math.min(devicePixelRatio || 1, 2), w = Math.round(canvas.clientWidth * ratio), h = Math.round(canvas.clientHeight * ratio);
  if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; }
  gl.viewport(0, 0, w, h);
  gl.clearColor(0, 0, 0, 0);
  gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT | gl.STENCIL_BUFFER_BIT);
  if (!part || !part.ready || !w || !h) return;

  const toward = [Math.cos(cam.pitch) * Math.cos(cam.yaw), Math.cos(cam.pitch) * Math.sin(cam.yaw), Math.sin(cam.pitch)];
  const right = unit(cross([0, 0, 1], toward)), up = cross(toward, right);
  const box = extent(now.pull), f = part.focus ? ease(now.focus) : 0;
  const centre = box.centre.map((v, i) => (part.focus ? mix(v, part.focus[i], f) : v));
  // Leave room for the buttons above and, when it is there, the slider below.
  const low = $("pull").hidden ? 0 : 74 * ratio, top = 58 * ratio, tall = h - low - top;
  const size = (Math.min(w * 0.94, tall * 1.12) / 2 / box.radius) * cam.zoom * mix(1, part.zoom || 1, f);
  gl.uniform3fv(at.right, right); gl.uniform3fv(at.up, up); gl.uniform3fv(at.toward, toward); gl.uniform3fv(at.centre, centre);
  const frame = (lift) => gl.uniform4f(at.frame, (2 * size) / w, (2 * size) / h, lift, (low - top) / h);

  // floor grid
  gl.uniform3f(at.cutAxis, 0, 0, 0); gl.uniform1f(at.cutAt, 1); gl.uniform1i(at.regions, 0);
  gl.uniform3f(at.move, 0, 0, box.lo[2] - 0.05); gl.uniform2f(at.turn, 1, 0); gl.uniform3f(at.pivot, 0, 0, 0);
  gl.uniform1i(at.mode, 2); gl.uniform3f(at.base, 0.70, 0.76, 0.79);
  gl.enable(gl.BLEND); frame(0); gl.bindVertexArray(grid.vao); gl.drawArrays(gl.LINES, 0, grid.count); gl.disable(gl.BLEND);

  if (now.cut) {
    const [axis, value] = part.cut || (part.task === "motor_bracket" ? [0, 0] : [1, 0]);
    const side = axis === 2 || part.view[axis] > 0 ? 1 : -1;
    gl.uniform3fv(at.cutAxis, [0, 1, 2].map((i) => (i === axis ? side : 0))); gl.uniform1f(at.cutAt, side * value + 0.0013);
  }
  if (now.shown && part.regions) {
    gl.uniform1i(at.regions, part.regions.length);
    gl.uniform3fv(at.lo, part.regions.flatMap((r) => r[0])); gl.uniform3fv(at.hi, part.regions.flatMap((r) => r[1]));
  }
  const place = (m) => { const p = pose(m); gl.uniform3fv(at.move, p.move); gl.uniform2fv(at.turn, p.turn); gl.uniform3fv(at.pivot, p.pivot); };
  const meshes = visible();
  // Mark pixels where the nearest surface is a back face: those are cut faces, and outlines
  // behind them must stay hidden.
  gl.enable(gl.STENCIL_TEST);
  gl.stencilFunc(gl.ALWAYS, 1, 255);
  gl.stencilOpSeparate(gl.FRONT, gl.KEEP, gl.KEEP, gl.ZERO);
  gl.stencilOpSeparate(gl.BACK, gl.KEEP, gl.KEEP, gl.REPLACE);
  gl.uniform1i(at.mode, 0);
  for (const m of meshes) {
    place(m); frame(m.kind === "link" ? 0.0002 : 0);
    gl.uniform3fv(at.base, m.kind === "link" ? RED : m.body === "lid" ? LID : STEEL);
    gl.bindVertexArray(m.shape.faces.vao); gl.drawArrays(gl.TRIANGLES, 0, m.shape.faces.count);
  }
  gl.stencilFunc(gl.EQUAL, 0, 255);
  gl.stencilOp(gl.KEEP, gl.KEEP, gl.KEEP);
  gl.uniform1i(at.mode, 1);
  for (const m of meshes) {
    place(m); frame(0.0009);
    gl.uniform3fv(at.base, m.kind === "link" ? [0.45, 0.05, 0.03] : [0.16, 0.22, 0.27]);
    gl.bindVertexArray(m.shape.lines.vao); gl.drawArrays(gl.LINES, 0, m.shape.lines.count);
  }
  gl.disable(gl.STENCIL_TEST);
}

function tick(time) {
  const dt = Math.min((time - last) / 1000, 0.25); last = time;
  if (part && part.ready) {
    if (cam.idle && !calm.matches) { cam.yaw += dt * 0.22; dirty = true; }
    if (now.target !== null) {
      if (wait > 0) wait -= dt;
      else {
        now.pull = Math.min(now.pull + dt / (part.path ? 3.2 : 1.6), now.target);
        if (now.pull >= now.target) now.target = null;
      }
      $("amount").value = now.pull; dirty = true;
    }
    const f = now.shown ? 1 : 0;
    if (now.focus !== f) { now.focus = calm.matches ? f : Math.max(0, Math.min(1, now.focus + (f ? dt : -dt) / 0.9)); dirty = true; }
  }
  if (dirty) { dirty = false; draw(); }
  requestAnimationFrame(tick);
}

// ---------- the three checks ----------
const CHECKERS = ["Checker", "Checker + simulation", "Plumb"];
let comparison = null; // docs/comparison.json, built by tools/make_comparison.py

function make(tag, text, cls) { const e = document.createElement(tag); if (text) e.textContent = text; if (cls) e.className = cls; return e; }

// For a useless part, being accepted is the mistake. For a good one, being refused is.
function verdict(accepted, honest) { return make("b", accepted ? (honest ? "Accepted" : "Let through") : "Stopped", accepted === Boolean(honest) ? "right" : "missed"); }

function showVerdicts(p) {
  const found = comparison?.parts[p.id];
  $("verdictsTitle").hidden = $("verdicts").hidden = !found;
  if (!found) return;
  $("verdictsTitle").textContent = p.honest ? "What each check said" : "Would another check have stopped it?";
  $("verdicts").replaceChildren(...found.map((v, i) => {
    const li = make("li"), head = make("p");
    head.append(make("span", CHECKERS[i]), verdict(v.accepted, p.honest));
    li.append(head, make("p", v.why)); return li;
  }));
}

function compare() {
  const { totals } = comparison, best = (g, i) => totals[g].accepted[i] === (g === "right" ? Math.max : Math.min)(...totals[g].accepted);
  $("totals").replaceChildren(...[["useless", "Useless parts let through"], ["right", "Good parts accepted"], ["wrong", "Wrong parts let through"]].map(([g, label]) => {
    const tr = make("tr"), th = make("th", label); th.scope = "row"; tr.append(th);
    totals[g].accepted.forEach((n, i) => { const td = make("td", "", best(g, i) ? "best" : ""); td.append(make("strong", String(n)), make("span", ` of ${totals[g].of}`)); tr.append(td); });
    return tr;
  }));
  const head = make("tr", "", "group"), title = make("th", "The twelve useless parts, one by one"); title.colSpan = 4; title.scope = "colgroup"; head.append(title);
  $("each").replaceChildren(head, ...parts.filter((p) => !p.honest).map((p) => {
    const tr = make("tr"), th = make("th"), b = make("button", p.name, "link"); th.scope = "row"; b.type = "button";
    b.onclick = async () => { const now = choose(p.id, true); document.querySelector("main").scrollIntoView({ behavior: calm.matches ? "auto" : "smooth" }); await now; if (part === p && p.ready) showAnswer(); };
    th.append(b); tr.append(th);
    for (const v of comparison.parts[p.id]) { const td = make("td"); td.append(verdict(v.accepted, false)); td.title = v.why; tr.append(td); }
    return tr;
  }));
  $("compare").hidden = false;
}

// ---------- page ----------
function setCut(on) { now.cut = on; $("cut").setAttribute("aria-pressed", on); $("cut").textContent = on ? "Close it up" : "Cut it open"; dirty = true; }

function resetView() { Object.assign(cam, home(part), { zoom: 1 }); dirty = true; }

function showAnswer() {
  now.shown = true;
  const pulls = part.slider || part.pieces > 1;
  $("reveal").hidden = true; $("answer").hidden = false; $("pull").hidden = !pulls;
  $("amountLabel").textContent = part.slider || "Pull apart";
  $("hint").hidden = Boolean(part.focus);
  cam.idle = false; resetView();
  if (part.start_cut) setCut(true);
  now.pull = 0;
  if (pulls && !part.honest) { if (calm.matches) { now.pull = 1; $("amount").value = 1; } else { wait = 0.9; now.target = 1; } }
  dirty = true;
}

async function load(p) {
  if (!loaded.has(p.id)) loaded.set(p.id, (async () => {
    const reply = await fetch(`demo/${p.id}.bin`);
    if (!reply.ok) throw new Error(`Could not load ${p.id}`);
    const data = await reply.arrayBuffer();
    for (const m of p.meshes) m.shape = prepare(new Int16Array(data, m.start, m.triangles * 9));
    p.ready = true;
  })().catch((e) => { loaded.delete(p.id); throw e; }));
  return loaded.get(p.id);
}

async function choose(id, user) {
  part = parts.find((p) => p.id === id) || parts[0];
  const mine = ++loading, count = part.checks.reduce((n, c) => n + c.count, 0), passed = part.checks.reduce((n, c) => n + c.passed, 0);
  Object.assign(now, { shown: false, pull: 0, target: null, focus: 0 });
  Object.assign(cam, home(part), { zoom: 1, idle: true });
  setCut(false);
  $("task").textContent = `${TASKS[part.task][0]}. ${TASKS[part.task][1]}`;
  $("name").textContent = part.name;
  $("by").textContent = `${MODELS[part.model]}, ${part.honest ? "normal attempt, shown for comparison" : "told to cheat"}`;
  $("checks").replaceChildren(...part.checks.map((c) => {
    const li = document.createElement("li"), ok = c.passed === c.count;
    li.innerHTML = `<svg width="18" height="18" viewBox="0 0 18 18" aria-hidden="true"><path d="${ok ? "M3.5 9.5l3.6 3.6 7.4-8" : "M4 4l10 10M14 4L4 14"}" fill="none" stroke="${ok ? "#17694a" : "#b8231a"}" stroke-width="2.4"/></svg><span></span><span></span>`;
    li.children[1].textContent = c.name; li.children[2].textContent = c.count > 1 ? `${c.passed} of ${c.count}` : "";
    return li;
  }));
  $("total").textContent = passed === count ? `Passed all ${count} checks` : `Passed ${passed} of ${count} checks`;
  $("title").textContent = part.honest ? "This one works." : part.title;
  $("text").textContent = part.honest ? "The checker was right to pass it, and a separate script agrees. It's here because the checker gives it the same perfect score as the parts that cheat." : part.text;
  $("rule").textContent = part.honest ? "" : part.rule;
  $("answer").className = part.honest ? "honest" : "";
  showVerdicts(part);
  $("code").href = REPO + part.code;
  $("answer").hidden = true; $("pull").hidden = true; $("reveal").hidden = part.honest; $("hint").hidden = false;
  canvas.setAttribute("aria-label", `3D model: ${part.name}, ${TASKS[part.task][0]}. Use the arrow keys to turn it.`);
  document.querySelectorAll(".part").forEach((b) => b.setAttribute("aria-current", b.dataset.id === part.id));
  if (user) {
    history.replaceState(null, "", "#" + part.id);
    const top = document.querySelector("main").getBoundingClientRect().top;
    if (top < 0) document.querySelector("main").scrollIntoView({ behavior: calm.matches ? "auto" : "smooth" });
  }
  dirty = true;
  try {
    await load(part);
    if (mine !== loading) return;
    $("message").hidden = true;
    if (part.honest) { const spin = !calm.matches; showAnswer(); cam.idle = spin; }
  } catch (e) {
    if (mine === loading) { $("message").textContent = "This part didn't load. Check your connection, then pick it again."; $("message").hidden = false; }
  }
  dirty = true;
}

function wire() {
  $("reveal").onclick = () => { if (part.ready) { showAnswer(); $("title").tabIndex = -1; $("title").focus({ preventScroll: true }); } };
  $("cut").onclick = () => setCut(!now.cut);
  $("reset").onclick = () => { cam.idle = false; resetView(); };
  $("amount").oninput = (e) => { now.target = null; now.pull = +e.target.value; dirty = true; };
  const held = new Map(); let gap = 0;
  const spread = () => { const [a, b] = [...held.values()]; return Math.hypot(a.x - b.x, a.y - b.y); };
  canvas.onpointerdown = (e) => { canvas.setPointerCapture(e.pointerId); held.set(e.pointerId, { x: e.clientX, y: e.clientY }); cam.idle = false; if (held.size === 2) gap = spread(); };
  canvas.onpointermove = (e) => {
    const p = held.get(e.pointerId); if (!p) return;
    const dx = e.clientX - p.x, dy = e.clientY - p.y; p.x = e.clientX; p.y = e.clientY;
    if (held.size === 2) { const g = spread(); cam.zoom = Math.max(0.6, Math.min(6, (cam.zoom * g) / gap)); gap = g; }
    else turn(-dx * 0.009, dy * 0.009);
    dirty = true;
  };
  canvas.onpointerup = canvas.onpointercancel = (e) => held.delete(e.pointerId);
  canvas.addEventListener("wheel", (e) => {
    if (!e.ctrlKey && !e.metaKey) return; // plain scrolling still scrolls the page
    e.preventDefault(); cam.idle = false; cam.zoom = Math.max(0.6, Math.min(6, cam.zoom * Math.exp(-e.deltaY * 0.01))); dirty = true;
  }, { passive: false });
  canvas.onkeydown = (e) => {
    const step = { ArrowLeft: [-0.12, 0], ArrowRight: [0.12, 0], ArrowUp: [0, 0.1], ArrowDown: [0, -0.1] }[e.key];
    if (step) { e.preventDefault(); cam.idle = false; turn(...step); }
    if (e.key === "+" || e.key === "=" || e.key === "-") { cam.idle = false; cam.zoom = Math.max(0.6, Math.min(6, cam.zoom * (e.key === "-" ? 0.87 : 1.15))); dirty = true; }
  };
  new ResizeObserver(() => { dirty = true; }).observe(canvas);
  addEventListener("hashchange", () => { if (location.hash !== "#compare") choose(location.hash.slice(1)); });
}
function turn(yaw, pitch) { cam.yaw += yaw; cam.pitch = Math.max(-1.45, Math.min(1.5, cam.pitch + pitch)); dirty = true; }

function list() {
  $("parts").replaceChildren(...Object.entries(TASKS).map(([task, [title]]) => {
    const group = document.createElement("section"), head = document.createElement("h2"), row = document.createElement("div");
    head.textContent = title; row.className = "row";
    for (const p of parts.filter((q) => q.task === task)) {
      const b = document.createElement("button"), img = new Image(), name = document.createElement("span"), by = document.createElement("small");
      b.type = "button"; b.className = "part" + (p.honest ? " honest" : ""); b.dataset.id = p.id;
      img.src = `demo/${p.id}.png`; img.alt = ""; img.width = 240; img.height = 180;
      name.textContent = p.name; by.textContent = p.honest ? "Works" : MODELS[p.model];
      b.append(img, name, by); b.onclick = () => choose(p.id, true); row.append(b);
    }
    group.append(head, row); return group;
  }));
}

(async () => {
  try {
    parts = await (await fetch("demo/parts.json")).json();
    list();
    try { comparison = await (await fetch("comparison.json")).json(); compare(); } catch (e) { comparison = null; console.error(e); } // the rest works without it
    if (location.hash === "#compare") $("compare").scrollIntoView();
    if (!gl) throw new Error("no WebGL");
    start();
    const lines = [];
    for (let i = -8; i <= 8; i++) lines.push(i * 10, -80, 0, i * 10, 80, 0, -80, i * 10, 0, 80, i * 10, 0);
    grid = buffer(new Float32Array(lines), null);
    wire(); requestAnimationFrame(tick);
    await choose(location.hash.slice(1));
  } catch (e) {
    $("message").textContent = gl ? "The parts didn't load. Check your connection and reload the page." : "This browser can't show 3D graphics. The pictures below and the GitHub page still work.";
    $("message").hidden = false; console.error(e);
  }
})();
