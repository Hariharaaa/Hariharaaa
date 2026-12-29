// The HST sculpture, live. The shape (hst.glb) and the light around it (room-*.png) both come out of Blender, from the scene behind the README's hero.
// Without WebGL 2 the page keeps the still picture that is already in the HTML.

const VERTEX = `#version 300 es
in vec3 place, normal; in vec4 shade;  // shade: how much of the room this point can see, then a number for each cable
uniform mat3 turn; uniform vec4 lens; uniform float mirror; uniform vec2 shake;
out vec3 n, eye, at; out vec2 s;
void main() {
  vec3 p = place * vec3(1., mirror, 1.), q = turn * (p - vec3(.08, 1.32, 0.));
  if (mirror < 0.) q.xy += shake * place.y;  // a reflection gets less sharp the further it is from the floor
  float w = (15. - q.z) / 15.;
  gl_Position = vec4(q.xy * lens.xy + lens.zw * w, -q.z / 12. * w, w);
  n = turn * (normal * vec3(1., mirror, 1.)); eye = normalize(vec3(-q.xy, 15. - q.z)); at = place; s = shade.xy;
}`
const FRAGMENT = `#version 300 es
precision highp float;
in vec3 n, eye, at; in vec2 s;
uniform sampler2D dark, light;
uniform mat3 turn;
uniform float theme, sweep, power, mirror; uniform int part; uniform float ghost;
out vec4 color;
const float PI = 3.14159265;
vec3 room(vec3 d) {  // the three blurs of the studio in this direction, dark room and light room mixed
  vec2 uv = vec2(atan(d.x, -d.z) / (2. * PI) + .5, asin(clamp(d.y, -1., 1.)) / PI + .5);
  vec3 a = texture(dark, uv).rgb, b = texture(light, uv).rgb;
  return mix(a * a / (1.001 - a * a), b * b / (1.001 - b * b), mix(.26, 1., theme));  // the dark room gets a little fill, which bounced light gives it in the render
}
float lamp(vec3 d) {  // the moving strip light: tall and narrow, with soft edges
  float a = atan(d.x, d.z) - sweep;
  return (1. - smoothstep(.02, .13, abs(a))) * smoothstep(-.25, .1, d.y) * (1. - smoothstep(.75, .95, d.y)) * step(0., d.z);
}
float grain(vec3 p) { return fract(sin(dot(floor(p), vec3(12.99, 78.23, 37.72))) * 43758.5); }
vec3 tone(vec3 c) {  // the same curve as the renders (Khronos PBR Neutral), so the vermilion stays the brand's
  float x = min(c.r, min(c.g, c.b)), o = x < .08 ? x - 6.25 * x * x : .04; c -= o;
  float p = max(c.r, max(c.g, c.b)); if (p < .76) return c;
  float q = 1. - .0576 / (p + .24 - .76); c *= q / p;
  return mix(c, vec3(q), 1. - 1. / (.15 * (p - q) + 1.));
}
void main() {
  vec3 v = normalize(eye), m = normalize(n); if (dot(m, v) < 0.) m = -m;
  // the room stays where it is while the sculpture turns a little, so reflections slide along the metal
  vec3 r = reflect(-v, m), c;
  float facing = max(dot(m, v), 0.), worn = .5 + .5 * sin(at.x * 3.1 + at.y * 4.7 + s.y * 9.), near = mix(.35, 1., s.x);
  vec3 seen = room(r); float rough = clamp(.22 + .30 * s.y + .22 * worn, 0., 1.);
  float strip = lamp(r) * power * mix(3.2, 1.9, theme);
  if (part == 2) {
    float core = mix(.42, 1., smoothstep(0., .6, facing)), pulse = .86 + .26 * smoothstep(.1, .9, power * (.5 + .5 * cos(sweep * 2.6)));
    c = vec3(1., .118, .042) * core * pulse * mix(1.05, 1.45, theme) * mix(.62, 1., s.x) + (.04 + .5 * pow(1. - facing, 5.)) * seen.r + .05 * strip;
  } else {
    vec3 metal = part == 0 ? mix(vec3(.45, .46, .49), vec3(.36, .37, .395), theme) * (.78 + .30 * s.y) : mix(vec3(.51, .50, .475), vec3(.40, .40, .405), theme);
    metal = mix(metal, vec3(1.), pow(1. - facing, 5.) * .8);
    c = metal * (mirror < 0. ? mix(seen.g, seen.b, .6) : mix(seen.r, seen.g, rough) + strip) * (mirror < 0. ? .5 + .4 * s.x : mix(.06, 1., s.x)) * (.96 + .08 * grain(at * 420.));
    float spill = exp(-dot(at - vec3(-1.79, 1.4, .2), at - vec3(-1.79, 1.4, .2)) * 2.6);  // orange light from the crossbar on its neighbours
    c += metal * vec3(1., .16, .06) * spill * near * mix(.2, .18, theme);
  }
  c = pow(max(tone(c), 0.), vec3(1. / 2.2));
  float fade = mirror < 0. ? mix(.26, .12, theme) * exp(-at.y * 1.9) : 1.;  // the reflection in the floor
  color = vec4(c * fade, fade) * ghost;
}`

const BLUR = [[0, 0], [.03, .008], [-.03, -.008], [.055, -.012], [-.055, .012]]

/** Reads the one mesh in our own GLB: a header, then the points, their directions and shades, and three runs of triangles. */
function unpack(file) {
  const view = new DataView(file), size = view.getUint32(12, true), head = JSON.parse(new TextDecoder().decode(new Uint8Array(file, 20, size)))
  const body = 28 + size, part = i => { const v = head.bufferViews[i]; return new Uint8Array(file, body + v.byteOffset, v.byteLength) }
  return { place: part(0), normal: part(1), shade: part(2), index: part(3), scale: head.nodes[0].scale[0], runs: head.meshes[0].primitives.map(p => { const a = head.accessors[p.indices]; return [a.byteOffset, a.count] }) }
}
const picture = src => new Promise((yes, no) => { const i = new Image(); i.onload = () => yes(i); i.onerror = no; i.src = src })

/** Starts the live sculpture over `drawn`. If anything is missing it leaves the picture alone. `light` says whether the page is light right now. */
export async function mark(canvas, drawn, still, light) {
  const g = canvas.getContext('webgl2', { antialias: true, alpha: true, premultipliedAlpha: true, powerPreference: 'low-power' })
  if (!g) return
  const [file, ...rooms] = await Promise.all([fetch('models/hst.glb').then(r => { if (!r.ok) throw Error(r.status); return r.arrayBuffer() }), picture('models/room-dark.png'), picture('models/room-light.png')])
  const program = g.createProgram()
  for (const [type, source] of [[g.VERTEX_SHADER, VERTEX], [g.FRAGMENT_SHADER, FRAGMENT]]) { const x = g.createShader(type); g.shaderSource(x, source); g.compileShader(x); g.attachShader(program, x) }
  g.linkProgram(program)
  if (!g.getProgramParameter(program, g.LINK_STATUS)) throw Error(g.getProgramInfoLog(program))
  g.useProgram(program)
  const mesh = unpack(file), at = Object.fromEntries(['turn', 'lens', 'mirror', 'theme', 'sweep', 'power', 'part', 'ghost', 'shake', 'dark', 'light'].map(k => [k, g.getUniformLocation(program, k)]))
  for (const [name, count, type, whole, stride] of [['place', 3, g.SHORT, false, 8], ['normal', 3, g.BYTE, true, 4], ['shade', 4, g.UNSIGNED_BYTE, true, 4]]) {
    const where = g.getAttribLocation(program, name)
    g.bindBuffer(g.ARRAY_BUFFER, g.createBuffer())
    g.bufferData(g.ARRAY_BUFFER, name === 'place' ? new Float32Array(new Int16Array(mesh.place.slice().buffer)).map(v => v * mesh.scale) : mesh[name], g.STATIC_DRAW)
    g.enableVertexAttribArray(where); name === 'place' ? g.vertexAttribPointer(where, 3, g.FLOAT, false, 16, 0) : g.vertexAttribPointer(where, count, type, whole, stride, 0)
  }
  g.bindBuffer(g.ELEMENT_ARRAY_BUFFER, g.createBuffer()); g.bufferData(g.ELEMENT_ARRAY_BUFFER, mesh.index, g.STATIC_DRAW)
  g.pixelStorei(g.UNPACK_FLIP_Y_WEBGL, true); g.pixelStorei(g.UNPACK_COLORSPACE_CONVERSION_WEBGL, g.NONE)
  rooms.forEach((image, i) => {
    g.activeTexture(g.TEXTURE0 + i); g.bindTexture(g.TEXTURE_2D, g.createTexture()); g.texImage2D(g.TEXTURE_2D, 0, g.RGB, g.RGB, g.UNSIGNED_BYTE, image)
    g.texParameteri(g.TEXTURE_2D, g.TEXTURE_MIN_FILTER, g.LINEAR); g.texParameteri(g.TEXTURE_2D, g.TEXTURE_WRAP_T, g.CLAMP_TO_EDGE)
  })
  g.uniform1i(at.dark, 0); g.uniform1i(at.light, 1)
  g.enable(g.DEPTH_TEST); g.depthFunc(g.LEQUAL); g.enable(g.BLEND); g.blendFunc(g.ONE, g.ONE_MINUS_SRC_ALPHA); g.clearColor(0, 0, 0, 0)

  const pose = { yaw: 0, pitch: 0, want: [0, 0], theme: +light() }, born = performance.now()
  let seen = true, running = false, lost = false
  function size() {
    const r = Math.min(devicePixelRatio || 1, innerWidth < 760 ? 1.75 : 2)  // phones have small, dense screens: past this it only costs battery
    canvas.width = canvas.clientWidth * r; canvas.height = canvas.clientHeight * r
    g.viewport(0, 0, canvas.width, canvas.height)
    draw(performance.now())
  }
  function draw(now) {
    const w = canvas.clientWidth, h = canvas.clientHeight
    if (!w || !h || lost) return
    const calm = still.matches, age = calm ? 9 : (now - born) / 1000, t = calm ? 0 : age, open = 1 - Math.pow(1 - Math.min(age / 2.6, 1), 4), away = calm ? 0 : Math.min(scrollY / innerHeight, 1)
    const yaw = -(26 + (1 - open) * 14 + 4.2 * Math.sin(t * .22) + pose.yaw + away * 30) * Math.PI / 180, pitch = (9 + 1.1 * Math.sin(t * .31) + pose.pitch + away * 9) * Math.PI / 180
    const [cy, sy, cp, sp] = [Math.cos(yaw), Math.sin(yaw), Math.cos(pitch), Math.sin(pitch)], k = Math.min(w / 6.5, h / 4.3)
    g.uniformMatrix3fv(at.turn, false, [cy, sp * sy, -cp * sy, 0, cp, sp, sy, -sp * cy, cp * cy])
    g.uniform4f(at.lens, 2 * k / w, 2 * k / h, 0, .06 * k * 4.3 / h)
    g.uniform1f(at.theme, pose.theme); g.uniform1f(at.sweep, .15 + 1.1 * Math.sin(t * .42) + pose.yaw * .03 - (1 - open) * 1.4); g.uniform1f(at.power, open)
    g.clear(g.COLOR_BUFFER_BIT | g.DEPTH_BUFFER_BIT)
    const shape = () => mesh.runs.forEach(([begin, count], i) => { g.uniform1i(at.part, i); g.drawElements(g.TRIANGLES, count, g.UNSIGNED_SHORT, begin) })
    g.uniform1f(at.mirror, -1)
    BLUR.forEach(([x, y], i) => {  // the reflection is the average of a few copies, each with its own depth so nothing shows through it
      g.uniform2f(at.shake, x, y); g.uniform1f(at.ghost, 1 / (i + 1))
      g.clear(g.DEPTH_BUFFER_BIT); g.colorMask(false, false, false, false); shape(); g.colorMask(true, true, true, true); shape()
    })
    g.clear(g.DEPTH_BUFFER_BIT); g.uniform1f(at.mirror, 1); g.uniform1f(at.ghost, 1); shape()
  }
  function frame(now) {
    running = seen && !document.hidden && !still.matches && !lost
    if (!running) return
    pose.yaw += (pose.want[0] - pose.yaw) * .05; pose.pitch += (pose.want[1] - pose.pitch) * .05; pose.theme += (+light() - pose.theme) * .07
    draw(now); requestAnimationFrame(frame)
  }
  const wake = () => { if (!running) { running = true; requestAnimationFrame(frame) } }
  // a mouse turns it a little from anywhere; a finger turns it by dragging sideways on it, and up and down still scrolls the page
  let grip = null
  addEventListener('pointermove', e => {
    if (e.pointerType === 'mouse') pose.want = [(e.clientX / innerWidth - .5) * 20, (e.clientY / innerHeight - .5) * 10]
    else if (grip !== null) pose.want = [Math.max(-34, Math.min(34, (e.clientX - grip) * -.22)), 0]
  }, { passive: true })
  canvas.addEventListener('pointerdown', e => { if (e.pointerType !== 'mouse') grip = e.clientX })
  for (const end of ['pointerup', 'pointercancel']) addEventListener(end, e => { if (e.pointerType !== 'mouse') { grip = null; pose.want = [0, 0] } })
  new IntersectionObserver(([e]) => { seen = e.isIntersecting; if (seen) wake() }).observe(canvas)
  document.addEventListener('visibilitychange', wake); still.addEventListener('change', () => { size(); wake() })
  canvas.addEventListener('webglcontextlost', () => { lost = true; canvas.hidden = true; drawn.style.visibility = '' })
  new ResizeObserver(size).observe(canvas)
  size(); drawn.style.visibility = 'hidden'; wake()
  return () => { if (still.matches) { pose.theme = +light(); draw(performance.now()) } }  // for a change of theme while nothing is moving
}
