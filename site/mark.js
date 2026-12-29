// The HST mark in WebGL. The shape and the light come from scripts/draw_mark.py, through data/mark.json; each wire is shaded per pixel.
// Without WebGL 2 the page keeps the drawn version that is already in the HTML.

const VERTEX = `#version 300 es
in vec3 place, normal, around; in vec4 kind;  // kind: turn round the bundle (0-1), 1 on a cut end, 1 on the crossbar, distance from the centre of a cut end
uniform mat3 turn; uniform vec2 scale, shift;
out vec3 n, a; out vec4 k; out vec2 at;
void main() {
  vec3 p = turn * place;
  float w = (1500. - p.z) / 1500.;
  gl_Position = vec4(p.xy * scale + shift * w, -p.z / 1000. * w, w);
  n = turn * normal; a = turn * around; k = kind; at = place.xy;
}`
const FRAGMENT = `#version 300 es
precision highp float;
in vec3 n, a; in vec4 k; in vec2 at;
uniform float strands, lamp, power;
out vec4 color;
const vec3 BODY = vec3(.047, .055, .067), STEEL = vec3(.87, .885, .91), HOT = vec3(1., .408, .275);
float metal(vec3 v) {
  vec2 r = 2. * v.z * v.xy;
  return .04 + .30 * smoothstep(-.2, 1., r.y) + .13 * smoothstep(.35, 1., -r.x) + .16 * smoothstep(.5, .95, r.x) + .05 * smoothstep(.3, 1., -r.y);
}
float shine(vec3 v) {
  vec3 r = vec3(2. * v.z * v.xy, 2. * v.z * v.z - 1.);
  float across = r.x * cos(lamp) - r.z * sin(lamp);
  return max(1. - smoothstep(.03, .3, abs(across + .42)), .9 * (1. - smoothstep(.03, .22, abs(r.y - .62 - .24 * lamp))) * smoothstep(-.5, .3, r.z + .5));
}
void main() {
  float near = .30 + .70 * smoothstep(330., 40., length(vec2(at.x * .55 - 10., at.y - 130.)));
  vec3 base = k.z > .5 ? HOT : STEEL, c;
  if (k.y > .5) {  // a cut end: every wire shows as a dot
    float ring = floor(k.w * 4.6), count = max(1., floor(26. * (ring + .5) / 4.6)), spot = fract(k.x * count) - .5;
    float d = length(vec2(spot * 6.283 * (ring + .5) / count, k.w * 4.6 - ring - .5)), soft = fwidth(k.w) * 4.6;
    c = mix(BODY * .7, base * .8, (1. - smoothstep(.30 - soft, .30 + soft, d)) * near);
  } else {
    float s = k.x * strands, x = (fract(s) - .5) * 2., wide = fwidth(s), flatten = smoothstep(.3, .8, wide);
    vec3 round_ = normalize(n), v = normalize(mix(round_ * sqrt(max(0., 1. - x * x * .8)) + normalize(a) * x * .55, round_, flatten));
    float groove = mix(1. - smoothstep(.45, .98, abs(x)), .55, flatten);
    c = mix(BODY, base, clamp(metal(v) * near * 1.9, 0., 1.) * groove);
    c += (k.z > .5 ? vec3(1., .80, .74) : vec3(1.)) * shine(normalize(mix(v, round_, .55))) * near * groove * .82 * power;
  }
  color = vec4(c, 1.);
}`

function model({ radius, tubes }) {
  const SIDES = 40, place = [], normal = [], around = [], kind = [], index = []
  const add = (p, n, a, k) => { place.push(...p); normal.push(...n); around.push(...a); kind.push(...k); return place.length / 3 - 1 }
  for (const { call, points } of tubes) {
    const hot = call ? 1 : 0
    const ring = ([x, y, tx, ty], q, r = radius) => { const c = Math.cos(q), s = Math.sin(q); return { p: [x - ty * c * r, y + tx * c * r, s * r], n: [-ty * c, tx * c, s], a: [ty * s, -tx * s, c] } }
    const first = place.length / 3
    for (const point of points) for (let i = 0; i <= SIDES; i++) { const { p, n, a } = ring(point, i / SIDES * 2 * Math.PI); add(p, n, a, [i / SIDES, 0, hot, 0]) }
    for (let j = 0; j < points.length - 1; j++) for (let i = 0; i < SIDES; i++) { const b = first + j * (SIDES + 1) + i, t = b + SIDES + 1; index.push(b, t, b + 1, b + 1, t, t + 1) }
    for (const [point, way] of [[points[0], -1], [points.at(-1), 1]]) {
      const flat = [point[2] * way, point[3] * way, 0]
      for (let i = 0; i < SIDES; i++) {
        const [u, v] = [i / SIDES, (i + 1) / SIDES], edge = q => add(ring(point, q * 2 * Math.PI).p, flat, [0, 0, 1], [q, 1, hot, 1])
        index.push(add([point[0], point[1], 0], flat, [0, 0, 1], [(u + v) / 2, 1, hot, 0]), edge(u), edge(v))
      }
    }
  }
  return { place, normal, around, kind, index }
}

/** Starts the live mark over `drawn`, or returns undefined and leaves the drawing alone. */
export function mark(canvas, drawn, still, shape) {
  const g = canvas.getContext('webgl2', { antialias: true, alpha: true, powerPreference: 'low-power' })
  if (!g) return
  const program = g.createProgram()
  for (const [type, source] of [[g.VERTEX_SHADER, VERTEX], [g.FRAGMENT_SHADER, FRAGMENT]]) { const x = g.createShader(type); g.shaderSource(x, source); g.compileShader(x); g.attachShader(program, x) }
  g.linkProgram(program)
  if (!g.getProgramParameter(program, g.LINK_STATUS)) return
  g.useProgram(program)
  const mesh = model(shape), at = name => g.getUniformLocation(program, name)
  for (const [name, size] of [['place', 3], ['normal', 3], ['around', 3], ['kind', 4]]) {
    const where = g.getAttribLocation(program, name)
    g.bindBuffer(g.ARRAY_BUFFER, g.createBuffer()); g.bufferData(g.ARRAY_BUFFER, new Float32Array(mesh[name]), g.STATIC_DRAW)
    g.enableVertexAttribArray(where); g.vertexAttribPointer(where, size, g.FLOAT, false, 0, 0)
  }
  g.bindBuffer(g.ELEMENT_ARRAY_BUFFER, g.createBuffer()); g.bufferData(g.ELEMENT_ARRAY_BUFFER, new Uint32Array(mesh.index), g.STATIC_DRAW)
  g.enable(g.DEPTH_TEST); g.clearColor(0, 0, 0, 0)
  const uniform = Object.fromEntries(['turn', 'scale', 'shift', 'strands', 'lamp', 'power'].map(k => [k, at(k)]))
  g.uniform1f(uniform.strands, shape.strands)

  const pose = { yaw: 0, pitch: 0, want: [0, 0] }, born = performance.now()
  let seen = true, running = false
  function size() {
    const r = Math.min(devicePixelRatio || 1, 2)
    canvas.width = canvas.clientWidth * r; canvas.height = canvas.clientHeight * r
    g.viewport(0, 0, canvas.width, canvas.height)
    draw(performance.now())
  }
  function draw(now) {
    const w = canvas.clientWidth, h = canvas.clientHeight
    if (!w || !h) return
    const age = still.matches ? 9 : (now - born) / 1000, t = still.matches ? 0 : now / 1000, open = 1 - Math.pow(1 - Math.min(age / 2.4, 1), 4)
    const away = still.matches ? 0 : Math.min(scrollY / innerHeight, 1)
    const yaw = (-27 - (1 - open) * 34 + 5 * Math.sin(t * .21) + pose.yaw + away * 46) * Math.PI / 180, pitch = (13 + 1.6 * Math.sin(t * .17 + 1) + pose.pitch + away * 10) * Math.PI / 180
    const [cy, sy, cp, sp] = [Math.cos(yaw), Math.sin(yaw), Math.cos(pitch), Math.sin(pitch)]
    const k = Math.min(w / 640, h / 430)
    g.uniformMatrix3fv(uniform.turn, false, [cy, sp * sy, -cp * sy, 0, cp, sp, sy, -sp * cy, cp * cy])
    g.uniform2f(uniform.scale, 2 * k / w, 2 * k / h); g.uniform2f(uniform.shift, -10 * k / w, 0)
    g.uniform1f(uniform.lamp, .1 + .62 * Math.sin(t * .33) + pose.yaw * .05 + (1 - open) * 1.2); g.uniform1f(uniform.power, open)
    g.clear(g.COLOR_BUFFER_BIT | g.DEPTH_BUFFER_BIT)
    g.drawElements(g.TRIANGLES, mesh.index.length, g.UNSIGNED_INT, 0)
  }
  function frame(now) {
    running = seen && !document.hidden && !still.matches
    if (!running) return
    pose.yaw += (pose.want[0] - pose.yaw) * .05; pose.pitch += (pose.want[1] - pose.pitch) * .05
    draw(now); requestAnimationFrame(frame)
  }
  const wake = () => { if (!running) { running = true; requestAnimationFrame(frame) } }
  addEventListener('pointermove', e => { if (e.pointerType === 'mouse') pose.want = [(e.clientX / innerWidth - .5) * 22, (e.clientY / innerHeight - .5) * 12] }, { passive: true })
  new IntersectionObserver(([e]) => { seen = e.isIntersecting; if (seen) wake() }).observe(canvas)
  document.addEventListener('visibilitychange', wake); still.addEventListener('change', () => { size(); wake() })
  canvas.addEventListener('webglcontextlost', () => { canvas.hidden = true; drawn.style.visibility = ''; seen = false })
  new ResizeObserver(size).observe(canvas)
  size(); drawn.style.visibility = 'hidden'; wake()
  return true
}
