// The Intelligence Core from the README's hero, live. Its geometry comes out of Blender (blender/workshop/export_web.py).
// Loaded only when it is needed. If anything here fails, the page keeps the still picture and the plain links around it.
import * as T from './three.js'

const V = (x, y, z) => new T.Vector3(x, y, z), clamp = (v, a, b) => Math.max(a, Math.min(b, v)), smooth = (a, b, v) => { const t = clamp((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t) }
const TAU = 2 * Math.PI, HEART = -.36  // how deep the heart sits

// Where the camera goes: what it looks at, how much has to fit (wide, tall), and from which side and height (degrees). `layer` is the part of the core it belongs to
const VIEWS = {
  core: { at: [0, -.24, 0], fit: [3.9, 4.25], yaw: -24, pitch: 9 },
  apart: { at: [0, -.12, 1.15], fit: [5.1, 4.2], yaw: -58, pitch: 14 },
  heart: { layer: 'heart', at: [0, 0, -.16], fit: [1.75, 1.45], yaw: -15, pitch: 9 },
  dusk: { layer: 'iris', at: [0, 0, .05], fit: [1.85, 1.5], yaw: -27, pitch: 14 },
  vantage: { layer: 'gears', at: [.52, .56, 0], fit: [1.45, 1.1], yaw: -24, pitch: 12 },
  kavrix: { layer: 'bearing', at: [-.78, .80, 0], fit: [.95, .75], yaw: 26, pitch: 20 },
  yonder: { layer: 'ring a', at: [.62, .80, .08], fit: [1.9, 1.4], yaw: -26, pitch: 18 },
  levee: { layer: 'locks', at: [.42, .35, .16], fit: [3.0, 2.7], yaw: -34, pitch: 16 },
  finotch: { layer: 'glass', at: [0, 0, .12], fit: [2.9, 2.4], yaw: -47, pitch: 13 },
}
const NEAR = [['heart', .335], ['dusk', .606], ['vantage', 1.064], ['kavrix', 1.168], ['yonder', 1.43], ['levee', 1.66]]  // which part is under the pointer: radii from the middle outwards

// ---- the shader: three.js's own physical material, with a lathe's grain, baked shadows and the heart's light -----------------

const VERTEX = `attribute float seen; varying float vSeen; varying vec3 vSpot, vLocal, vFacing, vOut, vAxis;
`
const FRAGMENT = `uniform float now, heat, apart, hot, on; uniform vec3 heart; varying float vSeen; varying vec3 vSpot, vLocal, vFacing, vOut, vAxis;
float dice(vec3 p) { p = fract(p * .3183099 + .1); p *= 17.; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float mist(vec3 x) {
  vec3 i = floor(x), f = fract(x); f = f * f * (3. - 2. * f);
  return mix(mix(mix(dice(i), dice(i + vec3(1, 0, 0)), f.x), mix(dice(i + vec3(0, 1, 0)), dice(i + vec3(1, 1, 0)), f.x), f.y), mix(mix(dice(i + vec3(0, 0, 1)), dice(i + vec3(1, 0, 1)), f.x), mix(dice(i + vec3(0, 1, 1)), dice(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}
const vec3 ORANGE = vec3(1., .072, .004);
`
const ROUGH = `
float far = length(vLocal.xy), roughnessFactor = roughness;
if (metalness > .3) {
  float worn = mist(vSpot * 3.1) * .6 + mist(vSpot * 7.7) * .4, ridge = far * 170. + vLocal.z * 60., clearly = 1. - smoothstep(.3, 1.1, fwidth(ridge));
  roughnessFactor += (worn - .5) * .16 + (TURNED ? (mist(vec3(ridge, 1.7, 0.)) - .5) * .22 * clearly : (mist(vLocal * 150.) - .5) * .08 * (1. - smoothstep(.3, 1.1, fwidth(vLocal.x * 150.))));
}
roughnessFactor = clamp(roughnessFactor, .05, 1.);`
const GLOW = {  // what shines by itself
  metal: '', plain: '', glass: '',
  lamp: 'totalEmissiveRadiance = emissive * on * 1.2;',
  trace: 'float wave = fract(now * .22 + length(vLocal.xy) * .9 + .13 * sin(9. * atan(vLocal.y, vLocal.x))); totalEmissiveRadiance = ORANGE * heat * (.10 + 2.4 * smoothstep(.80, .98, wave) * (1. - smoothstep(.98, 1., wave)));',
  ember: `float facing = clamp(dot(normal, normalize(vViewPosition)), 0., 1.), swirl = mist(vLocal * 9. + vec3(0., 0., now * .5)) * .6 + mist(vLocal * 21. - vec3(now * .4, 0., 0.)) * .4, h = clamp(facing * .92 + swirl * .34 - .14, 0., 1.);
    totalEmissiveRadiance = mix(mix(vec3(.39, .010, 0.), vec3(1., .057, .0024), smoothstep(.05, .42, h)), vec3(1., .33, .055), smoothstep(.5, 1., h)) * mix(.04, 1.35, heat);`,
}
const LIT = `
{ // the heart lights up what is around it, and the part someone points at gets an edge of light
  vec3 way = heart - vSpot; float d2 = dot(way, way), d = sqrt(d2);
  totalEmissiveRadiance += ORANGE * heat * (diffuseColor.rgb * .8 + .03) * max(dot(normalize(vFacing), way / d) * .85 + .15, 0.) * .17 / (d2 + .05) * smoothstep(1.7, .3, d) * mix(.4 + .6 * vSeen, 1., apart);
  totalEmissiveRadiance += ORANGE * hot * (.03 + .9 * pow(1. - clamp(dot(normal, normalize(vViewPosition)), 0., 1.), 3.));
}`
// Metal from a lathe has rings, and they pull every reflection out towards the edge. The same sum as in three's anisotropic material
const PULLED = `
#if defined( USE_ENVMAP ) && defined( RE_IndirectSpecular )
  vec3 along = normalize(cross(normalize(vAxis), normalize(vOut) + 1e-5)), bent = normalize(cross(cross(along, geometryViewDir), along));
  float flat_ = smoothstep(.55, .95, abs(dot(geometryNormal, normalize(vAxis))));
  iblIrradiance += getIBLIrradiance(geometryNormal);
  radiance += getIBLRadiance(geometryViewDir, normalize(mix(geometryNormal, bent, flat_ * .52)), material.roughness);
#endif`

function dress({ kind, color, metal, rough, turned, glow }, uniforms, own) {
  const clear = kind === 'glass', m = new T.MeshStandardMaterial({ metalness: metal, roughness: rough, transparent: clear, depthWrite: !clear })
  m.color.setRGB(...color); if (glow) m.emissive.setRGB(...glow)
  m.onBeforeCompile = shader => {
    Object.assign(shader.uniforms, uniforms, own)
    shader.vertexShader = VERTEX + shader.vertexShader.replace('#include <project_vertex>', `#include <project_vertex>
      vec4 real = vec4(transformed, 1.); vAxis = normalMatrix * vec3(0., 0., 1.); vOut = normalMatrix * vec3(position.xy, 0.); vLocal = position * ${UNIT};
      #ifdef USE_INSTANCING
        real = instanceMatrix * real;
      #endif
      vSpot = (modelMatrix * real).xyz; vFacing = mat3(modelMatrix) * normal; vSeen = seen;`)
    shader.fragmentShader = FRAGMENT + shader.fragmentShader.replace('#include <roughnessmap_fragment>', ROUGH.replace('TURNED', turned)).replace('#include <emissivemap_fragment>', GLOW[kind] + (clear || kind === 'ember' ? '' : LIT))
      .replace('#include <aomap_fragment>', 'float open_ = mix(vSeen * vSeen, 1., apart * .6); reflectedLight.indirectDiffuse *= open_; reflectedLight.indirectSpecular *= mix(open_, 1., .12); reflectedLight.directSpecular *= mix(open_, 1., .3);')
    if (turned) shader.fragmentShader = shader.fragmentShader.replace('#include <lights_fragment_maps>', PULLED)
    if (clear) shader.fragmentShader = shader.fragmentShader.replace('#include <opaque_fragment>', `vec3 shine = min(reflectedLight.directSpecular + reflectedLight.indirectSpecular, vec3(1.)) + ORANGE * hot * pow(1. - clamp(dot(normal, normalize(vViewPosition)), 0., 1.), 2.);
      float solid = clamp(.05 + max(shine.r, max(shine.g, shine.b)), 0., .8); gl_FragColor = vec4(shine / max(solid, .001), solid);`)
  }
  m.customProgramCacheKey = () => kind + turned
  return m
}
const UNIT = (2.5 / 32767).toFixed(10)

/** The workshop, as the metal sees it: a dark hall (or a white one) with softboxes and one long strip overhead. */
function studio(renderer, light) {
  const room = new T.Scene(), k = light ? .55 : 1
  const wall = new T.ShaderMaterial({ side: T.BackSide, uniforms: { day: { value: +light } }, vertexShader: 'varying vec3 d; void main() { d = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
    fragmentShader: `varying vec3 d; uniform float day; void main() { vec3 n = normalize(d); float up = n.y * .5 + .5, dark = mix(mix(.004, .020, smoothstep(0., .5, up)), .12, smoothstep(.55, 1., up)), pale = mix(.16, .92, smoothstep(.30, .80, up)) * mix(.55, 1., smoothstep(-.4, .7, sin(n.x * 7. + 1.)));
      gl_FragColor = vec4(vec3(mix(dark, pale, day)), 1.); }` })
  room.add(new T.Mesh(new T.SphereGeometry(40, 32, 16), wall))
  for (const [x, y, z, w, h, power, color] of [[-6.5, 5.2, 5.5, 3.4, 2.4, 760, '#FFF0E0'], [0, 7.5, 3.0, 11, .9, 420, '#F4F6FF'], [6.8, 2.2, 3.4, .8, 5.5, 330, '#CFE0FF'], [-7.5, 1.0, -2, 1.0, 6, 300, '#CFE0FF'], [3.5, -3.4, 6, 4.5, .3, 9, '#FF7A3C'], [-1.5, .6, 9.5, 7, 1.6, 150, '#EEF2F8'], [4.4, -1.7, 8.6, 4.2, 1.1, 130, '#FFF3E6'], [5.5, 3.5, -7, 4, 4, 420, '#D8E4FF']]) {
    const lamp = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ side: T.DoubleSide, color: new T.Color(color).multiplyScalar(power * k / (Math.PI * w * h)) }))
    lamp.position.set(x, y, z); lamp.lookAt(0, 0, 0); room.add(lamp)
  }
  const maker = new T.PMREMGenerator(renderer), map = maker.fromScene(room, .012, .1, 100).texture
  maker.dispose()
  return map
}

/** Reads our GLB: whole-number points go to the graphics card as they are. Parts that share a mesh share it here too. */
function unpack(file, uniforms) {
  const size = new DataView(file).getUint32(12, true), head = JSON.parse(new TextDecoder().decode(new Uint8Array(file, 20, size))), body = 28 + size
  const read = (i, Kind, wide) => { const a = head.accessors[i], v = head.bufferViews[a.bufferView]; return new Kind(file, body + v.byteOffset, a.count * wide) }
  const meshes = head.meshes.map(m => m.primitives.map(({ attributes: a, indices, material }) => {
    const g = new T.BufferGeometry()
    g.setAttribute('position', new T.BufferAttribute(read(a.POSITION, Int16Array, 4), 4))
    g.setAttribute('normal', new T.BufferAttribute(read(a.NORMAL, Int8Array, 4), 4, true))
    g.setAttribute('seen', new T.BufferAttribute(read(a._SEEN, Uint8Array, 4).filter((_, i) => i % 4 === 0), 1, true))
    g.setIndex(new T.BufferAttribute(read(indices, Uint16Array, 1), 1))
    return [g, head.materials[material]]
  }))
  const by = {}, layers = {}
  const build = (index, own, spare) => {
    const node = head.nodes[index], thing = new T.Group()
    thing.name = node.name; thing.position.fromArray(node.translation); if (node.rotation) thing.rotation.z = 2 * Math.atan2(node.rotation[2], node.rotation[3])
    ;(by[node.name] ??= []).push(thing)
    if (node.name === 'lock') own = { ...own, on: { value: 0 } }  // each has a lamp of its own
    thing.own = own
    const spin = new T.Matrix4(), many = node.name === 'balls' && node.children.map(c => head.nodes[c])
    for (const [g, look] of many ? meshes[many[0].mesh] : node.mesh === undefined ? [] : meshes[node.mesh]) {
      const key = look.name + JSON.stringify(look.pbrMetallicRoughness), p = look.pbrMetallicRoughness
      const material = spare[key + (own.on ? own.on.id ??= Math.random() : '')] ??= dress({ kind: look.name, color: p.baseColorFactor.slice(0, 3), metal: p.metallicFactor, rough: p.roughnessFactor, turned: look.extras.grain === 'turned', glow: look.emissiveFactor }, uniforms, own)
      const mesh = many ? new T.InstancedMesh(g, material, many.length) : new T.Mesh(g, material)
      if (many) { many.forEach((n, i) => mesh.setMatrixAt(i, spin.makeTranslation(...n.translation).scale(V(...n.scale)))); mesh.frustumCulled = false } else mesh.scale.fromArray(node.scale)
      mesh.castShadow = mesh.receiveShadow = look.name !== 'glass'; mesh.renderOrder = look.name === 'glass' ? 2 : 0
      thing.add(mesh)
    }
    if (!many) node.children?.forEach(c => thing.add(build(c, own, spare)))
    return thing
  }
  const all = new T.Group()
  for (const i of head.scenes[0].nodes) { const own = { hot: { value: 0 }, on: { value: 1 } }, layer = build(i, own, {}); layers[layer.name] = layer; all.add(layer) }
  return { all, by, layers, about: head.scenes[0].extras }
}

/**
 * Starts the core on `canvas`. `frame()` gives the box, in the canvas's own pixels, that it should sit in. `light` says whether the page is light.
 * `tell(spots)` gets where each part is on screen, every frame. Returns { visit, set, theme, under, point, turn, picture }.
 */
export async function start(canvas, { still, light, frame, tell }) {
  const phone = matchMedia('(max-width: 860px), (pointer: coarse)').matches
  const file = await fetch('models/core.glb').then(r => r.ok ? r.arrayBuffer() : Promise.reject(r.status))
  const renderer = new T.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' })
  renderer.toneMapping = T.NeutralToneMapping; renderer.shadowMap.enabled = true; renderer.shadowMap.type = T.PCFShadowMap; renderer.shadowMap.autoUpdate = false
  const uniforms = { now: { value: 0 }, heat: { value: 0 }, apart: { value: 0 }, heart: { value: V(0, 0, HEART) } }
  const { all, by, layers, about } = unpack(file, uniforms), scene = new T.Scene(), camera = new T.PerspectiveCamera(22, 1, .1, 80)
  scene.add(all)

  const sun = new T.DirectionalLight('#FFEBD6', 2.2)
  sun.position.set(-4.4, 4.8, 5.2); sun.castShadow = true; sun.shadow.mapSize.setScalar(phone ? 1024 : 2048); sun.shadow.bias = -.0008; sun.shadow.normalBias = .010
  Object.assign(sun.shadow.camera, { left: -2.6, right: 2.6, top: 2.6, bottom: -2.6, near: 2, far: 13 }); scene.add(sun)

  const soft = (color, power, middle) => new T.ShaderMaterial({ transparent: true, depthWrite: false, depthTest: middle, toneMapped: false, uniforms: { much: { value: 0 } }, vertexShader: 'varying vec2 p; void main() { p = position.xy; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
    fragmentShader: `uniform float much; varying vec2 p; void main() { float d = length(p) * 2.; gl_FragColor = vec4(${color}, much * pow(max(1. - d, 0.), ${power})); }` })
  const halo = new T.Mesh(new T.PlaneGeometry(1, 1), soft('1., .36, .12', '2.2', false)), ground = new T.Mesh(new T.PlaneGeometry(1, 1), soft('0., 0., 0.', '1.3', true))
  halo.scale.setScalar(2.5); halo.renderOrder = 3; ground.rotation.x = -Math.PI / 2; ground.position.y = -2.02; ground.scale.set(5.4, 3.6, 1); ground.renderOrder = -1; scene.add(halo, ground)

  // ---- what moves --------------------------------------------------------------------------------------------
  const want = { iris: 1, apart: 0 }, is = { iris: 0, apart: 0, heat: 0, teeth: 0, a: 0, b: 0, locks: about.locks.map(() => 1) }, clock = { t: 0 }
  let place = 'core', hot
  const lift = name => { const order = Object.keys(about.apart), i = order.indexOf(name); return i < 0 ? 0 : about.apart[name] * smooth(.10 + .02 * (order.length - i), .76 + .02 * (order.length - i), is.apart) }  // the front ones leave first
  const near = (a, b, speed, dt) => a + (b - a) * (1 - Math.exp(-dt * speed)), toward = (a, b, step) => a + clamp(b - a, -step, step)
  function pose(dt) {
    const quiet = still.matches, t = clock.t += dt
    is.apart = quiet ? want.apart : toward(is.apart, want.apart, dt / 2.4)
    const breath = place === 'dusk' && !quiet ? .5 + .5 * Math.cos(t * .9) : 1
    is.iris = quiet ? want.iris : near(is.iris, want.iris * breath, 2.6, dt)
    is.heat = quiet ? want.iris : near(is.heat, .12 + .88 * want.iris, 1.4, dt)
    is.teeth += dt * (place === 'vantage' ? 3.4 : 1.9)
    const step = Math.floor(t / 1.8) + smooth(0, .55, t / 1.8 % 1)  // on a visit the rings go from mark to mark
    is.a = place === 'yonder' ? near(is.a, step * Math.PI / 15, 5, dt) : is.a + dt * .07
    is.b = place === 'yonder' ? near(is.b, -step * Math.PI / 30, 5, dt) : is.b - dt * .05
    is.locks = is.locks.map((k, i) => { const goal = is.apart > .02 || want.apart ? 0 : place === 'levee' && !quiet ? smooth(.4 + i * .5, .9 + i * .5, t % 7) * (1 - smooth(5.4, 6.2, t % 7)) : 1; return quiet ? goal : near(k, goal, 6, dt) })

    uniforms.now.value = t; uniforms.apart.value = is.apart; uniforms.heat.value = is.heat * (.95 + .05 * Math.sin(t * 2.1))
    for (const [name, layer] of Object.entries(layers)) {
      layer.position.z = lift(name) + (name === 'gears' ? -.03 : 0)
      const u = layer.own.hot; u.value = near(u.value, name !== 'cradle' && hot && VIEWS[hot]?.layer === name ? 1 : 0, quiet ? 99 : 9, dt || 1)
    }
    layers['ring b'].own.hot.value = Math.max(layers['ring b'].own.hot.value, layers['ring a'].own.hot.value)
    const [sun_, planet, ring] = about.teeth
    by.sun[0].rotation.z = TAU * is.teeth / sun_; by.ring[0].rotation.z = about.lead - TAU * is.teeth / ring
    by.planet.forEach((g, i) => { g.rotation.z = about.planets[i] - TAU * is.teeth / planet })
    by.blade.forEach((g, i) => { g.rotation.z = about.blades[i] + about.shut * (1 - is.iris) })
    by.lock.forEach((g, i) => { g.rotation.z = about.locks[i] + 1.745 * (1 - is.locks[i]); g.own.on.value = Math.max(is.locks[i] * 2 - 1, 0) })
    layers['ring a'].rotation.z = is.a; layers['ring b'].rotation.z = is.b; by.balls[0].rotation.z = is.a / 2 + (place === 'kavrix' ? t * .12 : 0)
    uniforms.heart.value.z = HEART + layers.heart.position.z; halo.position.set(0, 0, uniforms.heart.value.z + .3)
  }

  // ---- the camera --------------------------------------------------------------------------------------------
  let width = 0, height = 0, ratio = Math.min(devicePixelRatio || 1, phone ? 1.75 : 2), box
  const drag = { yaw: 0, pitch: 0, speed: 0 }, lean = { x: 0, y: 0, wantX: 0, wantY: 0 }
  const turnTo = (a, b) => a + ((b - a + 540) % 360 + 360) % 360 - 180  // the short way round
  function goal() {
    const v = VIEWS[place === 'core' && want.apart ? 'apart' : place], far = v.layer && want.apart ? about.apart[v.layer] ?? 0 : 0
    return { at: V(...v.at).add(V(0, 0, far)), wide: v.fit[0], tall: v.fit[1], yaw: far ? -38 : v.yaw, pitch: v.pitch }
  }
  let to = goal(), from, now = goal(), trip = 1
  const leave = () => { from = { ...now, at: now.at.clone(), yaw: now.yaw + drag.yaw, pitch: now.pitch + drag.pitch }; drag.yaw = drag.pitch = drag.speed = 0; to = goal(); trip = still.matches ? 1 : 0 }
  function aim(dt) {
    if (trip < 1) {
      trip = Math.min(trip + dt / 2, 1)
      const e = trip < .5 ? 8 * trip ** 4 : 1 - (-2 * trip + 2) ** 4 / 2, arch = Math.sin(Math.PI * e) * .16 * Math.abs(Math.log(to.wide / from.wide)), mix = (a, b) => a + (b - a) * e, grow = (a, b) => Math.exp(mix(Math.log(a), Math.log(b)) + arch)
      now = { at: from.at.clone().lerp(to.at, e), wide: grow(from.wide, to.wide), tall: grow(from.tall, to.tall), yaw: mix(from.yaw, turnTo(from.yaw, to.yaw)), pitch: mix(from.pitch, to.pitch) }
    } else now = { ...to, yaw: turnTo(now.yaw, to.yaw) }
    const sway = still.matches ? 0 : 2.4 * Math.sin(clock.t * .35), yaw = (now.yaw + drag.yaw + lean.x * 8 + sway) * Math.PI / 180, pitch = clamp(now.pitch + drag.pitch + lean.y * 4, -12, 66) * Math.PI / 180
    const scale = Math.min(box.w / now.wide, box.h / now.tall), far = height / scale / (2 * Math.tan(camera.fov * Math.PI / 360))
    camera.position.set(Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), Math.cos(yaw) * Math.cos(pitch)).multiplyScalar(far).add(now.at)
    camera.near = Math.max(far * .05, .02); camera.far = far + 60; camera.lookAt(now.at)
    camera.setViewOffset(width, height, width / 2 - (box.x + box.w / 2), height / 2 - (box.y + box.h / 2), width, height)
    halo.quaternion.copy(camera.quaternion)
    halo.material.uniforms.much.value = (light() ? .34 : .42) * is.heat * is.iris * smooth(.1, .7, Math.cos(yaw) * Math.cos(pitch))
  }

  // ---- parts a visitor can point at ---------------------------------------------------------------------------
  const marks = { heart: [0, 0, HEART + .2], dusk: [.33, -.33, .09], vantage: [.62, .62, .08], kavrix: [-.79, -.79, .02], yonder: [-.93, .93, .09], levee: [1.32, .76, .2], finotch: [.0, 1.06, .08] }
  const spots = {}, spot = V(0, 0, 0)
  function project() {
    for (const [name, at] of Object.entries(marks)) {
      spot.set(at[0], at[1], at[2] + layers[VIEWS[name].layer].position.z).project(camera)
      spots[name] = { x: (spot.x + 1) / 2 * width, y: (1 - spot.y) / 2 * height, seen: Math.abs(spot.x) < 1 && Math.abs(spot.y) < 1 }
    }
    tell(spots, place, !!want.apart)
  }
  function under(x, y) {
    if (Math.cos((now.yaw + drag.yaw) * Math.PI / 180) < .2) return  // from behind there is nothing to name
    if (is.apart > .5) return Object.entries(spots).map(([name, p]) => [name, Math.hypot(p.x - x, p.y - y)]).filter(p => p[1] < 46).sort((a, b) => a[1] - b[1])[0]?.[0]
    const way = V(x / width * 2 - 1, 1 - y / height * 2, .5).unproject(camera).sub(camera.position), k = (.08 - camera.position.z) / way.z, r = Math.hypot(camera.position.x + way.x * k, camera.position.y + way.y * k)
    return k > 0 ? NEAR.find(([, far]) => r < far)?.[0] : undefined
  }

  // ---- drawing, only while someone can see it ------------------------------------------------------------------
  let seen = true, running = false, last = 0, slow = 0, count = 0, lost = false
  const rooms = {}
  function theme() {
    const name = light() ? 'light' : 'dark'
    scene.environment = rooms[name] ??= studio(renderer, light()); sun.intensity = light() ? 1.5 : 2.2; renderer.toneMappingExposure = light() ? .98 : 1.1; ground.material.uniforms.much.value = light() ? .42 : .85
    if (!running) draw(0)
  }
  function size() {
    width = canvas.clientWidth; height = canvas.clientHeight; if (!width || !height) return
    box = frame(); renderer.setPixelRatio(ratio); renderer.setSize(width, height, false); camera.aspect = width / height
    if (!running) draw(0)
  }
  function draw(dt) { if (!width || lost) return; pose(dt); aim(dt); camera.updateMatrixWorld(); project(); renderer.shadowMap.needsUpdate = !phone || !dt || trip < 1; renderer.render(scene, camera) }
  function step(ms) {
    running = seen && !document.hidden && !still.matches && !lost
    if (!running) { last = 0; return }
    const gap = last ? ms - last : 16, dt = Math.min(gap / 1000, .05); last = ms
    lean.x += (lean.wantX - lean.x) * .05; lean.y += (lean.wantY - lean.y) * .05
    if (!grip) { drag.yaw += drag.speed; drag.speed *= .94; if (place !== 'core') { drag.yaw *= .985; drag.pitch *= .985 } }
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
      drag.speed = -dx * .13; drag.yaw += drag.speed; if (grip.mouse) drag.pitch = clamp(drag.pitch + dy * .16, -30, 56)
      if (still.matches) draw(0)
    } else if (e.pointerType === 'mouse') { lean.wantX = e.clientX / innerWidth - .5; lean.wantY = e.clientY / innerHeight - .5 }
  }, { passive: true })
  for (const end of ['pointerup', 'pointercancel']) addEventListener(end, () => { grip = null })
  new IntersectionObserver(([e]) => { seen = e.isIntersecting; if (seen) wake() }).observe(canvas)
  document.addEventListener('visibilitychange', wake); still.addEventListener('change', () => { draw(0); wake() })
  canvas.addEventListener('webglcontextlost', () => { lost = true; canvas.dispatchEvent(new Event('gone')) })

  size(); theme(); new ResizeObserver(size).observe(canvas); wake()
  const redraw = () => { if (still.matches) draw(0) }
  return {
    theme, under,
    visit(name) { place = name; clock.t = 0; leave(); redraw() },
    set(what, value) { want[what] = value; if (what === 'apart') leave(); redraw() },
    point(name) { hot = name; redraw() },
    turn(yaw, pitch) { still.matches ? drag.yaw += yaw : drag.speed += yaw * .06; drag.pitch = clamp(drag.pitch + pitch, -30, 56); redraw() },
    /** The still for browsers without WebGL is made with this: see docs/MAINTAINING.md. */
    picture() { is.iris = is.heat = 1; draw(0); return canvas.toDataURL('image/webp', .9) },
  }
}
