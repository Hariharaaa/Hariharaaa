// The companion site. Text, projects and activity come from data/, which the README is built from too.
import { land, crowd, stars } from './canvas.js'

const load = f => fetch(`data/${f}.json`).then(r => r.ok ? r.json() : Promise.reject(f))
const [projects, achievements, principles, studies, saved] = await Promise.all(['projects', 'achievements', 'principles', 'studies', 'activity'].map(load))
const LOGIN = 'Hariharaaa', PROFILE = `https://github.com/${LOGIN}`

const $ = s => document.querySelector(s)
const SVG = 'http://www.w3.org/2000/svg'
function fill(el, attrs, kids) {
  for (const [k, v] of Object.entries(attrs ?? {})) {
    if (k.startsWith('on')) el.addEventListener(k.slice(2), v)
    else if (k.startsWith('--')) el.style.setProperty(k, v)
    else if (v !== undefined && v !== false) el.setAttribute(k, v === true ? '' : v)
  }
  el.append(...kids.flat().filter(k => k !== undefined))
  return el
}
const h = (tag, attrs, ...kids) => fill(document.createElement(tag), attrs, kids)
const s = (tag, attrs, ...kids) => fill(document.createElementNS(SVG, tag), attrs, kids)
const link = ([words, url]) => h('a', { href: url }, words)
const still = matchMedia('(prefers-reduced-motion: reduce)')
const light = () => (document.documentElement.dataset.theme ?? (matchMedia('(prefers-color-scheme: light)').matches ? 'light' : 'dark')) === 'light'
const themed = []  // redraws to run when the theme changes
const smoothly = change => document.startViewTransition && !still.matches ? document.startViewTransition(change).ready.catch(() => {}) : change()
const day = (d, opts = { day: 'numeric', month: 'short', year: 'numeric' }) => new Date(d.slice(0, 10) + 'T12:00Z').toLocaleDateString('en-GB', { ...opts, timeZone: 'UTC' }).replace('Sept', 'Sep')

const hours = n => `${n} hour${n === 1 ? '' : 's'}`

function slider(label, { min, max, step = 1, value, show, input, wide }) {
  const out = h('output', {}, show?.(value))
  const range = h('input', { type: 'range', min, max, step, value, 'aria-label': label, oninput: () => { out.textContent = show?.(+range.value); input(+range.value) } })
  if (show) range.setAttribute('aria-valuetext', show(value)), range.addEventListener('input', () => range.setAttribute('aria-valuetext', show(+range.value)))
  return h('div', { class: wide ? 'slider wide' : 'slider' }, wide ? [] : h('span', { 'aria-hidden': 'true' }, label), range, wide ? [] : out)
}

// ---- one small working model per project ------------------------------------------------

const labs = {
  vantage(box) {
    const funds = [['Fund A', 50, 12], ['Fund B', 30, 10], ['Fund C', 20, 15]]
    const stage = s('svg', { viewBox: '0 0 1000 420', class: 'stage', role: 'img' })
    const big = h('strong'), small = h('span', { class: 'note' })
    const rupees = v => '₹' + Math.round(v * 1000).toLocaleString('en-IN')
    const TALL = 380, GAP = 22, SLOTS = 13, BANK = 4
    function draw() {
      const total = funds.reduce((t, f) => t + f[1], 0), sum = funds.reduce((t, f) => t + f[1] * f[2] / 100, 0), narrow = stage.clientWidth < 560
      const xl = narrow ? 104 : 130, xr = narrow ? 508 : 860, unit = (TALL - 2 * GAP) / Math.max(total, 1)
      const lines = funds.map(f => Math.round(f[1])), hot = funds.map(f => Math.round(f[1] * f[2] / 100)), shared = hot.reduce((a, b) => a + b, 0), rest = total - shared
      const sizes = Array.from({ length: SLOTS }, (_, i) => i === BANK ? shared : Math.floor(rest / 12) + ((i > BANK ? i - 1 : i) < rest % 12)), step = (TALL - 9 * (SLOTS - 1)) / Math.max(total, 1)
      stage.setAttribute('viewBox', `0 0 ${narrow ? 520 : 1000} 420`)
      let y = 20
      const slots = sizes.map(n => { const a = Array.from({ length: n }, (_, k) => y + (k + .5) * step); a.top = y; y += n * step + 9; return a })
      const others = []
      for (let k = 0; others.length < rest; k++) slots.forEach((slot, i) => { if (i !== BANK && k < slot.length) others.push(slot[k]) })
      let quiet = '', loud = '', bank = 0, at = 0
      stage.replaceChildren()
      y = 20
      funds.forEach(([name], f) => {
        const chosen = new Set(Array.from({ length: hot[f] }, (_, k) => Math.round((k + 1) * lines[f] / (hot[f] + 1))))
        for (let k = 0; k < lines[f]; k++) {
          const a = y + (k + .5) * unit, isHot = chosen.has(k), b = isHot ? slots[BANK][bank++] : others[at++], d = `M${xl} ${a.toFixed(1)}C${(xl + xr) / 2} ${a.toFixed(1)} ${(xl + xr) / 2} ${b.toFixed(1)} ${xr} ${b.toFixed(1)}`
          isHot ? loud += d : quiet += d
        }
        const tall = lines[f] * unit
        stage.append(s('path', { d: `M${xl - 4} ${y}v${Math.max(tall, 1)}`, stroke: 'currentColor', 'stroke-width': 3 }), s('text', { x: xl - 22, y: y + tall / 2, dy: '.35em', 'text-anchor': 'end', fill: 'currentColor', opacity: lines[f] ? 1 : .4 }, name))
        y += tall + GAP
      })
      stage.prepend(s('path', { d: quiet, fill: 'none', stroke: 'var(--dim)', 'stroke-width': 1, opacity: .45 }), s('path', { d: loud, fill: 'none', stroke: 'var(--accent)', 'stroke-width': 1.9 }))
      slots.forEach((slot, i) => slot.length && stage.append(s('path', { d: `M${xr + 5} ${slot.top}v${slot.length * step}`, stroke: i === BANK ? 'var(--accent)' : 'var(--dim)', 'stroke-width': i === BANK ? 5 : 2.5 })))
      if (!narrow && shared) stage.append(s('text', { x: xr + 22, y: (slots[BANK][0] + slots[BANK].at(-1)) / 2, dy: '.35em', fill: 'currentColor' }, 'One bank'))
      const routes = funds.filter(f => f[1]).length, share = total ? (sum / total * 100).toFixed(1) : '0.0'
      big.textContent = `${share}% in one bank`
      small.textContent = total ? `${rupees(sum)} of ${rupees(total)}, through ${routes} fund${routes === 1 ? '' : 's'}` : 'Put some money in a fund'
      stage.setAttribute('aria-label', `${share}% of the money reaches one bank through ${routes} funds`)
    }
    box.append(stage, h('div', { class: 'reading', role: 'status' }, big, small),
      h('div', { class: 'controls' }, funds.map(f => slider(f[0], { min: 0, max: 100, step: 5, value: f[1], show: rupees, input: v => { f[1] = v; draw() } }))),
      h('figcaption', {}, 'Move your money between three made-up funds. One line is ₹1,000. Each fund keeps 10 to 15% of itself in the same made-up bank.'))
    new ResizeObserver(draw).observe(stage)
  },

  yonder(box) {
    const canvas = h('canvas', { class: 'sky', tabindex: 0, role: 'application', 'aria-label': 'Star field. Arrow keys move, plus and minus zoom, Enter picks the star nearest the middle.' })
    const big = h('strong', {}, 'Pick a star'), small = h('span', { class: 'note' })
    stars(canvas, still, (star, seen) => {
      if (star) big.textContent = star.name
      small.textContent = star ? `${star.kind}, worked out from (${star.x}, ${star.y})` : `${seen.toLocaleString('en-IN')} stars in view, none of them stored`
    })
    box.append(canvas, h('div', { class: 'reading', role: 'status' }, big, small),
      h('figcaption', {}, 'Drag to travel, pinch or use + and − to zoom, tap a star. Leave and come back: it will be the same star, because its position is all there is to it.'))
  },

  levee(box) {
    const forecast = [[96, 46], [84, 55], [78, 63], [72, 71], [60, 79], [48, 87], [24, 95], [0, 99]]
    const confidence = t => { for (let i = 1; i < forecast.length; i++) { const [a, x] = forecast[i - 1], [b, y] = forecast[i]; if (t >= b) return Math.round(x + (y - x) * (a - t) / (a - b)) } }
    const sites = [[96, 48], [48, 104], [56, 178], [112, 214]], hub = [128, 130]
    const track = s('path', { d: 'M520 172C420 190 330 96 196 120', fill: 'none', stroke: 'currentColor', 'stroke-width': 2, 'stroke-dasharray': '1 9', 'stroke-linecap': 'round', opacity: .6 })
    const cone = s('path', { fill: 'currentColor', opacity: .1 })
    const storm = s('g', {}, ...Array.from({ length: 22 }, (_, i) => s('path', { d: 'M0 -9C15 -14 34 -4 36 18', fill: 'none', stroke: 'currentColor', 'stroke-width': 1.2, 'stroke-linecap': 'round', transform: `rotate(${i * 360 / 22})` })), s('circle', { r: 8, fill: 'var(--panel)', stroke: 'currentColor', 'stroke-width': 1.6 }))
    const wires = sites.map(([x, y]) => s('path', { d: `M${hub}Q${hub[0] - 20} ${y} ${x} ${y}`, fill: 'none', stroke: 'var(--line)', 'stroke-width': 2.5 }))
    const dots = sites.map(([cx, cy]) => s('circle', { cx, cy, r: 10, fill: 'var(--panel)', stroke: 'var(--dim)', 'stroke-width': 3 }))
    const stage = s('svg', { viewBox: '0 0 560 260', class: 'stage', role: 'img', 'aria-label': 'A storm crossing the sea toward four responders on the coast' },
      s('path', { d: 'M0 0H190C168 40 214 78 190 122S216 200 186 260H0z', fill: 'var(--bg)' }), s('path', { d: 'M190 0C168 40 214 78 190 122S216 200 186 260', fill: 'none', stroke: 'currentColor', 'stroke-width': 2 }),
      cone, track, wires, dots, s('circle', { cx: hub[0], cy: hub[1], r: 11, fill: 'var(--panel)', stroke: 'var(--accent)', 'stroke-width': 4 }), storm)
    const big = h('strong'), small = h('span', { class: 'note' })
    const rules = ['Orange or Red alert', 'Landfall within 72 hours', 'Confidence of 70 or more'].map(r => h('li', {}, r))
    function draw(t) {
      const c = confidence(t), ok = [t <= 90, t <= 72, c >= 70], paid = t <= 71, length = track.getTotalLength(), at = track.getPointAtLength(length * (1 - t / 96)), end = track.getPointAtLength(length)
      storm.setAttribute('transform', `translate(${at.x} ${at.y}) rotate(${-(96 - t) * 9}) scale(${.75 + (96 - t) / 260})`)
      const spread = 8 + t * .75
      cone.setAttribute('d', `M${at.x} ${at.y}L${end.x} ${end.y - spread}V${end.y + spread}z`)
      rules.forEach((r, i) => r.classList.toggle('ok', ok[i]))
      const proof = t === 0
      dots.forEach(d => { d.setAttribute('fill', paid ? 'var(--accent)' : 'var(--panel)'); d.setAttribute('stroke', paid ? 'var(--accent)' : 'var(--dim)') })
      wires.forEach(w => w.setAttribute('stroke', paid ? 'var(--accent)' : 'var(--line)'))
      big.textContent = proof ? 'Landfall' : `${hours(t)} to landfall`
      small.textContent = proof ? 'Now receipts decide the other 60%' : paid ? `Responders were paid ${71 - t ? `${hours(71 - t)} ago` : 'just now'}` : ok.every(Boolean) ? 'Donors have 60 minutes to skip' : `Confidence ${c}. Holding.`
    }
    box.append(stage, h('div', { class: 'reading', role: 'status' }, big, small),
      slider('Hours to landfall', { min: 0, max: 96, value: 24, wide: true, input: v => draw(96 - v) }), h('ul', { class: 'rules' }, rules),
      h('figcaption', {}, "Drag through a made-up storm. The rules are LEVee's real ones."))
    draw(72)
  },

  kavrix(box) {
    const canvas = h('canvas', { class: 'crowd', role: 'img', 'aria-label': 'Simulated crowd seen from above, with density contours' })
    const big = h('strong'), small = h('span', { class: 'note' })
    const view = crowd(canvas, light)
    function draw(d) {
      const risk = Math.round(100 / (1 + Math.exp(-(d - 4.6) * 1.05)))
      view.draw(d)
      big.textContent = risk < 40 ? 'Low' : risk < 70 ? 'Moderate' : 'High'
      small.textContent = `Crush risk ${risk} of 100, at ${d.toFixed(1)} people per square metre`
    }
    let now = 4.4
    box.append(canvas, h('div', { class: 'reading', role: 'status' }, big, small),
      slider('Density', { min: 1, max: 8, step: .1, value: now, show: v => `${v.toFixed(1)} / m²`, input: v => draw(now = v) }),
      h('figcaption', {}, "A simulated crowd with a simplified score. Kavrix's own model also reads movement."))
    const redraw = () => { view.size(); draw(now) }
    new ResizeObserver(redraw).observe(canvas); themed.push(redraw)
  },

  finotch(box) {
    let left = 25 * 60, clock, tab = 'Music'
    const mmss = () => `${String(Math.floor(left / 60)).padStart(2, '0')}:${String(left % 60).padStart(2, '0')}`
    const lid = h('button', { type: 'button', 'aria-expanded': 'false', 'aria-label': 'Open the notch' }, h('span'), h('span'))
    const body = h('div', { class: 'tab', role: 'tabpanel', id: 'notch-tab' })
    const tasks = [['Record the walkthrough', false], ['Reply to Maya', false], ['Book the train', true]]
    let playing = false
    const views = {
      Music: () => [h('div', { class: 'cover' }), h('div', {}, h('div', { class: 'bars', 'aria-hidden': 'true' }, Array.from({ length: 16 }, (_, i) => h('i', { '--i': i }))),
        h('button', { type: 'button', class: 'round', onclick: e => { playing = !playing; e.target.textContent = playing ? 'Pause' : 'Play'; sync() } }, playing ? 'Pause' : 'Play'))],
      Timer: () => [h('time', {}, mmss()), h('button', { type: 'button', class: 'round', onclick: e => { e.target.textContent = clock ? 'Start' : 'Pause'; clock ? clock = clearInterval(clock) : clock = setInterval(tick, 1000); sync() } }, clock ? 'Pause' : 'Start')],
      Tasks: () => [h('ul', {}, tasks.map(t => h('li', {}, h('label', {}, h('input', { type: 'checkbox', checked: t[1], onchange: e => { t[1] = e.target.checked } }), h('span', {}, t[0])))))],
    }
    const tabs = Object.keys(views).map(name => h('button', { type: 'button', role: 'tab', 'aria-controls': 'notch-tab', onclick: () => show(name) }, name))
    const inside = h('div', { class: 'inside' }, body, h('div', { class: 'tabs', role: 'tablist', 'aria-label': 'Widgets' }, tabs))
    const notch = h('div', { class: 'notch' }, lid, inside)
    function sync() { notch.classList.toggle('playing', playing); lid.children[0].textContent = playing ? '♪' : ''; lid.children[1].textContent = clock ? mmss() : '' }
    function tick() { if (--left <= 0) { clock = clearInterval(clock); left = 25 * 60 } const t = body.querySelector('time'); if (t) t.textContent = mmss(); sync() }
    function show(name) { tab = name; body.replaceChildren(...views[name]()); tabs.forEach(b => b.setAttribute('aria-selected', b.textContent === name)) }
    function open(on) { notch.classList.toggle('open', on); lid.setAttribute('aria-expanded', on); lid.setAttribute('aria-label', on ? 'Close the notch' : 'Open the notch') }
    notch.addEventListener('pointerenter', e => e.pointerType === 'mouse' && open(true))
    notch.addEventListener('pointerleave', e => e.pointerType === 'mouse' && open(false))
    let mouse = false  // hovering has already opened it, so only taps and keys toggle
    lid.addEventListener('pointerdown', e => { mouse = e.pointerType === 'mouse' })
    lid.addEventListener('click', () => { if (!mouse) open(!notch.classList.contains('open')); mouse = false })
    notch.addEventListener('keydown', e => { if (e.key === 'Escape') { open(false); lid.focus() } })
    show(tab); sync(); open(true)
    box.append(h('div', { class: 'mac' }, notch, h('p', { class: 'hint' }, matchMedia('(hover: hover)').matches ? 'Hover the notch' : 'Tap the notch')),
      h('figcaption', {}, 'Start the timer, then move the pointer away or press Escape. The countdown stays beside the notch.'))
  },

  dusk(box) {
    const scores = { Hands: 82, Reaction: 74, Memory: 68, Speech: 80 }
    const HORIZON = 150, R = 118
    const disc = s('g', {}, Array.from({ length: 30 }, (_, i) => { const y = -R + 8 + i * (2 * R - 16) / 29, half = Math.sqrt(R * R - y * y), wave = i % 3 + 1; let d = ''; for (let x = -half; x <= half; x += 4) d += `${d ? 'L' : 'M'}${x.toFixed(1)} ${(y + 1.7 * Math.sin(x / (5 + wave * 3) + i) * Math.min(1, (half - Math.abs(x)) / 22)).toFixed(1)}`; return s('path', { d }) }))
    const print = s('g', { fill: 'currentColor' })
    const sky = s('svg', { viewBox: '0 0 560 300', class: 'stage', role: 'img', 'aria-label': 'The average as a disc against a horizon at 60, with a fingerprint of the record below' },
      s('clipPath', { id: 'above' }, s('path', { d: `M0 0H560V${HORIZON}H0z` })), s('g', { 'clip-path': 'url(#above)', fill: 'none', stroke: 'currentColor', 'stroke-width': 1.2 }, disc),
      s('path', { d: `M0 ${HORIZON}H560`, stroke: 'var(--accent)', 'stroke-width': 3 }), print,
      s('text', { x: 0, y: 24, fill: 'currentColor' }, 'Stays private'), s('text', { x: 0, y: 290, fill: 'currentColor' }, 'Goes public'))
    const big = h('strong'), small = h('span', { class: 'note' }), verdict = s('text', { x: 0, y: 212, class: 'verdict', fill: 'currentColor' })
    async function draw() {
      const all = Object.values(scores), average = Math.round(all.reduce((a, b) => a + b, 0) / all.length), fit = average >= 60, record = JSON.stringify(scores)
      disc.setAttribute('transform', `translate(280 ${HORIZON - (average - 60) * 1.6 + 30})`)
      big.textContent = `Average ${average}`
      small.textContent = 'Fit for duty needs 60 or more'
      verdict.textContent = fit ? 'Fit for duty' : 'Not fit for duty'
      const hash = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(record))
      if (record === JSON.stringify(scores)) print.replaceChildren(...[...new Uint8Array(hash)].flatMap((b, i) => Array.from({ length: 8 }, (_, k) => b >> 7 - k & 1 ? s('rect', { x: 432 + (i % 2 * 8 + k) * 8, y: 168 + (i >> 1) * 8, width: 6, height: 6 }) : undefined)).filter(Boolean))
    }
    sky.append(verdict)
    box.append(sky, h('div', { class: 'reading', role: 'status' }, big, small),
      ...Object.keys(scores).map(k => slider(k, { min: 0, max: 100, value: scores[k], show: String, input: v => { scores[k] = v; draw() } })),
      h('figcaption', {}, 'A made-up worker. Move a score and the fingerprint changes completely, but the score itself is never published.'))
    draw()
  },
}

// ---- architecture: press a part to see what it does and what it touches ----------------------

function flow({ nodes, edges }) {
  const wires = s('svg', { 'aria-hidden': 'true' }), words = h('p', { class: 'explain', role: 'status' })
  const buttons = Object.fromEntries(nodes.map(n => [n.id, h('button', { type: 'button', class: n.hub && 'hub', 'aria-pressed': 'false', onclick: () => pick(n) }, n.label)]))
  const cols = [...new Set(nodes.map(n => n.col))].map(c => h('div', {}, nodes.filter(n => n.col === c).map(n => buttons[n.id])))
  const box = h('div', { class: 'flow' }, wires, cols)
  const paths = edges.map(([a, b]) => { const p = s('path', { 'data-a': a, 'data-b': b }); wires.append(p); return p })
  const col = Object.fromEntries(nodes.map(n => [n.id, n.col]))
  function route() {  // worked out along the flow (u) and across it (v), so one rule serves both directions
    const o = box.getBoundingClientRect(), down = getComputedStyle(box).flexDirection === 'column', across = down ? o.width : o.height
    const place = id => { const r = buttons[id].getBoundingClientRect(); return down ? { near: r.top - o.top, far: r.bottom - o.top, v: r.left + r.width / 2 - o.left, edge: r.right - o.left } : { near: r.left - o.left, far: r.right - o.left, v: r.top + r.height / 2 - o.top, edge: r.bottom - o.top } }
    for (const p of paths) {
      const a = place(p.dataset.a), b = place(p.dataset.b), gap = col[p.dataset.b] - col[p.dataset.a], back = gap < 0, skips = Math.abs(gap) > 1
      let q
      if (back && skips) { const u1 = (a.near + a.far) / 2, u2 = (b.near + b.far) / 2; q = [u1, a.edge, u1, across + 34, u2, across + 34, u2, b.edge] }  // around the outside
      else {
        const u1 = back ? a.near : a.far, u2 = back ? b.far : b.near, v1 = a.v + (back ? 12 : 0), v2 = b.v + (back ? 12 : 0), mid = (u1 + u2) / 2
        const wide = Math.abs(v1 - across / 2) > Math.abs(v2 - across / 2) ? v1 : v2, reach = (u2 - u1) * .14
        q = skips ? [u1, v1, u1 + reach, wide, u2 - reach, wide, u2, v2] : [u1, v1, mid, v1, mid, v2, u2, v2]
      }
      const [m, ...c] = [0, 2, 4, 6].map(k => down ? `${q[k + 1]} ${q[k]}` : `${q[k]} ${q[k + 1]}`)
      p.setAttribute('d', `M${m}C${c.join(' ')}`)
    }
  }
  function pick(n) {
    for (const [id, b] of Object.entries(buttons)) b.setAttribute('aria-pressed', id === n.id)
    paths.forEach(p => p.classList.toggle('on', p.dataset.a === n.id || p.dataset.b === n.id))
    words.textContent = n.text
  }
  pick(nodes.find(n => n.hub) ?? nodes[0])
  new ResizeObserver(route).observe(box)
  return [box, words]
}

// The case studies are built from data/walkthroughs/ by scripts/build_site.py, which escapes them, so this is our own markup
const prose = html => { const el = h('div', { class: 'prose' }); el.innerHTML = html; return el }
const claim = p => { const rest = p.headline.replace(p.name, '').trim(); return `${rest[0].toUpperCase()}${rest.slice(1)}.` }
const PROMINENT = 3  // these get a section each, the others share a panel you pick from

function section(p) {
  const lab = h('figure', { class: 'lab' }), [before, after] = studies[p.id]
  const el = h('article', { class: 'project', id: p.id },
    h('header', {}, h('h3', {}, p.name), h('p', { class: 'line' }, claim(p))), lab,
    h('div', { class: 'about' }, h('p', {}, p.description), h('p', { class: 'insight' }, p.insight),
      h('div', {}, h('p', { class: 'actions' }, h('a', { class: 'button', href: p.url }, p.action), p.links.map(link)), h('p', { class: 'stack' }, p.stack.join(' · ')))),
    h('details', { class: 'how' }, h('summary', {}, `Case study: ${p.inside}`), h('div', { class: 'study' }, prose(before), h('div', {}, flow(p.flow)), prose(after))))
  labs[p.id](lab)
  return el
}
const SHAPES = { lead: [1200, 760], wide: [1200, 700] }, HALF = [840, 560]  // how each film was shot
function art(p, name = p.art, alt = p.alt, loading = 'lazy') {
  const [width, height] = SHAPES[projects.missions.find(m => m.id === name).shape] ?? HALF, img = h('img', { alt, loading, width, height }), pick = () => { img.src = `films/${name}${light() ? '-light' : ''}.webp` }
  pick(); themed.push(pick)
  return img
}

const rest = projects.featured.slice(PROMINENT), panels = Object.fromEntries(rest.map(p => [p.id, section(p)]))
const tabs = rest.map(p => h('button', { type: 'button', role: 'tab', id: `tab-${p.id}`, 'aria-controls': p.id, onclick: () => smoothly(() => choose(p.id)) }, art(p, p.id, '', 'eager'), h('b', {}, p.name), h('span', {}, claim(p))))
function choose(id) {
  rest.forEach((p, i) => { const on = p.id === id; panels[p.id].hidden = !on; tabs[i].setAttribute('aria-selected', on); tabs[i].tabIndex = on ? 0 : -1 })
}
rest.forEach(p => { panels[p.id].setAttribute('role', 'tabpanel'); panels[p.id].setAttribute('aria-labelledby', `tab-${p.id}`) })
const picker = h('div', { class: 'picker', role: 'tablist', 'aria-label': 'Three more projects', onkeydown: e => {
  const step = { ArrowRight: 1, ArrowLeft: -1 }[e.key], i = tabs.indexOf(document.activeElement)
  if (step && i >= 0) { const next = (i + step + tabs.length) % tabs.length; choose(rest[next].id); tabs[next].focus() }
} }, tabs)
$('#featured').replaceChildren(...projects.featured.slice(0, PROMINENT).map(section), h('div', { class: 'others' }, picker, Object.values(panels)))
choose(rest[0].id)

// ---- the films --------------------------------------------------------------------------------------------

$('#films').append(...projects.missions.map(m => {
  const film = h('source', { type: 'image/avif', media: '(prefers-reduced-motion: no-preference)' }), pick = () => { film.srcset = `films/${m.id}${light() ? '-light' : ''}.avif` }
  pick(); themed.push(pick)
  return h('li', { class: `is-${m.shape}`, id: `film-${m.id}` }, h('picture', {}, film, art(m, m.id)),
    h('div', {}, h('small', {}, [m.tag, ...m.mark].join(' · ')), h('b', {}, m.name), h('p', { class: 'line' }, m.line), h('p', {}, m.card), h('div', { class: 'links' }, m.buttons.map(([, words, url]) => link([words, url])))))
}))

/** Goes to a section or a project. A project in the shared panel is picked first, because hidden things can't be scrolled to. */
function visit(id, behavior) {
  if (panels[id]) choose(id)
  const el = document.getElementById(id)
  el && (panels[id] ? picker : el).scrollIntoView({ behavior })
}
addEventListener('hashchange', () => visit(decodeURIComponent(location.hash.slice(1))))

// ---- all work, filtered ---------------------------------------------------------------------

const everything = [...projects.more.map(p => ({ ...p, art: p.cover, links: p.url ? [[p.url.includes('github.com') ? 'Code' : 'Website', p.url], ...p.links] : [] })), ...projects.featured.map(p => ({ ...p, text: `${p.description} ${p.insight}`, art: p.id }))]  // the six above have been seen already, so they come last
const cards = everything.map(p => {
  const links = p.headline ? [['Try the model', `#${p.id}`], [p.action, p.url], ...p.links] : p.links
  const card = h('details', { class: 'card' }, h('summary', {}, h('b', {}, p.name.replace(/([a-z])(?=[A-Z])/g, '$1\u200b')), h('span', {}, [p.category, p.note].filter(Boolean).join(', ')), h('span', {}, p.stack.join(', '))),
    h('div', { class: 'more' }, p.art && !p.headline ? art(p) : undefined, h('p', {}, p.text[0].toUpperCase() + p.text.slice(1) + (p.text.endsWith('.') ? '' : '.')),
      links.length ? h('div', { class: 'links' }, links.map(link)) : undefined))
  return { p, card }
})
let category = '', all = false
const FEW = 8
const chips = ['All', ...new Set(everything.map(p => p.category))].map((c, i) => h('button', { type: 'button', 'aria-pressed': !i, onclick: () => smoothly(() => { category = i ? c : ''; filter() }) }, c))
$('#categories').append(...chips)
$('#tech').append(...[...new Set(everything.flatMap(p => p.stack))].sort().map(t => h('option', {}, t)))
$('#tech').addEventListener('change', () => smoothly(filter))
$('#look').addEventListener('input', () => filter())
$('#show-all').addEventListener('click', () => smoothly(() => { all = true; filter() }))
function filter() {
  const tech = $('#tech').value, words = $('#look').value.trim().toLowerCase().split(/\s+/)
  const shown = cards.filter(({ p }) => { const about = [p.name, p.category, p.text, ...p.stack].join(' ').toLowerCase(); return (!category || p.category === category) && (!tech || p.stack.includes(tech)) && words.every(w => about.includes(w)) })
  const whole = all || category || tech || words[0], list = whole ? shown : shown.slice(0, FEW)
  chips.forEach(b => b.setAttribute('aria-pressed', b.textContent === (category || 'All')))
  $('#cards').replaceChildren(...list.map(c => c.card))
  $('#show-all').hidden = list.length === shown.length; $('#show-all').textContent = `Show all ${shown.length}`
  $('#count').textContent = shown.length ? `${shown.length} project${shown.length === 1 ? '' : 's'}` : 'Nothing matches. Try fewer words or another technology.'
}
filter()

// ---- principles and recognition ---------------------------------------------------------------------

$('#calls').append(...principles.map(c => h('div', { class: 'call' }, h('b', {}, c.project), h('p', { class: 'ai' }, h('span', {}, 'What AI does'), c.ai ?? 'No part in the numbers'), h('p', { class: 'rule' }, h('span', {}, 'What makes the call'), c.call), h('p', {}, h('span', {}, 'How you check it'), c.check))))

$('#timeline').append(...[...achievements].reverse().sort((a, b) => !!b.top - !!a.top).map(a =>
  h('li', { class: a.top && 'top' }, h('span', { class: 'status' }, a.status), h('b', {}, a.event), h('span', {}, a.top ? `${a.host}, for ` : '', link([a.project, a.link])), h('time', {}, a.date))))

// ---- activity: saved half-years as land, and GitHub's own public feed on top ------------------------------

const short = { day: 'numeric', month: 'short' }
let ground, view = .62
function map(data) {
  ground?.stop()
  const canvas = h('canvas', { tabindex: 0, role: 'img', 'aria-label': `${data.total} contributions in the past year. Left and right arrow keys step through the days, and the full list is below.` })
  const tip = h('div', { class: 'tip', role: 'status' }), months = h('div', { class: 'months', 'aria-hidden': 'true' }), live = data.days.filter(d => d[1])
  let month = +data.days[0][0].slice(8) > 7 ? data.days[0][0].slice(0, 7) : ''
  const weeks = Math.ceil(data.days.length / 7)
  data.days.forEach(([date], i) => { if (i % 7 === 0 && date.slice(0, 7) !== month) { month = date.slice(0, 7); const at = 50 + (i / 7 - (weeks - 1) / 2) * 102 / weeks; if (at > 3 && at < 97) months.append(h('span', { style: `left:${at}%` }, day(date, { month: 'short' }))) } })
  ground = land(canvas, data.days, light, (d, x) => { tip.hidden = !d; if (d) { tip.textContent = `${d.n} on ${day(d.date, short)}`; tip.style.left = `clamp(0px, ${x + 8}px, calc(100% - 7rem))` } })
  ground.look(view)
  $('#map').replaceChildren(h('div', { class: 'land' }, canvas, tip), months,
    h('div', { class: 'reading' }, slider('From above to ground level', { min: 0, max: 1, step: .01, value: view, wide: true, input: v => ground.look(view = v) }), h('span', { class: 'note' }, 'Drag to change where you stand')),
    h('details', { class: 'how' }, h('summary', {}, 'Read it as a list'), h('ul', { class: 'days' }, [...live].reverse().map(([date, n]) => h('li', {}, `${day(date)}: ${n}`)))))
  $('#activity-words').textContent = `${data.total} public contributions in the past year. Weeks run left to right, weekdays back to front, and every dot is a real day.`
}
themed.push(() => ground.draw())

/** GitHub's event feed as plain sentences. Anything it doesn't recognise is left out. */
function sentence(e) {
  const repo = e.repo.name, at = `https://github.com/${repo}`, what = e.payload
  const known = {
    PushEvent: () => ['Pushed to', `${at}/commit/${what.head}`],
    ReleaseEvent: () => [`Released ${what.release.tag_name} of`, what.release.html_url],
    PullRequestEvent: () => [`${what.action === 'opened' ? 'Opened' : what.pull_request?.merged ? 'Merged' : 'Updated'} a pull request in`, `${at}/pull/${what.number}`],
    IssuesEvent: () => [`${what.action === 'opened' ? 'Opened' : 'Updated'} an issue in`, `${at}/issues/${what.issue.number}`],
    CreateEvent: () => what.ref_type === 'repository' ? ['Created', at] : undefined,
    PublicEvent: () => ['Made public:', at],
    ForkEvent: () => ['Forked', at],
    WatchEvent: () => ['Starred', at],
  }[e.type]?.()
  return known && { words: known[0], url: known[1], repo: repo.replace(`${LOGIN}/`, ''), date: e.created_at }
}
function ago(date) {
  const m = Math.max(0, Math.round((Date.now() - new Date(date)) / 6e4))
  return m < 1 ? 'just now' : m < 60 ? `${m} min ago` : m < 48 * 60 ? `${hours(Math.round(m / 60))} ago` : day(date, short)
}

const own = url => url.startsWith('https://github.com/')  // text and links here come from outside, so links may only go to GitHub
function facts(data, live) {
  const box = (title, ...kids) => h('div', {}, h('h3', {}, title), kids), row = (a, b) => h('li', {}, h('span', {}, a), h('span', {}, b)), c = data.commits[0]
  const list = (live?.events ?? data.commits.map(x => ({ words: x.message, url: x.url, repo: x.repo, date: x.date }))).filter(x => own(x.url))
  $('#facts').replaceChildren(
    h('div', { class: 'figures' }, [[data.total, 'contributions in a year'], [live?.repos ?? data.repos, 'public repositories'], [live?.stars ?? data.stars, 'stars']].map(([n, w]) => h('p', {}, h('b', {}, String(n)), w))),
    h('div', { class: 'columns' },
      box(live ? 'Latest on GitHub' : 'Recent work', h('ol', { class: 'feed' }, list.slice(0, 7).map(x => h('li', {}, h('time', { datetime: x.date }, ago(x.date)), h('span', {}, live ? [x.words, ' '] : [`${x.repo}: `], link([live ? x.repo : x.words, x.url]), x.times > 1 ? `, ${x.times} times` : ''))))),
      h('div', {},
        c && own(c.url) ? box('Latest commit', h('p', {}, link([c.message, c.url])), h('p', { class: 'note' }, `${c.repo}, ${day(c.date)}`)) : [],
        box('Languages', h('div', { class: 'shares', 'aria-hidden': 'true' }, data.languages.map(([, v]) => h('i', { style: `flex:${v}` }))), h('ul', {}, data.languages.map(([n, v]) => row(n, `${v}%`)))),
        data.releases.length ? box('Latest releases', h('ul', {}, data.releases.map(r => row(link([`${r.repo} ${r.tag}`, r.url]), day(r.date))))) : [])),
    h('p', { class: 'note', role: 'status' }, live ? `Read from GitHub at ${new Date(live.time).toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' })}. It checks again every five minutes while this page is open. ` : "GitHub's live feed isn't answering, so this is the last saved copy. ",
      `Contributions, commits and languages were synced ${day(data.refreshed)}, ${data.refreshed.slice(11, 16)} UTC.`))
}

const EVERY = 5 * 6e4  // GitHub allows 60 anonymous requests an hour, and each check uses two
async function fresh() {
  try { const kept = JSON.parse(sessionStorage.getItem('live')); if (Date.now() - kept.time < EVERY - 5e3) return kept } catch {}
  const get = path => fetch(`https://api.github.com/users/${LOGIN}/${path}`, { headers: { Accept: 'application/vnd.github+json' } }).then(r => r.ok ? r.json() : Promise.reject(r.status))
  const [events, repos] = await Promise.all([get('events/public?per_page=60'), get('repos?per_page=100&type=owner')])
  const mine = repos.filter(r => !r.fork && !r.private), told = []
  for (const x of events.sort((a, b) => b.created_at.localeCompare(a.created_at)).map(sentence).filter(Boolean)) { const last = told.at(-1); last && last.words === x.words && last.repo === x.repo ? last.times++ : told.push({ ...x, times: 1 }) }  // ten pushes in a row read as one line
  const live = { time: Date.now(), events: told, repos: mine.length, stars: mine.reduce((t, r) => t + r.stargazers_count, 0) }
  try { sessionStorage.setItem('live', JSON.stringify(live)) } catch {}
  return live
}
let data = saved, live
map(data); facts(data)
async function refresh() {
  const [feed, newer] = await Promise.allSettled([fresh(), fetch(`https://raw.githubusercontent.com/${LOGIN}/${LOGIN}/main/data/activity.json`).then(r => r.ok ? r.json() : Promise.reject(r.status))])
  if (feed.value) live = feed.value
  if (newer.value?.commits && newer.value.refreshed > data.refreshed) { data = newer.value; map(data) }
  facts(data, live)
}
refresh()
setInterval(() => { if (!document.hidden) refresh() }, EVERY)

// ---- theme, sections, command palette ---------------------------------------------------------------

themed.push(() => { $('#drawn').src = `assets/hero/core-${light() ? 'light' : 'dark'}.webp` })
tour().catch(() => {})  // the picture and its plain links stay if anything fails

// What each part of the core has in common with a project
const PARTS = {
  heart: ['The heart', 'It only lights up once everything around it is closed and checked. AI may read and propose. A rule you can check makes the call.'],
  vantage: ['The gears', 'Count the teeth and you know every turn. Vantage scores a portfolio with plain arithmetic, so you can redo it by hand.'],
  levee: ['The locks', 'Nothing runs until all of them are shut. LEVee pays relief money only when every one of its rules passes.'],
  dusk: ['The iris', 'It opens as far as it has to and no further. Dusk shows that someone is fit for duty and keeps the scores behind the blades.'],
  kavrix: ['The bearing', 'Seventy-two balls share one narrow track. Kavrix watches a crowd for the moment when no room is left between people.'],
  yonder: ['The rings', 'Two angles are enough to find a point again. Yonder works out 640 billion stars from their coordinates and stores none.'],
  finotch: ['The glass', 'The part you touch first. Finotch puts the MacBook notch to work for music, calendar and tasks.'],
}

/** Swaps the still for the live core, and turns the links under it into flights. */
async function tour() {
  const canvas = $('#live'), hero = $('#hero'), card = $('#place'), first = [...card.childNodes], links = [...document.querySelectorAll('.tour a')], tags = {}
  if (!document.createElement('canvas').getContext('webgl2') || navigator.connection?.saveData) return
  await new Promise(go => (window.requestIdleCallback ?? setTimeout)(go))
  const { start } = await import('./core.js')
  for (const [id, [part]] of Object.entries(PARTS)) $('#marks').append(tags[id] = h('span', {}, h('b', {}, part)))
  let hot, here = 'core'
  const core = await start(canvas, {
    still, light,
    frame() { const a = $('#frame').getBoundingClientRect(), b = canvas.getBoundingClientRect(); return { x: a.x - b.x, y: a.y - b.y, w: a.width, h: a.height } },
    tell(spots, place) {
      for (const [id, tag] of Object.entries(tags)) {
        const p = spots[id], on = p.seen && place === 'core' && id === hot
        tag.className = on ? 'on hot' : ''
        if (on) tag.style.transform = `translate(${p.x.toFixed(1)}px, ${p.y.toFixed(1)}px)`
      }
    },
  })
  themed.push(core.theme)
  hero.classList.add('ready'); canvas.tabIndex = 0; $('#switches').hidden = false
  canvas.addEventListener('gone', () => { hero.classList.remove('ready'); $('#switches').hidden = true; fly('core') })

  const light_ = id => { hot = id; core.point(id) }
  const flip = (name, on) => { const b = $(`#${name}`); on ??= b.getAttribute('aria-pressed') !== 'true'; b.setAttribute('aria-pressed', on); core.set(name, +on) }
  for (const name of ['iris', 'apart']) $(`#${name}`).addEventListener('click', () => flip(name))
  function fly(id) {
    if (id === here) return
    const p = projects.featured.find(p => p.id === id), inside = card.contains(document.activeElement)
    here = id; light_(); core.visit(id); hero.classList.toggle('away', id !== 'core')
    links.forEach(a => a.dataset.place === id ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current'))
    const back = h('button', { type: 'button', class: 'plain', onclick: () => fly('core') }, 'Back to the whole core')
    if (id === 'core') card.replaceChildren(...first)
    else {
      const [part, words] = PARTS[id]
      card.replaceChildren(h('h2', {}, p ? p.name : 'How I build'), h('p', { class: 'part' }, part), h('p', { class: 'claim' }, words), h('p', { class: 'actions' },
        p ? [h('a', { class: 'button', href: `#${id}` }, 'Try the model'), h('a', { href: `#film-${id}` }, 'See its machine'), link([p.action, p.url])] : h('a', { class: 'button', href: '#principles' }, 'See the principles'), back))
    }
    if (inside && id === 'core') links[0].focus({ preventScroll: true })
  }
  card.setAttribute('aria-live', 'polite')
  links.forEach(a => {
    a.addEventListener('click', e => { if (e.metaKey || e.ctrlKey || !hero.classList.contains('ready')) return; e.preventDefault(); fly(a.dataset.place === here ? 'core' : a.dataset.place) })
    for (const [on, off] of [['pointerenter', 'pointerleave'], ['focus', 'blur']]) { a.addEventListener(on, () => light_(a.dataset.place)); a.addEventListener(off, () => light_()) }
  })
  const find = e => { const r = canvas.getBoundingClientRect(); return core.under(e.clientX - r.x, e.clientY - r.y) }
  let press
  canvas.addEventListener('pointermove', e => { if (e.pointerType === 'mouse' && !e.buttons) { const id = find(e); if (id !== hot) light_(id); canvas.style.cursor = id ? 'pointer' : '' } })
  canvas.addEventListener('pointerleave', () => light_())
  canvas.addEventListener('pointerdown', e => { press = [e.clientX, e.clientY]; $('#switches .note').style.opacity = 0 })
  canvas.addEventListener('pointerup', e => { if (press && Math.hypot(e.clientX - press[0], e.clientY - press[1]) < 6) { const id = find(e); if (id) fly(id) } press = undefined })
  canvas.addEventListener('keydown', e => {
    const turn = { ArrowLeft: [-14, 0], ArrowRight: [14, 0], ArrowUp: [0, 7], ArrowDown: [0, -7] }[e.key], name = { i: 'iris', e: 'apart' }[e.key.toLowerCase()]
    if (e.metaKey || e.ctrlKey || !turn && !name) return
    e.preventDefault(); turn ? core.turn(...turn) : flip(name)
  })
  addEventListener('keydown', e => { if (e.key === 'Escape' && here !== 'core' && !palette.open) fly('core') })
}
const retheme = () => themed.forEach(f => f())
function toggle() { const t = light() ? 'dark' : 'light'; smoothly(() => { document.documentElement.dataset.theme = t; retheme() }); try { localStorage.setItem('theme', t) } catch {} }
$('#theme').addEventListener('click', toggle)
matchMedia('(prefers-color-scheme: light)').addEventListener('change', retheme)

const watcher = new IntersectionObserver(seen => { for (const e of seen) if (e.isIntersecting) document.querySelectorAll('.bar nav a').forEach(a => a.hash === `#${e.target.id}` ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current')) }, { rootMargin: '-45% 0px -50%' })
document.querySelectorAll('main > section[id]').forEach(x => watcher.observe(x))

const go = url => () => { if (url[0] === '#') { history.pushState(null, '', url); visit(url.slice(1)) } else location.href = url }
function menu(on) { $('#sections').classList.toggle('open', on); $('#menu').setAttribute('aria-expanded', on); $('#menu').textContent = on ? 'Close' : 'Menu' }
$('#menu').addEventListener('click', () => menu($('#menu').getAttribute('aria-expanded') !== 'true'))
$('#sections').addEventListener('click', e => { if (e.target.closest('a')) menu(false) })
addEventListener('keydown', e => { if (e.key === 'Escape' && $('#sections').classList.contains('open')) { menu(false); $('#menu').focus() } })
const commands = [...[...document.querySelectorAll('.bar nav a')].map(a => [a.textContent, 'Section', go(a.hash)]), ...projects.featured.flatMap(p => [[p.name, 'Try the model', go(`#${p.id}`)], [p.action, 'Opens the real thing', go(p.url)]]),
  ...projects.more.filter(p => p.url).map(p => [p.name, p.category, go(p.url)]), ['Switch theme', 'Light or dark', toggle], ['View portfolio', 'Link', go('https://pre-portfolio-plum.vercel.app/')], ['GitHub', 'Link', go('https://github.com/Hariharaaa')], ['Email me', 'Link', go('mailto:harihara0328@gmail.com')]]
const palette = $('#palette'), query = $('#query'), results = $('#results')
let found = [], at = 0
function point() {
  [...results.children].forEach((li, i) => li.setAttribute('aria-selected', i === at && !!found.length))
  results.children[at]?.scrollIntoView({ block: 'nearest' })
  found.length ? query.setAttribute('aria-activedescendant', `r${at}`) : query.removeAttribute('aria-activedescendant')
}
function search() {
  const q = query.value.trim().toLowerCase()
  found = commands.filter(c => `${c[0]} ${c[1]}`.toLowerCase().includes(q)).sort((a, b) => b[0].toLowerCase().startsWith(q) - a[0].toLowerCase().startsWith(q))
  at = 0
  results.replaceChildren(...found.length ? found.map((c, i) => h('li', { role: 'option', id: `r${i}`, onclick: () => run(i), onpointermove: () => { if (at !== i) { at = i; point() } } }, c[0], h('span', {}, c[1]))) : [h('li', { class: 'none' }, 'Nothing found')])
  point()
}
function run(i) { palette.close(); found[i]?.[2]() }
function openPalette() { query.value = ''; palette.showModal(); search() }
$('#open-palette').addEventListener('click', openPalette)
if (!/Mac|iP/.test(navigator.platform)) $('#palette-key').textContent = 'Ctrl K'
addEventListener('keydown', e => { if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); palette.open ? palette.close() : openPalette() } })
query.addEventListener('input', search)
query.addEventListener('keydown', e => {
  if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); at = (at + (e.key === 'ArrowDown' ? 1 : -1) + found.length) % (found.length || 1); point() }
  if (e.key === 'Enter') { e.preventDefault(); run(at) }
})
palette.addEventListener('click', e => { if (e.target === palette) palette.close() })

if (location.hash) visit(decodeURIComponent(location.hash.slice(1)), 'instant')  // sections are drawn after load
