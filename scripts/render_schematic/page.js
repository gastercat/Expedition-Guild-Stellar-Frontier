// Runs inside the browser page that render.mjs opens.
import { BlockDefinition, BlockModel, NbtFile, Structure, StructureRenderer } from 'deepslate'
import { mat4, vec3, vec4 } from 'gl-matrix'

const SKY = [0.62, 0.76, 0.9]
const CELL = 64   // atlas cell; deepslate's own atlas crops everything to 16x16
const bytes = s => Uint8Array.from(atob(s), c => c.charCodeAt(0))
const shots = []
window.untextured = new Set()
let gl, renderer, source, resources, shown

async function buildAtlas(textures) {
  const ids = Object.keys(textures)
  let n = 1
  while (n * n < ids.length + 1) n *= 2
  const canvas = document.createElement('canvas')
  canvas.width = canvas.height = n * CELL
  const ctx = canvas.getContext('2d', { willReadFrequently: true })
  ctx.imageSmoothingEnabled = false
  ctx.fillStyle = 'magenta'   // cell 0: missing texture
  ctx.fillRect(0, 0, CELL, CELL)
  const uv = {}
  for (const [i, id] of ids.entries()) {
    const x = (i + 1) % n, y = Math.floor((i + 1) / n)
    const img = await createImageBitmap(new Blob([bytes(textures[id])], { type: 'image/png' }))
    const h = img.height > img.width && img.height % img.width === 0 ? img.width : img.height   // first frame only
    ctx.drawImage(img, 0, 0, img.width, h, x * CELL, y * CELL, CELL, CELL)
    uv[id] = [x / n, y / n, (x + 1) / n, (y + 1) / n]
  }
  const data = ctx.getImageData(0, 0, canvas.width, canvas.height)
  return {
    getTextureAtlas: () => data,
    getTextureUV: id => {
      if (!uv[id.toString()]) window.untextured.add(id.toString())
      return uv[id.toString()] ?? [0, 0, 1 / n, 1 / n]
    },
    getPixelSize: () => 1 / (n * CELL),
  }
}

window.init = async ({ nbt, states, models, textures, width, height }) => {
  const defs = {}, mods = {}
  for (const [id, m] of Object.entries(models)) mods[id] = BlockModel.fromJson(m)
  const getBlockModel = id => mods[id.toString()] ?? null
  for (const m of Object.values(mods)) m.flatten({ getBlockModel })
  for (const [id, s] of Object.entries(states)) defs[id] = BlockDefinition.fromJson(s.def)
  resources = {
    getBlockModel,
    getBlockDefinition: id => defs[id.toString()] ?? null,
    getBlockFlags: id => {
      const s = states[id.toString()]
      return { opaque: !!s?.opaque, semi_transparent: !!s?.glass, self_culling: !!s?.glass }
    },
    getBlockProperties: () => null,
    getDefaultBlockProperties: () => null,
    ...await buildAtlas(textures),
  }
  source = Structure.fromNbt(NbtFile.read(bytes(nbt)).root)
  const canvas = document.querySelector('canvas')
  canvas.width = width
  canvas.height = height
  gl = canvas.getContext('webgl', { preserveDrawingBuffer: true, antialias: true })
  window.count = source.getBlocks().filter(b => b.state.getName().path !== 'air').length
  return source.getSize()
}

function show(box) {
  if (shown === JSON.stringify(box)) return
  shown = JSON.stringify(box)
  const s = new Structure(source.getSize())
  for (const b of source.getBlocks()) {
    if (b.state.getName().path === 'air') continue
    if (b.pos.some((p, i) => p < box[0][i] || p >= box[1][i])) continue
    s.addBlock(b.pos, b.state.getName(), b.state.getProperties(), b.nbt)
  }
  if (renderer) renderer.setStructure(s)
  else renderer = new StructureRenderer(gl, s, resources, { chunkSize: 16 })
  renderer.setViewport(0, 0, gl.canvas.width, gl.canvas.height)
}

// The closest camera in this direction that still shows the whole box.
function fit(box, yaw, pitch, proj) {
  const y = yaw * Math.PI / 180, p = pitch * Math.PI / 180
  const dir = [Math.sin(y) * Math.cos(p), Math.sin(p), Math.cos(y) * Math.cos(p)]
  const at = box[0].map((lo, i) => (lo + box[1][i]) / 2)
  const up = pitch > 89 ? [0, 0, -1] : [0, 1, 0]
  for (let d = 4; ; d *= 1.03) {
    const view = mat4.lookAt(mat4.create(), vec3.scaleAndAdd(vec3.create(), at, dir, d), at, up)
    const m = mat4.mul(mat4.create(), proj, view)
    let ok = true
    for (let c = 0; c < 8; c++) {
      const v = vec4.transformMat4(vec4.create(), [box[c & 1][0], box[c >> 1 & 1][1], box[c >> 2][2], 1], m)
      ok &&= v[3] > 0 && Math.abs(v[0]) < 0.94 * v[3] && Math.abs(v[1]) < 0.94 * v[3]
    }
    if (ok) return view
  }
}

window.shot = ({ name, box, yaw, pitch, eye, at, fov = 50 }) => {
  show(box)
  const { width, height } = gl.canvas
  const proj = mat4.perspective(mat4.create(), fov * Math.PI / 180, width / height, 0.1, 2000)
  const view = eye ? mat4.lookAt(mat4.create(), eye, at, [0, 1, 0]) : fit(box, yaw, pitch, proj)
  renderer.projMatrix = proj
  gl.clearColor(...SKY, 1)
  gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT)
  renderer.drawStructure(view)
  const copy = document.createElement('canvas')
  copy.width = width
  copy.height = height
  const ctx = copy.getContext('2d')
  ctx.fillStyle = '#9ec2e6'   // glass leaves the WebGL canvas partly transparent
  ctx.fillRect(0, 0, width, height)
  ctx.drawImage(gl.canvas, 0, 0)
  shots.push([name, copy])
  return copy.toDataURL('image/png')
}

window.sheet = () => {
  const w = gl.canvas.width / 2, h = gl.canvas.height / 2, cols = 3
  const c = document.createElement('canvas')
  c.width = w * cols
  c.height = h * Math.ceil(shots.length / cols)
  const ctx = c.getContext('2d')
  ctx.font = '20px sans-serif'
  shots.forEach(([name, img], i) => {
    const x = i % cols * w, y = Math.floor(i / cols) * h
    ctx.drawImage(img, x, y, w, h)
    ctx.fillStyle = '#123'
    ctx.fillText(name, x + 12, y + 28)
  })
  return c.toDataURL('image/png')
}
