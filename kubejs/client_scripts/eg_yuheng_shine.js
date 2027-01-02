// Expedition Guild: the light that runs over the metal of 玉衡
//
// Up the shaft and round the ring on both sides, in the colour that is in the ring (Project Maintainer,
// 2027-01-03). Only over silver and blue: gold, stars and the lines of light stay as
// they are, or they would drown in it, as they do on the tachi.
//
// It is the light of the guns (eg_thunder_glint.js, whose helpers tg... draw it, and whose header has the sources). What is
// different: the mesh is not taken from the game but written by scripts/art/build_yuheng_staff.py --ship, which knows how
// far every corner is from the lower tip (kubejs/assets/egsf/shine/yuheng.json). It goes to the graphics card once.
//
// Source: ResourceManager#openAsReader (Minecraft 1.20.1, javap).

const YS_PARTS = ['staff', 'wing_r', 'wing_l']
const YS_TAGS = {
  starfall: '{glowing:1b,layers:[{design:"egsf:textures/glint/thunder_current.png",colors:[I;-4616961,-1586945],speed:0.6f,interpolate:1b,scale:1.0f,simultaneous:0b},{design:"egsf:textures/glint/thunder_surge.png",colors:[I;-7717633],speed:0.4f,interpolate:1b,scale:1.0f,simultaneous:0b},{design:"egsf:textures/glint/thunder_surge.png",colors:[I;-9824],speed:0.4f,interpolate:1b,scale:1.0f,simultaneous:0b}]}',
  winter: '{glowing:1b,layers:[{design:"egsf:textures/glint/thunder_current.png",colors:[I;-7546625,-3083521],speed:0.6f,interpolate:1b,scale:1.0f,simultaneous:0b},{design:"egsf:textures/glint/thunder_surge.png",colors:[I;-13847297],speed:0.4f,interpolate:1b,scale:1.0f,simultaneous:0b},{design:"egsf:textures/glint/thunder_surge.png",colors:[I;-1],speed:0.4f,interpolate:1b,scale:1.0f,simultaneous:0b}]}',
  moonprayer: '{glowing:1b,layers:[{design:"egsf:textures/glint/thunder_current.png",colors:[I;-3614465,-1],speed:0.6f,interpolate:1b,scale:1.0f,simultaneous:0b},{design:"egsf:textures/glint/thunder_surge.png",colors:[I;-7362305],speed:0.4f,interpolate:1b,scale:1.0f,simultaneous:0b},{design:"egsf:textures/glint/thunder_surge.png",colors:[I;-7520],speed:0.4f,interpolate:1b,scale:1.0f,simultaneous:0b}]}'
}
const ysData = {}
let ysBones = null
let ysWhole = null                      // all three in one, for as long as the wings are shut: a third of the drawing
let ysOpen = 0                          // how far the wings are apart, in blocks, for the pose that is drawn
let ysOff = false

function ysBake(row) {
  const made = new TG_BUILDER(row.length * 4)
  made.begin(TG_MODE.QUADS, TG_FORMAT.POSITION_TEX)
  for (let i = 0; i < row.length; i += 5) made.vertex(row[i] / 1000, row[i + 1] / 1000, row[i + 2] / 1000).uv(row[i + 3] / 1000, row[i + 4] / 1000).endVertex()
  const baked = new TG_BUFFER(TG_USAGE.STATIC)
  baked.bind()
  baked.upload(made.end())
  TG_BUFFER.unbind()
  return baked
}

function ysLoad() {
  const reader = Client.resourceManager.openAsReader(new TG_ID('egsf', 'shine/yuheng.json'))
  const mesh = JSON.parse(String(reader.readLine()))
  reader.close()
  const side = { staff: 0, wing_r: 1, wing_l: -1 }
  // a bone as tgPlace wants it: the wings slide
  ysWhole = [{ baked: ysBake(YS_PARTS.reduce((all, name) => all.concat(mesh[name]), [])), at: null, path: [] }]
  ysBones = YS_PARTS.map(name => ({ baked: ysBake(mesh[name]), at: null, path: [{ visible: true, translateAndRotateAndScale: pose => pose.translate(ysOpen * side[name], 0, 0) }] }))
}

// pose: the hand is at its origin, as in dsYuheng, which calls this once the staff itself is drawn.
function ysShine(pose, light, open) {
  if (ysOff) return
  try {
    if (!ysBones) ysLoad()
    if (!ysData[light]) ysData[light] = TG_GLINT.fromTag(NBT.toTagCompound(YS_TAGS[light]))
    ysOpen = open
    tgShine(pose, open > 0 ? ysBones : ysWhole, ysData[light])
  } catch (e) {
    ysOff = true
    console.error('[eg_yuheng_shine] off: ' + e)
  }
}
