// Everything drawn on a 2D canvas: the contribution land, the star field and the crowd.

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

function fit(canvas) {
  const r = Math.min(devicePixelRatio || 1, 2), w = canvas.clientWidth, h = canvas.clientHeight, g = canvas.getContext('2d')
  canvas.width = w * r; canvas.height = h * r
  g.setTransform(r, 0, 0, r, 0, 0)
  return { g, w, h }
}

export const INK = {
  dark: { plate: '#070809', ink: '#f5f5f7', mid: '#a8adb5', faint: '#5d6068', accent: '#ff5733' },
  light: { plate: '#f5f5f7', ink: '#111216', mid: '#55565e', faint: '#9a9ba3', accent: '#c93a14' },
}
const ink = light => INK[light() ? 'light' : 'dark']

// ---- half a year of days as ground you can look across or down on ------------------------------------------

/** days: [[date, count], ...] starting on a Sunday. tell(day) gets the day under the pointer, or undefined. */
export function land(canvas, days, light, tell) {
  const weeks = Math.ceil(days.length / 7), live = days.map(([date, n], i) => ({ date, n, k: Math.floor(i / 7), r: i % 7, v: Math.sqrt(n) })).filter(d => d.n)
  const field = (k, r) => { let t = 0; for (const d of live) if (Math.abs(d.k - k) < 2.2 && Math.abs(d.r - r) < 2.6) t += d.v * Math.exp(-(((k - d.k) / .62) ** 2) - ((r - d.r) / .72) ** 2); return t }
  const top = Math.max(1, ...live.map(d => field(d.k, d.r))), FINE = 5, ROWS = 7 * FINE, COLS = (weeks + 5) * 4
  const ground = Array.from({ length: ROWS }, (_, i) => Float32Array.from({ length: COLS + 1 }, (_, j) => (field(j / 4 - 3, i / FINE) / top) ** .85))
  let g, w, h, tilt = .62, hot
  const spot = (k, r, v) => {
    const depth = (r + .5) / 7, pinch = 1 - .3 * tilt, back = h * (.1 + .34 * tilt), front = h * .88
    return [w / 2 + (k - (weeks - 1) / 2) * (w * 1.02 / weeks) * (pinch + (1 - pinch) * depth), back + (front - back) * depth ** (1 + .3 * tilt) - h * .42 * tilt * (.55 + .45 * depth) * v]
  }
  const place = d => spot(d.k, d.r, ground[d.r * FINE][(d.k + 3) * 4])
  function draw() {
    if (!w) return
    const c = ink(light); g.clearRect(0, 0, w, h)
    for (let i = 0; i < ROWS; i++) {
      const line = new Path2D(), body = new Path2D()
      for (let j = 0; j <= COLS; j++) { const [x, y] = spot(j / 4 - 3, i / FINE, ground[i][j]); j ? (line.lineTo(x, y), body.lineTo(x, y)) : (line.moveTo(x, y), body.moveTo(x, y)) }
      body.lineTo(w + 200, h + 40); body.lineTo(-200, h + 40)
      g.globalAlpha = 1; g.fillStyle = c.plate; g.fill(body); g.strokeStyle = c.mid; g.globalAlpha = .25 + .6 * i / ROWS; g.lineWidth = 1.1; g.stroke(line)
      if (i % FINE === 0) for (const d of live) if (d.r === i / FINE) { const [x, y] = place(d); g.globalAlpha = 1; g.fillStyle = c.ink; g.beginPath(); g.arc(x, y, 2.6, 0, 7); g.fill() }
    }
    if (hot) { const [x, y] = place(hot); g.globalAlpha = 1; g.strokeStyle = g.fillStyle = c.accent; g.lineWidth = 2; g.beginPath(); g.moveTo(x, y); g.lineTo(x, 26); g.stroke(); g.beginPath(); g.arc(x, y, 6, 0, 7); g.fill(); tell(hot, x) } else tell()
    g.globalAlpha = 1
  }
  const pick = d => { if (d !== hot) { hot = d; draw() } }
  const near = e => { const b = canvas.getBoundingClientRect(), px = e.clientX - b.left, py = e.clientY - b.top; let best = 60, hit; for (const d of live) { const [x, y] = place(d), q = Math.hypot((x - px), (y - py) * .7); if (q < best) { best = q; hit = d } } if (hit) pick(hit) }
  canvas.addEventListener('pointermove', near); canvas.addEventListener('pointerdown', near)
  canvas.addEventListener('keydown', e => { const step = { ArrowLeft: -1, ArrowRight: 1 }[e.key]; if (!step) return; e.preventDefault(); pick(live[clamp(live.indexOf(hot) + step, 0, live.length - 1)]) })
  hot = live.reduce((a, b) => b.n > (a?.n ?? 0) ? b : a, undefined)
  const watch = new ResizeObserver(() => { ({ g, w, h } = fit(canvas)); draw() }); watch.observe(canvas)
  return { draw, look(v) { tilt = v; draw() }, stop() { watch.disconnect() } }
}

// ---- stars, worked out from their coordinates and never stored ---------------------------------

const KINDS = [['Red dwarf', '#c9a59d'], ['Orange star', '#d8bfa9'], ['Yellow star', '#e6dcc4'], ['White star', '#ffffff'], ['Blue giant', '#c9d8ea']]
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
    g.fillStyle = INK.dark.plate; g.fillRect(0, 0, w, h)
    const x1 = Math.floor(x - w / 2 / zoom) - 1, x2 = Math.ceil(x + w / 2 / zoom), y1 = Math.floor(y - h / 2 / zoom) - 1, y2 = Math.ceil(y + h / 2 / zoom)
    for (let j = y1; j <= y2; j++) for (let i = x1; i <= x2; i++) {
      const s = starAt(i, j)
      if (!s) continue
      const [a, b] = where(s)
      if (a > 0 && a < w && b > 0 && b < h) count++
      g.fillStyle = s.color; g.globalAlpha = .5 + s.size * .2; g.beginPath(); g.arc(a, b, s.size * clamp(zoom / 18, .55, 2), 0, 7); g.fill()
    }
    g.globalAlpha = 1
    if (picked) { const [a, b] = where(picked); g.strokeStyle = INK.dark.accent; g.lineWidth = 2; g.beginPath(); g.arc(a, b, 13, 0, 7); g.stroke() }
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

export function crowd(canvas, light) {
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
      const c = ink(light)
      g.fillStyle = c.plate; g.fillRect(0, 0, w, h)
      const levels = [1.4, 2.6, 4, 5.6, 9.2, 11.5].map(v => v / area), paths = levels.map(() => new Path2D())
      contour(grid, cols, rows, STEP, levels, (k, a, b, c, e) => { paths[k].moveTo(a, b); paths[k].lineTo(c, e) })
      paths.forEach((p, k) => { const danger = k === 4; g.strokeStyle = danger ? c.accent : c.mid; g.globalAlpha = danger ? 1 : .3 + k * .1; g.lineWidth = danger ? 3.5 : 1.2; g.stroke(p) })
      g.globalAlpha = .9; g.fillStyle = c.ink
      for (const [x, y] of spots) { g.beginPath(); g.arc(x, y, 2.5, 0, 7); g.fill() }
      g.globalAlpha = 1
    },
  }
}
