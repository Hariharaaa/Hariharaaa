// Drawing for the hero terrain, the star field and the crowd, plus the contour lines they share.

const clamp = (v, a, b) => Math.max(a, Math.min(b, v))
const hash = (x, y, k = 0) => { let n = Math.imul(x, 374761393) ^ Math.imul(y, 668265263) ^ Math.imul(k, 1274126177); n = Math.imul(n ^ (n >>> 13), 1103515245); return ((n ^ (n >>> 16)) >>> 0) / 4294967296 }
const ease = t => t * t * (3 - 2 * t)
function noise(x, y, k) {
  const a = Math.floor(x), b = Math.floor(y), u = ease(x - a), v = ease(y - b)
  const top = hash(a, b, k) * (1 - u) + hash(a + 1, b, k) * u, low = hash(a, b + 1, k) * (1 - u) + hash(a + 1, b + 1, k) * u
  return (top * (1 - v) + low * v) * 2 - 1
}

/** Marching squares over a grid of values. Calls line(level, x1, y1, x2, y2) for every piece. */
function contour(grid, cols, rows, step, levels, line) {
  for (let j = 0; j < rows - 1; j++) for (let i = 0; i < cols - 1; i++) {
    const k = j * cols + i, a = grid[k], b = grid[k + 1], c = grid[k + cols + 1], d = grid[k + cols]
    const low = Math.min(a, b, c, d), high = Math.max(a, b, c, d)
    for (let n = 0; n < levels.length; n++) {
      const v = levels[n]
      if (v <= low || v > high) continue
      const x = i * step, y = j * step, p = []
      if ((a < v) !== (b < v)) p.push(x + step * (v - a) / (b - a), y)
      if ((b < v) !== (c < v)) p.push(x + step, y + step * (v - b) / (c - b))
      if ((d < v) !== (c < v)) p.push(x + step * (v - d) / (c - d), y + step)
      if ((a < v) !== (d < v)) p.push(x, y + step * (v - a) / (d - a))
      line(n, p[0], p[1], p[2], p[3])
      if (p.length > 4) line(n, p[4], p[5], p[6], p[7])
    }
  }
}

export function contourPaths(field, w, h, step, levels) {
  const cols = Math.ceil(w / step) + 1, rows = Math.ceil(h / step) + 1, grid = new Float32Array(cols * rows), out = levels.map(() => '')
  for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) grid[j * cols + i] = field(i * step, j * step)
  contour(grid, cols, rows, step, levels, (n, a, b, c, d) => { out[n] += `M${a.toFixed(1)} ${b.toFixed(1)}L${c.toFixed(1)} ${d.toFixed(1)}` })
  return out
}

function fit(canvas) {
  const r = Math.min(devicePixelRatio || 1, 2), w = canvas.clientWidth, h = canvas.clientHeight, g = canvas.getContext('2d')
  canvas.width = w * r; canvas.height = h * r
  g.setTransform(r, 0, 0, r, 0, 0)
  return { g, w, h }
}

const mix = (a, b, t) => `rgb(${a.map((v, i) => Math.round(v + (b[i] - v) * clamp(t, 0, 1)))})`

// ---- the H, as land you can push up --------------------------------------------------------

function mark(x, y) {  // distance to the letter, same shape as the README's hero
  const box = (cx, cy, hw, hh) => { const qx = Math.abs(x - cx) - hw + 9, qy = Math.abs(y - cy) - hh + 9; return Math.hypot(Math.max(qx, 0), Math.max(qy, 0)) + Math.min(Math.max(qx, qy), 0) - 9 }
  let d = box(-74, 0, 25, 108)
  for (const p of [box(74, 0, 25, 108), box(0, 0, 74, 21)]) { const m = Math.max(16 - Math.abs(d - p), 0) / 16; d = Math.min(d, p) - m * m * 4 }
  return d
}

export function terrain(canvas, still, light) {
  const levels = [-11, 0, 8, 17, 27, 38, 50, 63, 78, 95, 114, 136, 162, 192, 228, 270, 320, 380], STEP = 6
  let g, w, h, cx, cy, z, cols, rows, base, grid, seen = true, last = 0
  const mouse = { x: 0, y: 0, tx: 0, ty: 0, on: 0, want: 0 }, waves = []
  function size() {
    ({ g, w, h } = fit(canvas))
    const phone = w < 861
    z = phone ? 1.02 : clamp(w / 1050, 1, 1.45); cx = phone ? w / 2 : w / 2 + Math.min(w * .24, 330); cy = h / 2 + (phone ? 8 : 0)
    cols = Math.ceil(w / STEP) + 2; rows = Math.ceil(h / STEP) + 2
    base = new Float32Array(cols * rows); grid = new Float32Array(cols * rows)
    for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) {
      const x = (i * STEP - cx) / z, y = (j * STEP - cy) / z, d = mark(x, y)
      base[j * cols + i] = d + Math.min(Math.max(d, 0) / 60, 1) * (30 * noise(x / 120, y / 100, 3) + 11 * noise(x / 44, y / 44, 5))
    }
    paint(performance.now())
  }
  function paint(now = performance.now()) {
    if (!g) return
    const t = now / 1000, pale = light(), violet = pale ? [109, 40, 217] : [139, 92, 246], sky = pale ? [2, 132, 199] : [56, 189, 248], far = pale ? [200, 208, 218] : [52, 61, 76]
    for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) {
      const k = j * cols + i, x = i * STEP, y = j * STEP
      let v = base[k]
      const loose = clamp(v / 40, 0, 1)
      if (!still.matches) v += loose * 5 * Math.sin(x / 130 + t * .5) * Math.cos(y / 110 - t * .4)
      if (mouse.on > .01) { const r = ((x - mouse.x) ** 2 + (y - mouse.y) ** 2) / 15000; if (r < 5) v -= (loose * 62 + 5) * mouse.on * Math.exp(-r) }
      for (const q of waves) { const r = Math.hypot(x - q.x, y - q.y) - (t - q.t) * 300; if (Math.abs(r) < 120) v += loose * 26 * Math.sin(r / 17) * Math.exp(-((r / 46) ** 2) - (t - q.t) * 1.3) }
      grid[k] = v
    }
    g.clearRect(0, 0, w, h)
    const paths = levels.map(() => new Path2D())
    contour(grid, cols, rows, STEP, levels, (n, a, b, c, d) => { paths[n].moveTo(a, b); paths[n].lineTo(c, d) })
    g.lineCap = 'round'
    levels.forEach((lv, n) => {
      if (n === 1) return
      g.strokeStyle = n ? mix(violet, far, (n - 2) / 8) : mix(violet, sky, .3); g.globalAlpha = n ? clamp(1 - n * .043, .2, 1) : .45; g.lineWidth = n % 5 === 2 ? 1.7 : 1.15
      g.stroke(paths[n])
    })
    const shine = g.createLinearGradient(cx - 100 * z, cy - 110 * z, cx + 100 * z, cy + 110 * z)
    shine.addColorStop(0, mix(violet, sky, .15)); shine.addColorStop(1, mix(sky, sky, 0))
    g.globalAlpha = 1; g.strokeStyle = shine; g.lineWidth = 3; g.stroke(paths[1])
    // the signal: in at the lower left, across the bar, out at the upper right
    const route = [[-74, 74], [-74, 0], [74, 0], [74, -74]].map(([a, b]) => [cx + a * z, cy + b * z])
    g.lineWidth = 1.8; g.globalAlpha = .5; g.strokeStyle = pale ? '#1f2328' : '#f0f6fc'; g.beginPath(); route.forEach(p => g.lineTo(...p)); g.stroke()
    const at = still.matches ? -1 : (t * .32) % 1.5
    route.forEach(([x, y], i) => {
      const glow = Math.exp(-(((at - [0, .25, .75, 1][i]) / .11) ** 2))
      g.globalAlpha = .2 + glow * .4; g.fillStyle = mix(violet, sky, i / 3); g.beginPath(); g.arc(x, y, (11 + glow * 6) * z, 0, 7); g.fill()
      g.globalAlpha = 1; g.lineWidth = 3; g.strokeStyle = mix(violet, sky, i / 3); g.fillStyle = glow > .4 ? g.strokeStyle : pale ? '#fff' : '#0b0e14'; g.beginPath(); g.arc(x, y, 6 * z, 0, 7); g.fill(); g.stroke()
    })
    if (at >= 0 && at <= 1) {
      const [i, f] = at < .25 ? [0, at / .25] : at < .75 ? [1, (at - .25) / .5] : [2, (at - .75) / .25], [a, b] = [route[i], route[i + 1]]
      g.fillStyle = pale ? '#4c1d95' : '#fff'; g.beginPath(); g.arc(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, 4.2, 0, 7); g.fill()
    }
    // fade out under the text and at the edges
    g.globalCompositeOperation = 'destination-in'
    const fade = g.createLinearGradient(0, 0, w, 0)
    if (w < 861) { fade.addColorStop(0, '#0003'); fade.addColorStop(.2, '#000'); fade.addColorStop(.8, '#000'); fade.addColorStop(1, '#0003') } else { const e = (cx - 330 * z) / w; fade.addColorStop(clamp(e, 0, 1), '#0001'); fade.addColorStop(clamp(e + .16, 0, 1), '#000'); fade.addColorStop(1, '#0009') }
    g.fillStyle = fade; g.fillRect(0, 0, w, h)
    const up = g.createLinearGradient(0, 0, 0, h); up.addColorStop(0, '#0000'); up.addColorStop(.16, '#000'); up.addColorStop(.84, '#000'); up.addColorStop(1, '#0000')
    g.fillStyle = up; g.fillRect(0, 0, w, h); g.globalCompositeOperation = 'source-over'
  }
  function loop(now) {
    requestAnimationFrame(loop)
    if (!seen || document.hidden || still.matches || now - last < 30) return
    last = now
    mouse.x += (mouse.tx - mouse.x) * .16; mouse.y += (mouse.ty - mouse.y) * .16; mouse.on += (mouse.want - mouse.on) * .09
    while (waves[0] && now / 1000 - waves[0].t > 4) waves.shift()
    paint(now)
  }
  const spot = e => { const r = canvas.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top] }
  canvas.addEventListener('pointermove', e => {
    [mouse.tx, mouse.ty] = spot(e)
    if (mouse.on < .02) { mouse.x = mouse.tx; mouse.y = mouse.ty }
    mouse.want = 1
    if (still.matches) { Object.assign(mouse, { x: mouse.tx, y: mouse.ty, on: 1 }); paint() }
  })
  canvas.addEventListener('pointerleave', () => { mouse.want = 0; if (still.matches) { mouse.on = 0; paint() } })
  canvas.addEventListener('pointerdown', e => { if (still.matches) return; const [x, y] = spot(e); waves.push({ x, y, t: performance.now() / 1000 }); if (waves.length > 3) waves.shift() })
  new ResizeObserver(size).observe(canvas)
  new IntersectionObserver(([e]) => { seen = e.isIntersecting }).observe(canvas)
  requestAnimationFrame(loop)
  return { paint: () => paint() }
}

// ---- stars, worked out from their coordinates and never stored ---------------------------------

const KINDS = [['Red dwarf', '#fca5a5'], ['Orange star', '#fdba74'], ['Yellow star', '#fde68a'], ['White star', '#fffbeb'], ['Blue giant', '#bfdbfe']]
const PARTS = ['ka', 'ri', 'no', 'ze', 'lu', 'tha', 'mi', 'vo', 'sha', 'en', 'do', 'ya', 'pel', 'ori', 'qua', 'sel']

/** Everything there is to know about the star in one cell, or nothing if the cell is empty. */
export function starAt(x, y) {
  const arms = noise(x / 34, y / 34, 7) + .5 * noise(x / 11, y / 11, 8)
  if (hash(x, y, 1) > .16 + clamp(arms, 0, 1) * .55) return null
  const r = hash(x, y, 2), kind = r < .42 ? 0 : r < .66 ? 1 : r < .84 ? 2 : r < .96 ? 3 : 4, part = k => PARTS[Math.floor(hash(x, y, k) * 16)]
  const word = part(5) + part(6) + (hash(x, y, 9) > .5 ? part(7) : '')
  return { x, y, dx: hash(x, y, 3), dy: hash(x, y, 4), kind: KINDS[kind][0], color: KINDS[kind][1], size: [.8, 1, 1.25, 1.6, 2.3][kind], name: word[0].toUpperCase() + word.slice(1) + '-' + (hash(x, y, 10) * 900 + 100 | 0) }
}

export function stars(canvas, still, tell) {
  let g, w, h, x = 0, y = 0, zoom = 20, picked, queued, fingers = new Map(), moved = 0, gap = 0
  const where = s => [(s.x + s.dx - x) * zoom + w / 2, (s.y + s.dy - y) * zoom + h / 2]
  function draw() {
    queued = 0
    let count = 0
    g.fillStyle = '#0b0b10'; g.fillRect(0, 0, w, h)
    const x1 = Math.floor(x - w / 2 / zoom) - 1, x2 = Math.ceil(x + w / 2 / zoom), y1 = Math.floor(y - h / 2 / zoom) - 1, y2 = Math.ceil(y + h / 2 / zoom)
    for (let j = y1; j <= y2; j++) for (let i = x1; i <= x2; i++) {
      const s = starAt(i, j)
      if (!s) continue
      const [a, b] = where(s)
      if (a > 0 && a < w && b > 0 && b < h) count++
      g.fillStyle = s.color; g.globalAlpha = .5 + s.size * .2; g.beginPath(); g.arc(a, b, s.size * clamp(zoom / 18, .55, 2), 0, 7); g.fill()
    }
    g.globalAlpha = 1
    if (picked) { const [a, b] = where(picked); g.strokeStyle = '#fbbf24'; g.lineWidth = 2; g.beginPath(); g.arc(a, b, 13, 0, 7); g.stroke() }
    tell(picked, count)
  }
  const later = () => { queued ||= requestAnimationFrame(draw) }
  function pick(px, py) {
    const cx = Math.floor(x + (px - w / 2) / zoom), cy = Math.floor(y + (py - h / 2) / zoom), reach = Math.ceil(26 / zoom) + 1
    let best = 30, hit
    for (let j = cy - reach; j <= cy + reach; j++) for (let i = cx - reach; i <= cx + reach; i++) { const s = starAt(i, j); if (!s) continue; const [a, b] = where(s), d = Math.hypot(a - px, b - py); if (d < best) { best = d; hit = s } }
    if (hit) { picked = hit; later() }
  }
  const scale = k => { zoom = clamp(zoom * k, 7, 60); later() }
  canvas.style.touchAction = 'pan-y'; canvas.style.cursor = 'grab'
  canvas.addEventListener('pointerdown', e => { fingers.set(e.pointerId, e); moved = 0; canvas.setPointerCapture(e.pointerId) })
  canvas.addEventListener('pointermove', e => {
    const was = fingers.get(e.pointerId)
    if (!was) return
    fingers.set(e.pointerId, e)
    if (fingers.size === 2) { const [a, b] = [...fingers.values()], d = Math.hypot(a.clientX - b.clientX, a.clientY - b.clientY); if (gap) scale(d / gap); gap = d; moved = 99; return }
    const dx = e.clientX - was.clientX, dy = e.clientY - was.clientY
    x -= dx / zoom; y -= dy / zoom; moved += Math.abs(dx) + Math.abs(dy); later()
  })
  const lift = e => { fingers.delete(e.pointerId); gap = 0 }
  canvas.addEventListener('pointerup', e => { if (moved < 6) { const r = canvas.getBoundingClientRect(); pick(e.clientX - r.left, e.clientY - r.top) } lift(e) })
  canvas.addEventListener('pointercancel', lift)
  canvas.addEventListener('keydown', e => {
    const step = { ArrowLeft: [-3, 0], ArrowRight: [3, 0], ArrowUp: [0, -3], ArrowDown: [0, 3] }[e.key]
    if (step) { x += step[0]; y += step[1]; later() } else if (e.key === '+' || e.key === '=') scale(1.25); else if (e.key === '-') scale(.8); else if (e.key === 'Enter') pick(w / 2, h / 2); else return
    e.preventDefault()
  })
  new ResizeObserver(() => { ({ g, w, h } = fit(canvas)); draw() }).observe(canvas)
}

// ---- a crowd that packs together -------------------------------------------------------------------

export function crowd(canvas) {
  const people = Array.from({ length: 520 }, (_, i) => ({ a: hash(i, 1) * 6.283, r: Math.sqrt(hash(i, 2)), stray: hash(i, 3) < .22, x: hash(i, 4), y: hash(i, 5) }))
  let g, w, h
  return {
    size() { ({ g, w, h } = fit(canvas)) },
    draw(d) {
      if (!w) return
      const pack = 1.12 - d * .085, n = Math.round(120 + d * 50), STEP = 10, cols = Math.ceil(w / STEP) + 2, rows = Math.ceil(h / STEP) + 2, grid = new Float32Array(cols * rows)
      const spots = people.slice(0, n).map(p => p.stray ? [p.x * w, p.y * h] : [w * .48 + Math.cos(p.a) * p.r * w * .42 * pack, h * .52 + Math.sin(p.a) * p.r * h * .47 * pack])
      for (const [x, y] of spots) {  // each person warms the ground around them
        const ci = Math.round(x / STEP), cj = Math.round(y / STEP)
        for (let j = Math.max(0, cj - 5); j <= Math.min(rows - 1, cj + 5); j++) for (let i = Math.max(0, ci - 5); i <= Math.min(cols - 1, ci + 5); i++) grid[j * cols + i] += Math.exp(-((i * STEP - x) ** 2 + (j * STEP - y) ** 2) / 620)
      }
      const area = w * h / 180000
      g.fillStyle = '#100b10'; g.fillRect(0, 0, w, h)
      for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) { const v = clamp(grid[j * cols + i] * area / 9, 0, 1); if (v > .06) { g.fillStyle = `rgba(${Math.round(120 + 131 * v)}, ${Math.round(30 + 83 * v)}, ${Math.round(60 + 60 * v)}, ${v * .55})`; g.fillRect(i * STEP - STEP / 2, j * STEP - STEP / 2, STEP, STEP) } }
      const levels = [1.2, 2.1, 3.2, 4.5, 6, 7.6].map(v => v / area), paths = levels.map(() => new Path2D())
      contour(grid, cols, rows, STEP, levels, (k, a, b, c, e) => { paths[k].moveTo(a, b); paths[k].lineTo(c, e) })
      paths.forEach((p, k) => { g.strokeStyle = '#fb7185'; g.globalAlpha = .3 + k * .13; g.lineWidth = 1.5; g.stroke(p) })
      g.globalAlpha = .92; g.fillStyle = '#ffe4e6'
      for (const [x, y] of spots) { g.beginPath(); g.arc(x, y, 2.5, 0, 7); g.fill() }
      g.globalAlpha = 1
    },
  }
}
