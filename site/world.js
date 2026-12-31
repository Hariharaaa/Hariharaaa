// The world from the README's hero, live. Its shapes, materials and places come out of Blender (blender/export_web.py), and so does the storm.
// Loaded only when it is needed. If anything here fails, the page keeps the still picture and the plain links around it.
import * as T from './three.js'

const LOOP = 18  // seconds for the signal to go from the network up to orbit
const V = (x, y, z) => new T.Vector3(x, y, z), clamp = (v, a, b) => Math.max(a, Math.min(b, v)), smooth = (a, b, v) => { const t = clamp((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t) }

// Where the camera goes: what it looks at, how many metres have to fit (wide, tall), and from which side and height (degrees)
const VIEWS = {
  world: { at: [0, -.40, 0], fit: [5.5, 4.5], yaw: 3, pitch: 15.5 },
  yonder: { at: [1.80, 1.28, -1.0], fit: [1.75, 1.25], yaw: 14, pitch: 7 },  // the lander comes to meet its planet
  levee: { at: [.42, 0, .30], fit: [2.9, 2.1], yaw: -13, pitch: 33 },
  machine: { at: [0, -.72, .35], fit: [3.0, 1.5], yaw: -4, pitch: 17 },
  vantage: { at: [0, -1.68, 0], fit: [3.0, 2.0], yaw: -14, pitch: 11 },
  kavrix: { place: 'plaza', up: .12, fit: [.95, .75], yaw: 8, pitch: 34 },
  finotch: { place: 'laptop', up: .06, fit: [.46, .36], yaw: 24, pitch: 20 },
  dusk: { place: 'dome', up: .06, fit: [.70, .52], yaw: -18, pitch: 26 },
}

// ---- the shader: three.js's own physical material, told what each point is made of -------------------------

const VERTEX = `attribute vec4 look; attribute vec2 cell; uniform sampler2D looks;
varying vec4 vBase, vGlow, vPulse; varying vec3 vSpot, vUp; varying vec2 vCell; varying float vWhen, vSeen;
`
const FRAGMENT = `uniform float now, day; varying vec4 vBase, vGlow, vPulse; varying vec3 vSpot, vUp; varying vec2 vCell; varying float vWhen, vSeen;
float dice(vec3 p) { p = fract(p * .3183099 + .1); p *= 17.; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float mist(vec3 x) {
  vec3 i = floor(x), f = fract(x); f = f * f * (3. - 2. * f);
  return mix(mix(mix(dice(i), dice(i + vec3(1, 0, 0)), f.x), mix(dice(i + vec3(0, 1, 0)), dice(i + vec3(1, 1, 0)), f.x), f.y), mix(mix(dice(i + vec3(0, 0, 1)), dice(i + vec3(1, 0, 1)), f.x), mix(dice(i + vec3(0, 1, 1)), dice(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}
float layers(vec3 p) { return mist(p) * .5 + mist(p * 2.1) * .27 + mist(p * 4.3) * .15 + mist(p * 8.7) * .08; }
float rest() { return 1. - smoothstep(.84, .985, now); }  // the lights go down again before the loop closes
vec3 code(int c) { return pow(vec3(float((c >> 16) & 255), float((c >> 8) & 255), float(c & 255)) / 255., vec3(2.2)); }
vec3 two(int dark, int light) { return mix(code(dark), code(light), day); }
`
const BASE = `
float kind = vPulse.w, rough = vGlow.w, metal = vBase.w, wet = 0.; vec3 lit = vGlow.rgb, tilt = vec3(0.);
diffuseColor.rgb = vBase.rgb;
if (kind > .5 && kind < 1.5) {  // the signal: dark until it arrives, brightest as it passes
  float since = now - vWhen, on = smoothstep(0., .02, since) * rest(), head = smoothstep(0., .02, since) * (1. - smoothstep(0., .09, since));
  lit *= (vPulse.x + vPulse.y * on + vPulse.z * head) * .46;
} else if (kind > 1.5 && kind < 2.5) {  // walls with windows
  vec2 c = floor(vCell), f = abs(fract(vCell) - .5); float chance = dice(vec3(c * .731, 3.7)), on = smoothstep(0., .05, now - vWhen) * rest();
  float far = fwidth(vCell.x) + fwidth(vCell.y), glass = step(f.x, .33) * step(f.y, .30) * step(.0005, vCell.y);
  glass = mix(glass, .396 * step(.0005, vCell.y), smoothstep(.5, 1.4, far));
  float share = mix(.17, .13, day) + .24 * on, lamp = mix(step(chance, share), share, smoothstep(.7, 1.8, far));
  diffuseColor.rgb = mix(two(0x7D8189, 0xDADBDF), two(0x20242B, 0x7C828D), glass); rough = mix(.46, .14, glass); metal = .25;
  lit = vec3(1., .479, .147) * glass * lamp * (mix(.8, .7, day) + 3.2 * chance);
} else if (kind > 2.5 && kind < 3.5) {  // land, coloured by height and steepness like a survey map
  float fine = layers(vSpot * 42.), high = vSpot.y + fine * .16 - .08 + layers(vSpot * 5.) * .16 - .08, flatness = normalize(vUp).y;
  vec3 g = mix(two(0x5C5B57, 0xB9B7B1), two(0x33382F, 0x8D9188), smoothstep(0., .03, high));
  g = mix(g, two(0x3C3E3A, 0x96988F), smoothstep(.03, .20, high)); g = mix(g, two(0x55565A, 0xA3A4A8), smoothstep(.20, .36, high)); g = mix(g, two(0x7B7D83, 0xB9BABF), smoothstep(.36, .60, high));
  g = mix(two(0x3A3B40, 0x8B8C92), g, smoothstep(.45, .80, flatness));
  float snow = smoothstep(.40, .56, high) * smoothstep(.40, .68, flatness);
  diffuseColor.rgb = mix(g, code(0xE9EDF4), snow) * (.86 + .28 * fine); rough = mix(.86, .58, snow);
} else if (kind > 3.5 && kind < 4.5) {  // the sea
  vec3 p = vec3(vSpot.x * 15. + vSpot.z * 5., now * 18.85, vSpot.z * 24. - vSpot.x * 7.); float e = .35, fade = 1. / (1. + 60. * fwidth(vSpot.x));
  float a = layers(p); tilt = vec3(a - layers(p + vec3(e, 0, 0)), 0., a - layers(p + vec3(0, 0, e))) * .22 * fade; wet = 1.; diffuseColor.rgb *= mix(.42, .50, day) * (.7 + .6 * a);
} else if (kind > 4.5) {  // Yonder's planet, where vWhen is the height above its sea
  float fine = layers(vSpot * 120.) * .16 - .08, high = vWhen + fine;
  vec3 g = mix(code(0x23272C), code(0x47474A), smoothstep(0., .03, high)); g = mix(g, two(0x66656A, 0x77767A), smoothstep(.03, .22, high)); g = mix(g, code(0x8E8C8C), smoothstep(.22, .52, high)); g = mix(g, code(0xE9E9EB), smoothstep(.52, .80, high));
  float low = step(vWhen, .006); diffuseColor.rgb = mix(g, two(0x0D1116, 0x75838F), low); rough = mix(.86, .24, low);
}`

function dress(uniforms, clear = false) {
  const material = new T.MeshStandardMaterial({ transparent: clear, depthWrite: !clear })
  material.onBeforeCompile = shader => {
    Object.assign(shader.uniforms, uniforms)
    shader.vertexShader = VERTEX + shader.vertexShader.replace('#include <project_vertex>', `#include <project_vertex>
      int id = int(look.x + .5); vBase = texelFetch(looks, ivec2(id, 0), 0); vGlow = texelFetch(looks, ivec2(id, 1), 0); vPulse = texelFetch(looks, ivec2(id, 2), 0);
      vWhen = look.y / 255.; vSeen = look.z / 255.; vCell = cell; vSpot = (modelMatrix * vec4(transformed, 1.)).xyz; vUp = mat3(modelMatrix) * normal;`)
    shader.fragmentShader = FRAGMENT + shader.fragmentShader.replace('#include <color_fragment>', '#include <color_fragment>' + BASE)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = rough;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = metal;')
      .replace('#include <normal_fragment_maps>', 'normal = normalize(normal + (viewMatrix * vec4(tilt, 0.)).xyz);').replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance = lit;')
      .replace('#include <aomap_fragment>', 'reflectedLight.indirectDiffuse *= vSeen; reflectedLight.indirectSpecular *= mix(vSeen, 1., wet) ;')
    if (clear) shader.fragmentShader = shader.fragmentShader.replace('#include <opaque_fragment>', `vec3 shine = min(reflectedLight.directSpecular + reflectedLight.indirectSpecular, vec3(1.2));
      float solid = clamp((1. - vBase.r) * .8 + max(shine.r, max(shine.g, shine.b)), 0., .85); gl_FragColor = vec4(shine / max(solid, .001), solid);`)
  }
  return material
}

const STORM = {
  vertexShader: 'varying vec3 here; varying vec3 eye; void main() { here = position; eye = (inverse(modelMatrix) * vec4(cameraPosition, 1.)).xyz; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
  fragmentShader: `precision highp sampler3D; uniform sampler3D cloud; uniform vec3 size, sun; uniform float day; varying vec3 here, eye;
  float at(vec3 p) { return texture(cloud, vec3(p.x / size.x + .5, .5 - p.z / size.z, p.y / size.y + .5)).r; }
  void main() {
    vec3 way = normalize(here - eye), a = (-size * .5 - here) / way, b = (size * .5 - here) / way, far = max(a, b); float reach = min(far.x, min(far.y, far.z)), bit = reach / 40.;
    vec3 p = here + way * bit * fract(sin(dot(gl_FragCoord.xy, vec2(12.99, 78.23))) * 43758.5); vec4 sum = vec4(0.);
    for (int i = 0; i < 40; i++, p += way * bit) {
      vec2 t = texture(cloud, vec3(p.x / size.x + .5, .5 - p.z / size.z, p.y / size.y + .5)).rg; if (t.r < .015) continue;
      float thick = 1. - exp(-t.r * bit * mix(46., 38., day)), shadow = exp(-1.5 * (at(p + sun * .035) + at(p + sun * .08))); vec3 c = mix(vec3(.17, .20, .25), vec3(.56, .60, .67), day) * (.35 + .65 * t.g) + vec3(1., .96, .90) * mix(.80, .52, day) * shadow * (.3 + .7 * t.g);
      sum += vec4(c, 1.) * thick * (1. - sum.a); if (sum.a > .985) break;
    }
    gl_FragColor = vec4(sum.rgb / max(sum.a, .001), sum.a);
    #include <colorspace_fragment>
  }`,
}

/** The studio, as the metal sees it: the same soft lights as in blender/lighting.py, in the same places. */
function studio(renderer, light) {
  const room = new T.Scene(), k = light ? .62 : 1
  const wall = new T.ShaderMaterial({ side: T.BackSide, uniforms: { day: { value: +light } }, vertexShader: 'varying vec3 d; void main() { d = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
    fragmentShader: `varying vec3 d; uniform float day; void main() { vec3 n = normalize(d); float h = n.y * .5 + .5, dark = mix(mix(.004, .010, smoothstep(0., .5, h)), .10, smoothstep(.5, 1., h));
      float panel = mix(.03, .85, smoothstep(.34, .60, .5 + .5 * sin(n.x * 12.4 + 1.1))); gl_FragColor = vec4(vec3(mix(dark, mix(panel, .95, smoothstep(0., .55, n.y)), day)), 1.); }` })
  room.add(new T.Mesh(new T.SphereGeometry(40, 32, 16), wall))
  for (const [x, y, z, w, h, power, color] of [[-6.2, 4.6, 2.6, 1.6, 1.6, 170 * k, '#FFF1E2'], [.6, 6.2, -1.6, 5.5, 2.4, 170 * k, '#E6EEFF'], [5.6, 1.8, -5, 1.1, 4.2, 620 * k, '#CFE0FF'], [1.5, 2.5, -10, 17, 2.6, (light ? 300 : 190) * k, '#C9DAF5'], [-5.4, .6, -5.2, .8, 4.4, 420 * k, '#DCE6FF'], [-4.6, -.9, 5.4, .55, 4.4, 150 * k, '#F3F6FF'], [5.6, -.8, 4, .4, 4.4, 190 * k, '#E8F0FF']]) {
    const lamp = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ side: T.DoubleSide, color: new T.Color(color).multiplyScalar(power / (Math.PI * w * h)) }))
    lamp.position.set(x, y, z); lamp.lookAt(0, 0, 0); room.add(lamp)
  }
  const maker = new T.PMREMGenerator(renderer), map = maker.fromScene(room, .015, .1, 100).texture
  maker.dispose()
  return map
}

const picture = src => new Promise((yes, no) => { const i = new Image(); i.onload = () => yes(i); i.onerror = no; i.src = src })

/** Our own GLB: whole-number points, so nothing has to be converted on the way to the graphics card. */
function unpack(file) {
  const size = new DataView(file).getUint32(12, true), head = JSON.parse(new TextDecoder().decode(new Uint8Array(file, 20, size))), body = 28 + size
  const read = (i, Kind, wide) => { const a = head.accessors[i], v = head.bufferViews[a.bufferView]; return new Kind(file, body + v.byteOffset, a.count * wide) }
  const parts = head.nodes.map(node => {
    const group = new T.Group()
    group.name = node.name; group.position.fromArray(node.translation)
    group.pieces = head.meshes[node.mesh].primitives.map(({ attributes: a, indices }) => {
      const g = new T.BufferGeometry(), count = head.accessors[a.POSITION].count
      g.setAttribute('position', new T.BufferAttribute(read(a.POSITION, Int16Array, 4), 4))
      g.setAttribute('normal', new T.BufferAttribute(read(a.NORMAL, Int8Array, 4), 4, true))
      g.setAttribute('look', new T.BufferAttribute(read(a._LOOK, Uint8Array, 4), 4))
      g.setAttribute('cell', 'TEXCOORD_0' in a ? new T.BufferAttribute(read(a.TEXCOORD_0, Float32Array, 2), 2) : new T.BufferAttribute(new Uint8Array(count * 2), 2))
      g.setIndex(new T.BufferAttribute(read(indices, Uint16Array, 1), 1))
      return g
    })
    group.unit = node.scale[0]
    return group
  })
  return { parts, about: head.scenes[0].extras }
}

function volume(image, { side, tall, across }) {
  const c = document.createElement('canvas'), g = c.getContext('2d', { willReadFrequently: true }), out = new Uint8Array(side * side * tall * 2)
  c.width = image.width; c.height = image.height; g.drawImage(image, 0, 0)
  const from = g.getImageData(0, 0, c.width, c.height).data, half = image.height / 2
  for (let k = 0, at = 0; k < tall; k++) for (let y = 0; y < side; y++) for (let x = 0; x < side; x++) {
    const i = ((Math.floor(k / across) * side + y) * c.width + (k % across) * side + x) * 4
    out[at++] = from[i] < 6 ? 0 : from[i]; out[at++] = from[i + half * c.width * 4]
  }
  const t = new T.Data3DTexture(out, side, side, tall)
  t.format = T.RGFormat; t.minFilter = t.magFilter = T.LinearFilter; t.unpackAlignment = 1; t.needsUpdate = true
  return t
}

/** A point on an orbit, for an angle in turns. The same sum as in blender/spacecraft.py, with y up. */
function orbit({ wide, deep, tilt, middle }, turns) {
  const a = turns * 2 * Math.PI, [p, q] = tilt.map(d => d * Math.PI / 180), x = wide * Math.cos(a), y = deep * Math.sin(a)
  const y1 = y * Math.cos(p), z1 = y * Math.sin(p), x2 = x * Math.cos(q) + z1 * Math.sin(q), z2 = -x * Math.sin(q) + z1 * Math.cos(q)
  return V(x2 + middle[0], z2 + middle[2], -(y1 + middle[1]))
}

/**
 * Starts the world on `canvas`. `frame()` gives the box, in the canvas's own pixels, that the world should sit in. `light` says whether the page is light.
 * `tell(spots)` gets where each place is on screen, every frame. Returns { visit, theme, under }.
 */
export async function start(canvas, { still, light, frame, tell }) {
  const phone = matchMedia('(max-width: 860px), (pointer: coarse)').matches
  const [file, sheet] = await Promise.all([fetch('models/world.glb').then(r => r.ok ? r.arrayBuffer() : Promise.reject(r.status)), picture('models/storm.webp')])
  const renderer = new T.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' })
  renderer.toneMapping = T.NeutralToneMapping
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = T.PCFShadowMap; renderer.shadowMap.autoUpdate = false
  const { parts, about } = unpack(file), scene = new T.Scene(), camera = new T.PerspectiveCamera(20, 1, .1, 80)

  const looks = Object.fromEntries(Object.entries(about.looks).map(([theme, rows]) => {
    const data = new Float32Array(rows.length * 12)
    rows.forEach((row, i) => { for (let k = 0; k < 3; k++) data.set(row.slice(k * 4, k * 4 + 4), (k * rows.length + i) * 4) })
    const t = new T.DataTexture(data, rows.length, 3, T.RGBAFormat, T.FloatType); t.needsUpdate = true
    return [theme, t]
  }))
  const uniforms = { looks: { value: looks.dark }, now: { value: .8 }, day: { value: 0 } }
  const solid = dress(uniforms), glass = dress(uniforms, true), by = {}
  for (const group of parts) {
    for (const g of group.pieces) {
      const mesh = new T.Mesh(g, group.name === 'glass' ? glass : solid)
      mesh.scale.setScalar(group.unit); mesh.castShadow = group.name === 'still' || group.name === 'city'; mesh.receiveShadow = group.name !== 'glass'; mesh.renderOrder = group.name === 'glass' ? 2 : 0
      group.add(mesh)
    }
    by[group.name] = group; scene.add(group)
  }

  const sun = new T.DirectionalLight('#FFF1E2', 2.6)
  sun.position.set(-6.2, 4.6, 2.6); sun.castShadow = true; sun.shadow.mapSize.setScalar(phone ? 1024 : 2048); sun.shadow.bias = -.0006; sun.shadow.normalBias = .006
  Object.assign(sun.shadow.camera, { left: -2.3, right: 2.3, top: 2.3, bottom: -2.3, near: 3, far: 13 }); scene.add(sun)

  const s = about.storm, storm = new T.Mesh(new T.BoxGeometry(s.half * 2, s.high, s.half * 2), new T.ShaderMaterial({ ...STORM, transparent: true, depthWrite: false, toneMapped: false,
    uniforms: { cloud: { value: volume(sheet, s) }, size: { value: V(s.half * 2, s.high, s.half * 2) }, sun: { value: V(-1, 0, 0) }, day: uniforms.day } }))
  storm.position.fromArray(about.places.storm); storm.position.y += s.high / 2; storm.renderOrder = 1; scene.add(storm)

  const beam = new T.Group(), ray = new T.ShaderMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide, uniforms: { day: uniforms.day },
    vertexShader: 'varying float far, face; void main() { far = .5 - position.y / 1.15; vec4 p = modelViewMatrix * vec4(position, 1.); face = abs(dot(normalize(normalMatrix * normal), normalize(p.xyz))); gl_Position = projectionMatrix * p; }',
    fragmentShader: 'uniform float day; varying float far, face; void main() { gl_FragColor = vec4(1., .84, .62, pow(1. - far, 2.2) * pow(face, 1.6) * mix(.34, .42, day)); }' })
  for (const side of [-1, 1]) { const cone = new T.Mesh(new T.ConeGeometry(.095, 1.15, 40, 1, true), ray); cone.rotation.z = side * Math.PI / 2; cone.position.x = side * .59; cone.renderOrder = 3; beam.add(cone) }
  beam.position.fromArray(about.places.lamp); scene.add(beam)

  // cars, as points of light that follow the roads
  const lanes = about.roads.flatMap(road => {
    const far = [0]; for (let i = 1; i < road.length; i++) far.push(far[i - 1] + Math.hypot(...road[i].map((v, k) => v - road[i - 1][k])))
    return [1, -1].map(turn => ({ road, far, turn, count: Math.floor(far.at(-1) / .074) }))
  })
  const total = lanes.reduce((n, l) => n + l.count, 0), cars = new T.InstancedMesh(new T.SphereGeometry(.0042, 6, 4), new T.MeshBasicMaterial({ color: '#fff' }), total), spot = new T.Matrix4()
  lanes.reduce((n, l) => { for (let i = 0; i < l.count; i++) cars.setColorAt(n + i, l.turn > 0 ? new T.Color('#FFE3BC').multiplyScalar(2.6) : new T.Color('#FF7A4D').multiplyScalar(1.6)); return n + l.count }, 0)
  cars.frustumCulled = false; scene.add(cars)
  function drive(t) {
    let n = 0
    for (const { road, far, turn, count } of lanes) for (let i = 0; i < count; i++) {
      const d = ((i + (turn < 0 ? .5 : 0) + turn * t * 3 + count * 99) % count) / count * far.at(-1); let k = 1; while (far[k] < d) k++
      const f = (d - far[k - 1]) / (far[k] - far[k - 1]), [a, b] = [road[k - 1], road[k]], dx = b[0] - a[0], dz = b[2] - a[2], long = Math.hypot(dx, dz) || 1, side = turn * .0062
      cars.setMatrixAt(n++, spot.makeTranslation(a[0] + dx * f - dz / long * side, a[1] + (b[1] - a[1]) * f + .004, a[2] + dz * f + dx / long * side))
    }
    cars.instanceMatrix.needsUpdate = true
  }

  // a few stars, for the dark
  let seed = 640; const chance = () => (seed = (seed * 16807) % 2147483647) / 2147483647
  const sky = new T.Points(new T.BufferGeometry(), new T.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { ratio: { value: 1 } }, vertexShader: 'attribute float big; uniform float ratio; varying float b; void main() { b = big; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); gl_PointSize = (1. + big * 1.6) * ratio; }', fragmentShader: 'varying float b; void main() { gl_FragColor = vec4(1., 1., 1., (.20 + .6 * b) * (1. - smoothstep(.3, .5, length(gl_PointCoord - .5)))); }' }))
  const stars = Array.from({ length: 700 }, () => { const u = chance() * 2 - 1, a = chance() * 2 * Math.PI, r = Math.sqrt(1 - u * u); return [r * Math.cos(a) * 46, u * 46, r * Math.sin(a) * 46] })
  sky.geometry.setAttribute('position', new T.BufferAttribute(new Float32Array(stars.flat()), 3)); sky.geometry.setAttribute('big', new T.BufferAttribute(new Float32Array(stars.map(() => chance() ** 6)), 1)); scene.add(sky)

  // ---- what moves --------------------------------------------------------------------------------------------
  const gears = about.gears.map(([turns, teeth], i) => [by[i ? `gear.00${i}` : 'gear'], turns, teeth]), cups = ['cups', 'cups.001', 'cups.002'].map(n => by[n]), hover = by.drone.position.clone(), rooms = {}
  const clock = { t: .8 * LOOP, lander: about.begin.craft + .8 }, near = V(...VIEWS.yonder.at)
  const meet = Array.from({ length: 400 }, (_, i) => i / 400).reduce((best, a) => orbit(about.orbits.craft, a).distanceTo(near) < orbit(about.orbits.craft, best).distanceTo(near) ? a : best) - .022
  const lander = V(0, 0, 0)
  function fly(body, way, a, lean) {
    const here = orbit(way, a), up = orbit(way, a + .004).sub(here).normalize().multiplyScalar(lean).add(V(0, 1, 0)).normalize(), back = V(0, 1, 0).addScaledVector(up, -up.y).normalize()
    body.position.copy(here); body.quaternion.setFromRotationMatrix(spot.makeBasis(V(0, 0, 0).crossVectors(back, up), up, back.clone().negate()))
    return here
  }
  function pose() {
    const t = clock.t / LOOP
    uniforms.now.value = t % 1
    lander.copy(fly(by.craft, about.orbits.craft, clock.lander, .8)); fly(by.satellite, about.orbits.satellite, about.begin.satellite + t, .2)
    gears.forEach(([body, turns, teeth]) => { body.rotation.y = 2 * Math.PI * turns / 8 * t })
    cups.forEach((c, i) => { c.rotation.y = 2 * Math.PI / 3 * t * (5 + i) })
    storm.rotation.y = 2 * Math.PI / 3 * t; storm.material.uniforms.sun.value.set(-.76, .56, .32).applyAxisAngle(V(0, 1, 0), -storm.rotation.y)
    beam.rotation.y = -.55 + Math.PI * t
    by.drone.position.copy(hover).add(V(.030 * Math.sin(2 * Math.PI * t), .012 * Math.cos(2 * Math.PI * t), .022 * Math.sin(4 * Math.PI * t)))
    drive(t)
  }

  // ---- the camera --------------------------------------------------------------------------------------------
  let place = 'world', width = 0, height = 0, ratio = Math.min(devicePixelRatio || 1, phone ? 1.75 : 2), box
  const drag = { yaw: 0, pitch: 0, speed: 0 }, lean = { x: 0, y: 0, wantX: 0, wantY: 0 }
  const turnTo = (a, b) => a + ((b - a + 540) % 360 + 360) % 360 - 180  // the short way round
  function goal(name) {
    const v = VIEWS[name], at = v.at ? V(...v.at) : V(...about.places[v.place]).add(V(0, v.up, 0))
    return { at, wide: v.fit[0], tall: v.fit[1], yaw: v.yaw, pitch: v.pitch }
  }
  let from, now = goal('world'), trip = 1
  function aim(dt) {
    const to = goal(place)
    if (trip < 1) {
      trip = Math.min(trip + dt / 2.2, 1)
      const e = trip < .5 ? 8 * trip ** 4 : 1 - (-2 * trip + 2) ** 4 / 2, arch = Math.sin(Math.PI * e) * .22 * Math.abs(Math.log(to.wide / from.wide))
      now = { at: from.at.clone().lerp(to.at, e), wide: Math.exp(Math.log(from.wide) * (1 - e) + Math.log(to.wide) * e + arch), tall: Math.exp(Math.log(from.tall) * (1 - e) + Math.log(to.tall) * e + arch), yaw: from.yaw + (turnTo(from.yaw, to.yaw) - from.yaw) * e, pitch: from.pitch + (to.pitch - from.pitch) * e }
    } else now = { ...to, yaw: turnTo(now.yaw, to.yaw) }
    const idle = still.matches ? 0 : 1, yaw = (now.yaw + drag.yaw + lean.x * 7 + idle * 2.2 * Math.sin(clock.t / LOOP * 2 * Math.PI)) * Math.PI / 180, pitch = clamp(now.pitch + drag.pitch + lean.y * 4, -6, 62) * Math.PI / 180
    const scale = Math.min(box.w / now.wide, box.h / now.tall), far = height / scale / (2 * Math.tan(camera.fov * Math.PI / 360))
    camera.position.set(Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), Math.cos(yaw) * Math.cos(pitch)).multiplyScalar(far).add(now.at)
    camera.near = Math.max(far * .05, .02); camera.far = far + 100; camera.lookAt(now.at)
    camera.setViewOffset(width, height, width / 2 - (box.x + box.w / 2), height / 2 - (box.y + box.h / 2), width, height)
  }

  // ---- places a visitor can point at --------------------------------------------------------------------------
  const marks = { yonder: [lander, .24], levee: [V(...about.places.storm).add(V(-.20, .05, 0)), .62], machine: [V(0, -.78, 1.2), .40], vantage: [V(0, -1.70, .3), .75], kavrix: [V(...about.places.plaza), .24], finotch: [V(...about.places.laptop).add(V(0, .06, 0)), .12], dusk: [V(...about.places.dome).add(V(0, .05, 0)), .19] }
  const spots = {}
  function project() {
    const reach = height / (2 * Math.tan(camera.fov * Math.PI / 360))
    for (const [name, [at, size]] of Object.entries(marks)) {
      const p = at.clone().project(camera), r = size * reach / camera.position.distanceTo(at)
      const behind = name === 'yonder' && hidden(at)
      spots[name] = { x: (p.x + 1) / 2 * width, y: (1 - p.y) / 2 * height, r, seen: !behind && p.z < 1 && Math.abs(p.x) < 1 && Math.abs(p.y) < 1 }
    }
    tell(spots, place, trip)
  }
  function hidden(at) {  // is the world (a cone standing on its tip, roughly) between us and the lander?
    const way = at.clone().sub(camera.position), long = way.length(); way.divideScalar(long)
    for (const [y, r] of [[0, 2], [-.3, 2], [.25, .8], [-.9, 1.68], [-1.6, 1.1]]) { const d = (y - camera.position.y) / way.y; if (d > 0 && d < long && Math.hypot(camera.position.x + way.x * d, camera.position.z + way.z * d) < r) return true }
    return false
  }

  // ---- drawing, only while someone can see it ------------------------------------------------------------------
  let seen = true, running = false, last = 0, slow = 0, count = 0, lost = false
  function theme() {
    const name = light() ? 'light' : 'dark'
    rooms[name] ??= studio(renderer, light())
    scene.environment = rooms[name]; uniforms.looks.value = looks[name]; uniforms.day.value = +light(); sun.intensity = light() ? 1.9 : 2.6; renderer.toneMappingExposure = light() ? 1.0 : 1.12; sky.visible = !light()
    if (!running) draw(0)
  }
  function size() {
    width = canvas.clientWidth; height = canvas.clientHeight; if (!width || !height) return
    box = frame(); renderer.setPixelRatio(ratio); renderer.setSize(width, height, false); sky.material.uniforms.ratio.value = ratio; camera.aspect = width / height
    if (!running) draw(0)
  }
  function draw(dt) { if (!width || lost) return; pose(); aim(dt); camera.updateMatrixWorld(); project(); renderer.render(scene, camera) }
  function step(ms) {
    running = seen && !document.hidden && !still.matches && !lost
    if (!running) { last = 0; return }
    const gap = last ? ms - last : 16, dt = Math.min(gap / 1000, .05); last = ms
    clock.t += dt
    if (place === 'yonder') { const left = Math.ceil(clock.lander - meet - .05) + meet - clock.lander; clock.lander += left * Math.min(dt * 1.5, 1) + .006 * Math.sin(clock.t * .5) * dt }  // it hurries round to the planet, then drifts
    else clock.lander += dt / (LOOP * 2.4)
    lean.x += (lean.wantX - lean.x) * .05; lean.y += (lean.wantY - lean.y) * .05
    if (!grip) { drag.yaw += drag.speed; drag.speed *= .94; if (place !== 'world' || Math.abs(drag.yaw) > 180) drag.yaw *= .985; drag.pitch *= .985 }
    draw(dt)
    slow += gap; if (++count === 45) { const mean = slow / count; slow = count = 0; if (mean > 24 && mean < 200 && ratio > .9) { ratio = Math.max(ratio * .8, .9); size() } }  // too much for this machine: fewer pixels
    requestAnimationFrame(step)
  }
  const wake = () => { if (!running && !lost) { running = true; last = 0; requestAnimationFrame(step) } }

  let grip = null
  canvas.addEventListener('pointerdown', e => { grip = { x: e.clientX, y: e.clientY, mouse: e.pointerType === 'mouse' }; drag.speed = 0; if (grip.mouse) canvas.setPointerCapture(e.pointerId) })
  addEventListener('pointermove', e => {
    if (grip) {
      const dx = e.clientX - grip.x, dy = e.clientY - grip.y; grip.x = e.clientX; grip.y = e.clientY
      drag.speed = -dx * .22; drag.yaw += drag.speed; if (grip.mouse) drag.pitch = clamp(drag.pitch + dy * .15, -24, 42)
      if (still.matches) draw(0)
    } else if (e.pointerType === 'mouse') { lean.wantX = e.clientX / innerWidth - .5; lean.wantY = e.clientY / innerHeight - .5 }
  }, { passive: true })
  for (const end of ['pointerup', 'pointercancel']) addEventListener(end, () => { grip = null })
  new IntersectionObserver(([e]) => { seen = e.isIntersecting; if (seen) wake() }).observe(canvas)
  document.addEventListener('visibilitychange', wake); still.addEventListener('change', () => { draw(0); wake() })
  canvas.addEventListener('webglcontextlost', () => { lost = true; canvas.dispatchEvent(new Event('gone')) })

  pose(); size(); theme()
  renderer.shadowMap.needsUpdate = true; draw(0)
  new ResizeObserver(size).observe(canvas); wake()
  return {
    theme,
    visit(name) { from = { ...now, at: now.at.clone(), yaw: now.yaw + drag.yaw, pitch: now.pitch + drag.pitch }; drag.yaw = drag.pitch = drag.speed = 0; place = name; trip = still.matches ? 1 : 0; if (still.matches) { if (name === 'yonder') clock.lander = meet;  now = goal(name); draw(0) } else wake() },
    under(x, y) { return Object.entries(spots).filter(([, p]) => p.seen && Math.hypot(p.x - x, p.y - y) < Math.max(p.r, 14)).sort((a, b) => a[1].r - b[1].r)[0]?.[0] },
  }
}
