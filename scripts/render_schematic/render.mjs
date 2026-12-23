// Render a structure .nbt (Create schematic) to PNG without starting the game.
//
// Setup, once (Playwright with Chromium must be installed as well; the cloud
// environment already has it, elsewhere: npm i --no-save playwright):
//     npm ci --prefix scripts/render_schematic
// With Google Chrome installed no second browser is needed: npm i --no-save
// --ignore-scripts playwright, and set EGSF_CHROME=1.
//
// Usage (from the repo root):
//     node scripts/render_schematic/render.mjs schematics/eg_guild_hq.nbt out_dir
//
// Writes front, front_right, back_left, top, eye_level and cutaway (west half
// removed), plus sheet.png with all of them. The front is south (+z), as in
// legacy/build_hq.py. Options:
//     --cut x:20-40            only draw this slice (x, y or z; may repeat)
//     --eye 30,3,70 --at 31,8,0   one more picture, custom.png, from this spot
//     --jar namespace=path     jar of a mod that mods/<namespace>.pw.toml lacks
//
// Block models and textures are downloaded, never committed: vanilla 1.20.1
// from Mojang, mods from the pinned URL in mods/<namespace>.pw.toml. They are
// kept in ~/.cache/egsf-render.
//
// What it does not show: light and shadow, entities, and the parts a mod draws
// with its own code (moving Create parts, OBJ models). Blocks it cannot draw
// are listed at the end.
import { createHash } from 'node:crypto'
import fs from 'node:fs'
import { createRequire } from 'node:module'
import os from 'node:os'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { gunzipSync } from 'node:zlib'
import { NbtFile } from 'deepslate'
import { buildSync } from 'esbuild'
import { unzipSync } from 'fflate'

const HERE = path.dirname(fileURLToPath(import.meta.url))
const ROOT = path.resolve(HERE, '../..')
const CACHE = path.join(os.homedir(), '.cache', 'egsf-render')
const MC = '1.20.1'
const MANIFEST = 'https://piston-meta.mojang.com/mc/game/version_manifest_v2.json'
const WIDTH = 1400, HEIGHT = 1000

function fail(msg) { console.error('ERROR: ' + msg); process.exit(1) }

// ---------------------------------------------------------------- arguments

const files = [], cuts = [], jars = {}
let eye, at
const triple = s => {
  const v = (s ?? '').split(',').map(Number)
  if (v.length !== 3 || v.some(Number.isNaN)) fail(`expected x,y,z, got ${s}`)
  return v
}
const argv = process.argv.slice(2)
while (argv.length) {
  const a = argv.shift()
  if (a === '--cut') {
    const m = /^([xyz]):(\d+)-(\d+)$/.exec(argv.shift() ?? '')
    if (!m) fail('--cut needs AXIS:MIN-MAX, for example x:20-40')
    cuts.push(['xyz'.indexOf(m[1]), +m[2], +m[3]])
  } else if (a === '--eye') eye = triple(argv.shift())
  else if (a === '--at') at = triple(argv.shift())
  else if (a === '--jar') {
    const [ns, p] = (argv.shift() ?? '').split('=')
    if (!p) fail('--jar needs namespace=path')
    jars[ns] = p
  } else if (a.startsWith('--')) fail('unknown option ' + a)
  else files.push(a)
}
if (files.length !== 2) fail('usage: render.mjs <file.nbt> <out_dir> [options]')
if (!eye !== !at) fail('--eye and --at go together')
const [input, outDir] = files

// ---------------------------------------------------------------- assets

async function download(url, name, algo, hash) {
  const p = path.join(CACHE, name)
  const ok = b => createHash(algo).update(b).digest('hex') === hash
  if (fs.existsSync(p) && ok(fs.readFileSync(p))) return p
  console.log('downloading', name)
  const r = await fetch(url)
  if (!r.ok) fail(`${url}: HTTP ${r.status}`)
  const b = Buffer.from(await r.arrayBuffer())
  if (!ok(b)) fail(`${name}: ${algo} does not match`)
  fs.mkdirSync(CACHE, { recursive: true })
  fs.writeFileSync(p, b)
  return p
}

async function vanillaJar() {
  const meta = path.join(CACHE, `${MC}.json`)
  if (!fs.existsSync(meta)) {
    const list = await (await fetch(MANIFEST)).json()
    const v = await (await fetch(list.versions.find(v => v.id === MC).url)).json()
    fs.mkdirSync(CACHE, { recursive: true })
    fs.writeFileSync(meta, JSON.stringify(v.downloads.client))
  }
  const { url, sha1 } = JSON.parse(fs.readFileSync(meta))
  return download(url, `minecraft-${MC}.jar`, 'sha1', sha1)
}

async function modJar(ns) {
  if (jars[ns]) return jars[ns]
  const toml = path.join(ROOT, 'mods', `${ns}.pw.toml`)
  if (!fs.existsSync(toml)) return null
  const get = k => new RegExp(`^${k} = "(.*)"`, 'm').exec(fs.readFileSync(toml, 'utf8'))?.[1]
  if (!get('url')) return null
  return download(get('url'), path.basename(get('filename')), get('hash-format'), get('hash'))
}

const nbt = fs.readFileSync(input)
const raw = nbt[0] === 0x1f ? gunzipSync(nbt) : nbt
const names = new Set()
NbtFile.read(new Uint8Array(raw)).root.getList('palette', 10).forEach(s => names.add(s.getString('Name')))
names.delete('minecraft:air')

const assets = {}, missing = new Set()
for (const ns of new Set(['minecraft', ...[...names].map(n => n.split(':')[0])])) {
  const jar = ns === 'minecraft' ? await vanillaJar() : await modJar(ns)
  if (!jar) { console.log(`no jar for ${ns}: pass --jar ${ns}=path`); continue }
  const keep = /^assets\/[^/]+\/(blockstates\/|models\/|textures\/(block|entity)\/).*\.(json|png)$/
  Object.assign(assets, unzipSync(fs.readFileSync(jar), { filter: f => keep.test(f.name) }))
}
const full = id => id.includes(':') ? id : 'minecraft:' + id
const asset = (id, dir, ext) => {
  const [ns, p] = full(id).split(':')
  return assets[`assets/${ns}/${dir}/${p}.${ext}`]
}
const json = b => JSON.parse(Buffer.from(b).toString())

const states = {}, models = {}, textures = {}
function addTexture(id) {
  const b = asset(id, 'textures', 'png')
  if (b) textures[full(id)] = Buffer.from(b).toString('base64')
}
function addModel(id) {
  id = full(id)
  if (models[id]) return
  const b = asset(id, 'models', 'json')
  if (!b) return
  const m = models[id] = json(b)
  if (m.parent) addModel(m.parent)
  for (const t of Object.values(m.textures ?? {})) if (typeof t === 'string' && !t.startsWith('#')) addTexture(t)
}
const CUBE = /^minecraft:block\/(cube|cube_all|cube_column|cube_column_horizontal|cube_bottom_top)$/
function lineage(id) {
  const out = []
  for (id = full(id); id && !out.includes(id); id = models[id]?.parent && full(models[id].parent)) out.push(id)
  return out
}
// Drawn by code in the game, but deepslate knows how to draw them.
const SPECIAL = /(:|_)(chest|bed|sign|banner|skull|head|shulker_box|bell|conduit|decorated_pot|water|lava)$/
for (const n of names) {
  const b = asset(n, 'blockstates', 'json')
  if (!b) { missing.add(n); continue }
  const def = json(b)
  const refs = [...JSON.stringify(def).matchAll(/"model":"([^"]+)"/g)].map(m => m[1])
  refs.forEach(addModel)
  const drawable = refs.some(r => lineage(r).some(m => models[m]?.elements))
  if (!drawable && !SPECIAL.test(n)) missing.add(n)
  states[n] = {
    def,
    opaque: refs.length > 0 && refs.every(r => lineage(r).some(m => CUBE.test(m))) && !/glass|leaves|ice$/.test(n),
    glass: /glass/.test(n),
  }
}
if ([...names].some(n => SPECIAL.test(n))) {
  for (const k of Object.keys(assets)) {
    const m = /^assets\/([^/]+)\/textures\/(entity\/(?:chest|bed|signs|banner|shulker|bell|conduit|decorated_pot|skeleton|zombie|creeper).*|block\/(?:water|lava)_\w+)\.png$/.exec(k)
    if (m) addTexture(`${m[1]}:${m[2]}`)
  }
  // deepslate asks for the path newer versions use
  textures['minecraft:entity/banner/banner_base'] = textures['minecraft:entity/banner_base']
}

// ---------------------------------------------------------------- render

let chromium
try {
  ({ chromium } = createRequire(import.meta.url)('playwright'))
} catch { fail('Playwright is missing: npm i --no-save playwright && npx playwright install chromium') }
const bundle = buildSync({ entryPoints: [path.join(HERE, 'page.js')], bundle: true, write: false, absWorkingDir: HERE })
const browser = await chromium.launch({ channel: process.env.EGSF_CHROME ? 'chrome' : undefined, args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] })
try {
  const page = await browser.newPage()
  page.on('pageerror', e => console.log('page error:', e.message))
  page.on('console', m => { if (m.type() === 'error') console.log('page:', m.text().slice(0, 300)) })
  await page.setContent('<canvas></canvas>')
  await page.addScriptTag({ content: bundle.outputFiles[0].text })
  const size = await page.evaluate(a => window.init(a),
    { nbt: raw.toString('base64'), states, models, textures, width: WIDTH, height: HEIGHT })
  const [X, Y, Z] = size
  const box = [[0, 0, 0], [X, Y, Z]]
  for (const [i, lo, hi] of cuts) { box[0][i] = lo; box[1][i] = Math.min(hi + 1, size[i]) }
  const half = [[...box[0]], [...box[1]]]
  half[0][0] = Math.floor((box[0][0] + box[1][0]) / 2)
  const views = {
    front: { yaw: 0, pitch: 8 },
    front_right: { yaw: 38, pitch: 28 },
    back_left: { yaw: 218, pitch: 28 },
    top: { yaw: 0, pitch: 90 },
    eye_level: { eye: [X / 2 + 6, 2.6, Z + 16], at: [X / 2, Y * 0.3, Z / 2], fov: 75 },
    cutaway: { yaw: -90, pitch: 14, box: half },
  }
  if (eye) views.custom = { eye, at, fov: 70 }
  fs.mkdirSync(outDir, { recursive: true })
  const save = (name, url) => fs.writeFileSync(path.join(outDir, name + '.png'), Buffer.from(url.split(',')[1], 'base64'))
  for (const [name, v] of Object.entries(views)) save(name, await page.evaluate(a => window.shot(a), { name, box, ...v }))
  save('sheet', await page.evaluate(() => window.sheet()))
  console.log(`${path.basename(input)}: ${X}x${Y}x${Z}, ${await page.evaluate(() => window.count)} blocks -> ${outDir}`)
  const untextured = await page.evaluate(() => [...window.untextured])
  if (untextured.length) console.log('texture missing (magenta):', untextured.join(', '))
  if (missing.size) console.log('NOT drawn:', [...missing].join(', '))
} finally { await browser.close() }
