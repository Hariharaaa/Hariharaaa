// The companion site. Text, projects and activity come from data/, which the README is built from too.
import { terrain, crowd, stars, contourPaths } from './canvas.js'

const [projects, achievements, activity] = await Promise.all(
  ['projects', 'achievements', 'activity'].map(f => fetch(`data/${f}.json`).then(r => r.ok ? r.json() : Promise.reject(f))))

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
const smoothly = change => document.startViewTransition && !still.matches ? document.startViewTransition(change) : change()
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
    const funds = [['Fund A', 50, 12, '#10b981'], ['Fund B', 30, 10, '#34d399'], ['Fund C', 20, 15, '#6ee7b7']]
    const stage = s('svg', { viewBox: '0 0 560 250', class: 'stage', role: 'img' })
    const big = h('strong'), small = h('span', { class: 'note' })
    const rupees = v => '₹' + Math.round(v * 1000).toLocaleString('en-IN')
    function draw() {
      const total = funds.reduce((t, f) => t + f[1], 0), through = funds.map(f => f[1] * f[2] / 100), sum = through.reduce((a, b) => a + b, 0)
      stage.replaceChildren()
      const scale = 190 / Math.max(total, 1), thick = 100 / Math.max(sum, 1) * Math.min(sum / Math.max(total, 1) * 5, 1)
      let y = 16, to = 125 - sum * thick / 2
      funds.forEach(([name, money, , color], i) => {
        const tall = money * scale, band = through[i] * thick, from = y + (tall - Math.min(band, tall)) / 2, end = from + Math.min(band, tall)
        if (money) stage.append(
          s('rect', { x: 92, y, width: 12, height: Math.max(tall, 1), rx: Math.min(4, tall / 2), fill: color }),
          s('path', { d: `M108 ${from}C264 ${from} 254 ${to} 412 ${to}V${to + band}C254 ${to + band} 264 ${end} 108 ${end}z`, fill: color, opacity: .62 }))
        stage.append(s('text', { x: 80, y: y + tall / 2, dy: '.35em', 'text-anchor': 'end', fill: 'currentColor', opacity: money ? 1 : .4 }, name))
        y += tall + 14; to += band
      })
      stage.append(s('rect', { x: 416, y: 125 - sum * thick / 2, width: 14, height: Math.max(sum * thick, 2), rx: 4, fill: 'currentColor' }),
        s('text', { x: 440, y: 125, dy: '-.2em', fill: 'currentColor' }, 'Northwind'), s('text', { x: 440, y: 125, dy: '1em', fill: 'currentColor' }, 'Bank'))
      const routes = funds.filter(f => f[1]).length, share = total ? (sum / total * 100).toFixed(1) : '0.0'
      big.textContent = `${share}% in one bank`
      small.textContent = total ? `${rupees(sum)} of ${rupees(total)}, through ${routes} fund${routes === 1 ? '' : 's'}` : 'Put some money in a fund'
      stage.setAttribute('aria-label', `${share}% of the money reaches Northwind Bank through ${routes} funds`)
    }
    box.append(stage, h('div', { class: 'reading', role: 'status' }, big, small),
      ...funds.map(f => slider(f[0], { min: 0, max: 100, step: 5, value: f[1], show: rupees, input: v => { f[1] = v; draw() } })),
      h('figcaption', {}, 'Move your money between three made-up funds. Each keeps 10 to 15% of itself in the same made-up bank.'))
    draw()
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
    const cone = s('path', { fill: 'var(--accent)', opacity: .16 })
    const storm = s('g', {}, ...[0, 1, 2, 3].map(i => s('path', { d: 'M0 -10C26 -24 44 2 30 30', fill: 'none', stroke: 'var(--accent)', 'stroke-width': 4.5, 'stroke-linecap': 'round', transform: `rotate(${i * 90})` })), s('circle', { r: 8, fill: 'var(--panel)', stroke: 'currentColor', 'stroke-width': 3 }))
    const wires = sites.map(([x, y]) => s('path', { d: `M${hub}Q${hub[0] - 20} ${y} ${x} ${y}`, fill: 'none', stroke: 'var(--line)', 'stroke-width': 2.5 }))
    const dots = sites.map(([cx, cy]) => s('circle', { cx, cy, r: 10, fill: 'var(--panel)', stroke: 'var(--dim)', 'stroke-width': 3 }))
    const stage = s('svg', { viewBox: '0 0 560 260', class: 'stage', role: 'img', 'aria-label': 'A storm crossing the sea toward four responders on the coast' },
      s('path', { d: 'M0 0H190C168 40 214 78 190 122S216 200 186 260H0z', fill: 'var(--bg)' }), s('path', { d: 'M190 0C168 40 214 78 190 122S216 200 186 260', fill: 'none', stroke: 'var(--sky)', 'stroke-width': 2.5 }),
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
    const view = crowd(canvas)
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
    show(tab); sync()
    box.append(h('div', { class: 'mac' }, notch, h('p', { class: 'hint' }, matchMedia('(hover: hover)').matches ? 'Hover the notch' : 'Tap the notch')),
      h('figcaption', {}, 'Start the timer, then move away. The countdown stays beside the notch.'))
  },

  dusk(box) {
    const scores = { Hands: 82, Reaction: 74, Memory: 68, Speech: 80 }
    const night = s('circle', { cy: 74, r: 78, fill: 'var(--panel)' })
    const moon = s('svg', { viewBox: '0 0 160 160', 'aria-hidden': 'true' }, s('clipPath', { id: 'moon' }, s('circle', { cx: 80, cy: 80, r: 70 })),
      s('g', { 'clip-path': 'url(#moon)' }, s('circle', { cx: 80, cy: 80, r: 70, fill: 'var(--accent)' }),
        [[52, 58, 15], [98, 44, 9], [108, 92, 19], [66, 112, 12]].map(([cx, cy, r]) => s('circle', { cx, cy, r, fill: 'var(--panel)', opacity: .28 })), night),
      s('circle', { cx: 80, cy: 80, r: 70, fill: 'none', stroke: 'var(--accent)', 'stroke-width': 2 }))
    const big = h('strong'), small = h('span', { class: 'note' }), result = h('dd'), print = h('dd', { class: 'print' })
    async function draw() {
      const all = Object.values(scores), average = Math.round(all.reduce((a, b) => a + b, 0) / all.length), fit = average >= 60, record = JSON.stringify(scores)
      night.setAttribute('cx', 80 - average * 1.5)
      big.textContent = fit ? 'Fit for duty' : 'Not fit for duty'
      small.textContent = `Average ${average}, and 60 is enough`
      result.textContent = fit ? 'Fit' : 'Not fit'
      const hash = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(record))
      if (record === JSON.stringify(scores)) print.textContent = [...new Uint8Array(hash)].map(b => b.toString(16).padStart(2, '0')).join('')
    }
    box.append(h('div', { class: 'passport' }, moon, h('div', {}, h('h4', {}, 'On the blockchain'),
      h('dl', {}, h('dt', {}, 'Employee'), h('dd', {}, 'E-1042'), h('dt', {}, 'Result'), result, h('dt', {}, 'Fingerprint'), print))),
      h('div', { class: 'reading', role: 'status' }, big, small),
      ...Object.keys(scores).map(k => slider(k, { min: 0, max: 100, value: scores[k], show: String, input: v => { scores[k] = v; draw() } })),
      h('figcaption', {}, 'A made-up worker. Move a score: the fingerprint changes completely, but the score itself is never published.'))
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

$('#featured').replaceChildren()
for (const p of projects.featured) {
  const lab = h('figure', { class: 'lab', '--accent': p.accent })
  lab.style.margin = 0
  const el = h('article', { class: 'project', id: p.id },
    h('div', { class: 'about' }, h('h3', {}, p.headline), h('p', {}, p.description), h('p', { class: 'proof' }, p.proof), h('p', { class: 'stack' }, p.stack.join(' · ')),
      h('div', { class: 'actions' }, h('a', { class: 'button', href: p.url }, p.action), p.links.map(link))),
    lab, h('details', { class: 'how' }, h('summary', {}, `How ${p.name} fits together`), flow(p.flow)))
  const tint = () => [el, lab].forEach(x => x.style.setProperty('--accent', light() ? p.accentLight : p.accent))
  tint(); themed.push(tint)
  $('#featured').append(el)
  labs[p.id](lab)
}

// ---- all work, filtered ---------------------------------------------------------------------

const everything = [...projects.featured.map(p => ({ ...p, text: p.description, art: p.id })), ...projects.more.map(p => ({ ...p, art: p.cover, links: p.url ? [[p.url.includes('github.com') ? 'Code' : 'Website', p.url], ...p.links] : [] }))]
const cards = everything.map(p => {
  const links = p.headline ? [[p.action, p.url], ...p.links] : p.links
  const card = h('details', { class: 'card' }, h('summary', {}, h('b', {}, p.name.replace(/([a-z])(?=[A-Z])/g, '$1\u200b')), h('span', {}, [p.category, p.note].filter(Boolean).join(' · '))),
    h('div', { class: 'more' }, p.art ? h('img', { src: `assets/projects/${p.art}.svg`, alt: p.alt, loading: 'lazy' }) : undefined, h('p', {}, p.text[0].toUpperCase() + p.text.slice(1) + (p.text.endsWith('.') ? '' : '.')),
      p.stack.length ? h('p', { class: 'note' }, p.stack.join(' · ')) : undefined, links.length ? h('div', { class: 'links' }, links.map(link)) : undefined))
  return { p, card }
})
let category = ''
const chips = ['All', ...new Set(everything.map(p => p.category))].map((c, i) => h('button', { type: 'button', 'aria-pressed': !i, onclick: () => smoothly(() => { category = i ? c : ''; filter() }) }, c))
$('#categories').append(...chips)
$('#tech').append(...[...new Set(everything.flatMap(p => p.stack))].sort().map(t => h('option', {}, t)))
$('#tech').addEventListener('change', () => smoothly(filter))
function filter() {
  const tech = $('#tech').value, shown = cards.filter(({ p }) => (!category || p.category === category) && (!tech || p.stack.includes(tech)))
  chips.forEach(b => b.setAttribute('aria-pressed', b.textContent === (category || 'All')))
  $('#cards').replaceChildren(...shown.map(c => c.card))
  $('#count').textContent = shown.length ? `${shown.length} project${shown.length === 1 ? '' : 's'}` : 'Nothing matches both. Try another technology.'
}
filter()

// ---- achievements ------------------------------------------------------------------------------

const deep = { '#34D399': '#047857', '#38BDF8': '#0369a1', '#A78BFA': '#6d28d9', '#FB7185': '#be123c', '#FBBF24': '#b45309' }
$('#timeline').append(...[...achievements].sort((a, b) => !!b.top - !!a.top).map(a => {
  const li = h('li', { class: a.top && 'top' }, h('span', { class: 'status' }, a.status), h('b', {}, a.event), a.top ? `${a.host}. ` : '', link([a.project, a.link]), `, ${a.date}`)
  const tint = () => li.style.setProperty('--accent', light() ? deep[a.color] : a.color)
  tint(); themed.push(tint)
  return li
}))

// ---- activity: the same terrain as the README, but you can read each day ---------------------------

function map() {
  const W = 1120, dx = 41.5, dy = 28, x0 = 40, y0 = 30, first = new Date(activity.days[0][0] + 'T12:00Z')
  const spots = activity.days.map(([date, n]) => { const i = Math.round((new Date(date + 'T12:00Z') - first) / 864e5); return { x: x0 + Math.floor(i / 7) * dx, y: y0 + i % 7 * dy, n, date } })
  const live = spots.filter(d => d.n), most = Math.max(1, ...live.map(d => d.n)), tip = h('div', { class: 'tip', role: 'status' })
  const field = (x, y) => live.reduce((t, d) => t + Math.sqrt(d.n) * Math.exp(-(((x - d.x) / 52) ** 2) - ((y - d.y) / 38) ** 2), 0)
  const top = Math.max(1, ...live.map(d => field(d.x, d.y)))
  const svg = s('svg', { viewBox: `0 0 ${W} 262`, role: 'img', 'aria-label': `${activity.total} contributions in the past year. The busiest recent day had ${most}.` },
    s('defs', {}, s('linearGradient', { id: 'age', gradientUnits: 'userSpaceOnUse', x1: x0, x2: x0 + 25 * dx, y1: 0, y2: 0 }, s('stop', { 'stop-color': 'var(--violet)' }), s('stop', { offset: 1, 'stop-color': 'var(--sky)' }))),
    contourPaths(field, W, 236, 8, Array.from({ length: 13 }, (_, i) => top * .05 * 1.27 ** i)).map((d, i) => s('path', { d, fill: 'none', stroke: 'url(#age)', 'stroke-width': 1.4, opacity: .25 + .05 * i })))
  const show = d => { tip.textContent = `${d.n} on ${day(d.date)}`; tip.style.left = `clamp(80px, ${d.x / W * 100}%, calc(100% - 80px))`; tip.style.top = `${d.y / 262 * 100}%`; tip.style.opacity = 1 }
  for (const d of spots) svg.append(s('circle', d.n ? { class: 'day', cx: d.x, cy: d.y, r: 4 + 9 * Math.sqrt(d.n / most), fill: 'url(#age)', stroke: 'transparent', 'stroke-width': 12, onpointerenter: () => show(d), onpointerleave: () => { tip.style.opacity = 0 } } : { cx: d.x, cy: d.y, r: 1.8, fill: 'var(--line)' }))
  let month = first.getUTCDate() > 7 ? first.getUTCMonth() : -1
  for (const d of spots) { const m = new Date(d.date + 'T12:00Z').getUTCMonth(); if (m !== month && d.y === y0) { month = m; svg.append(s('text', { x: d.x, y: 254, 'text-anchor': 'middle', 'font-size': 14, fill: 'var(--dim)' }, day(d.date, { month: 'short' }))) } }
  $('#map').append(h('div', {}, svg, tip))
  $('#map').scrollLeft = 1e4  // on a phone, start at the latest weeks
  $('#activity-words').textContent = `${activity.total} contributions in the past year, and the last six months as terrain. Every dot is a day. Last refreshed ${day(activity.refreshed)}.`
  const box = (title, ...kids) => h('div', {}, h('h3', {}, title), kids), row = (a, b) => h('li', {}, h('span', {}, a), h('span', {}, b)), c = activity.commit
  $('#facts').append(...[c && box('Latest commit', h('b', {}, c.repo), h('p', {}, c.message), h('p', {}, day(c.date))), box('Recently updated', h('ul', {}, activity.recent.map(r => row(r.repo, day(r.date, { day: 'numeric', month: 'short' }))))),
    box('Languages', h('ul', {}, activity.languages.map(([n, v]) => row(n, `${v}%`)))), box('In public', h('ul', {}, row('Repositories', activity.repos), row('Stars', activity.stars)))].filter(Boolean))
  const table = h('details', { class: 'how' }, h('summary', {}, 'Read it as a list'), h('ul', {}, [...live].reverse().map(d => h('li', {}, `${day(d.date)}: ${d.n}`))))
  $('#facts').after(table)
}
map()

// ---- theme, sections, command palette ---------------------------------------------------------------

const ground = terrain($('#terrain'), still, light)
themed.push(ground.paint)
const retheme = () => themed.forEach(f => f())
function toggle() { const t = light() ? 'dark' : 'light'; smoothly(() => { document.documentElement.dataset.theme = t; retheme() }); try { localStorage.setItem('theme', t) } catch {} }
$('#theme').addEventListener('click', toggle)
matchMedia('(prefers-color-scheme: light)').addEventListener('change', retheme)

const watcher = new IntersectionObserver(seen => { for (const e of seen) if (e.isIntersecting) document.querySelectorAll('.bar nav a').forEach(a => a.hash === `#${e.target.id}` ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current')) }, { rootMargin: '-45% 0px -50%' })
document.querySelectorAll('main > section[id]').forEach(x => watcher.observe(x))

const go = url => () => { if (url[0] === '#') { location.hash = url; document.querySelector(url)?.scrollIntoView() } else location.href = url }
const commands = [...[...document.querySelectorAll('.bar nav a')].map(a => [a.textContent, 'Section', go(a.hash)]), ...projects.featured.flatMap(p => [[p.name, 'Try it here', go(`#${p.id}`)], [p.action, 'Opens the real thing', go(p.url)]]),
  ...projects.more.filter(p => p.url).map(p => [p.name, p.category, go(p.url)]), ['Switch theme', 'Light or dark', toggle], ['View portfolio', 'Link', go('https://pre-portfolio-plum.vercel.app/')], ['GitHub', 'Link', go('https://github.com/Hariharaaa')], ['Email me', 'Link', go('mailto:harihara0328@gmail.com')]]
const palette = $('#palette'), query = $('#query'), results = $('#results')
let found = [], at = 0
function mark() {
  [...results.children].forEach((li, i) => li.setAttribute('aria-selected', i === at && !!found.length))
  results.children[at]?.scrollIntoView({ block: 'nearest' })
  found.length ? query.setAttribute('aria-activedescendant', `r${at}`) : query.removeAttribute('aria-activedescendant')
}
function search() {
  const q = query.value.trim().toLowerCase()
  found = commands.filter(c => `${c[0]} ${c[1]}`.toLowerCase().includes(q)).sort((a, b) => b[0].toLowerCase().startsWith(q) - a[0].toLowerCase().startsWith(q))
  at = 0
  results.replaceChildren(...found.length ? found.map((c, i) => h('li', { role: 'option', id: `r${i}`, onclick: () => run(i), onpointermove: () => { if (at !== i) { at = i; mark() } } }, c[0], h('span', {}, c[1]))) : [h('li', { class: 'none' }, 'Nothing found')])
  mark()
}
function run(i) { palette.close(); found[i]?.[2]() }
function openPalette() { query.value = ''; palette.showModal(); search() }
$('#open-palette').addEventListener('click', openPalette)
if (!/Mac|iP/.test(navigator.platform)) $('#palette-key').textContent = 'Ctrl K'
addEventListener('keydown', e => { if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); palette.open ? palette.close() : openPalette() } })
query.addEventListener('input', search)
query.addEventListener('keydown', e => {
  if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); at = (at + (e.key === 'ArrowDown' ? 1 : -1) + found.length) % (found.length || 1); mark() }
  if (e.key === 'Enter') { e.preventDefault(); run(at) }
})
palette.addEventListener('click', e => { if (e.target === palette) palette.close() })

if (location.hash) document.getElementById(decodeURIComponent(location.hash.slice(1)))?.scrollIntoView({ behavior: 'instant' })  // sections are drawn after load
