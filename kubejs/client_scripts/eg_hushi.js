// Expedition Guild: 弧矢 changes its form in the hand and on other players
//
// The rules: startup_scripts/eg_hushi.js. The model has an empty bone hs_hook before all that moves; TaCZ asks it for
// something to draw (setFunctionalRenderer) and then the gun in question is known. We never draw anything, only put the
// pieces where they belong in this frame: both wings first, then the barrel, the foremost piece first.
// The numbers and the way are those of scripts/art/build_hushi_gun.py (places()), which checks that nothing runs into
// anything. The model lies x mirrored and y down in the game, so a place there turns half round the barrel: (x, y, z) -> (-x, -y, z).
//
// Sources: TimelessAPI.getGunDisplay, GunDisplayInstance, BedrockGunModel#getCurrentGunItem, BedrockPart (tacz
// 1.2.0-hotfix, javap), as in eg_thunder_glint.js. Seen in game 2027-01-02.

const HV_API = Java.loadClass('com.tacz.guns.api.TimelessAPI')
const HV_GUN = Java.loadClass('com.tacz.guns.api.item.IGun')
const HV_RL = Java.loadClass('net.minecraft.resources.ResourceLocation')
const HV_TURN = Java.loadClass('org.joml.Quaternionf')
const HV_VEC = Java.loadClass('org.joml.Vector3f')
const HV_TIME = 720                                              // ms; a little less than the lock
const HV_BARREL = [['hs_tube_1', 5.5], ['hs_tube_2', 13], ['hs_muzzle', 20]]     // how far each comes out, 16 to a block
const HV_FAR = 20
const HV_HINGE = 1.24, HV_LOW = 0.1                              // the hinge, from the middle of the barrel
const HV_TILT = 27 * 0.0174533, HV_ROLL = 45 * 0.0174533, HV_SLIDE = 1.45
let hvDone = null, hvSaid = 0

function hvEase(t, a, b) {
  const s = Math.min(1, Math.max(0, (t - a) / (b - a)))
  return s * s * (3 - 2 * s)
}

// 0 the rifle, 1 the marksman's rifle
function hvForm(stack) {
  const open = String(HV_GUN.getIGunOrNull(stack).getFireMode(stack)) === 'SEMI'
  let age = HV_TIME
  Object.keys(global.EG_HUSHI.at).forEach(key => {
    const one = global.EG_HUSHI.at[key]
    if (key.startsWith('CLIENT') && one.who.getMainHandItem() === stack) age = Math.min(HV_TIME, Date.now() - one.when)
  })
  return open ? age / HV_TIME : 1 - age / HV_TIME
}

// side: 1 the right wing, -1 the left one, which is the same turned half round the barrel
function hvWing(part, t, side) {
  const wx = Math.sin(HV_ROLL) * side, wy = Math.cos(HV_ROLL) * side
  const turn = new HV_TURN().rotationAxis(HV_TILT * t, -wy, wx, 0).mul(new HV_TURN().rotationZ(-HV_ROLL * t))
  const ex = HV_HINGE * side, ey = side > 0 ? 0 : -2 * HV_LOW     // from the bone's pivot to the hinge
  const v = turn.transform(new HV_VEC(-ex, -ey, 0))
  const far = HV_SLIDE * Math.min(1, t * 2.2)
  part.additionalQuaternion = turn
  part.offsetX = (-ex - v.x() - wx * far) / 16
  part.offsetY = (-ey - v.y() - wy * far) / 16
  part.offsetZ = -v.z() / 16
}

function hvPlace(model) {
  const t = hvForm(model.getCurrentGunItem())
  const wings = hvEase(t, 0, 0.45), out = HV_FAR * hvEase(t, 0.25, 1)
  hvWing(model.getNode('hs_wing_r'), wings, 1)
  hvWing(model.getNode('hs_wing_l'), wings, -1)
  HV_BARREL.forEach(one => { model.getNode(one[0]).offsetZ = -Math.max(0, out - HV_FAR + one[1]) / 16 })
  hvCoil(model.getNode('fx_coil_a'), out / HV_FAR)
  model.getNode('fx_line_d').visible = wings < 0.3
}

function hvCoil(part, s) {
  part.visible = s > 0.05
  part.zScale = Math.max(0.05, s)
}

function hvHook(model) {
  model.setFunctionalRenderer('hs_hook', part => {
    try {
      hvPlace(model)
    } catch (e) {
      if (hvSaid++ < 5) console.error('[eg_hushi] place: ' + e)
    }
    return null
  })
}

// A reload of the packs makes new models.
function hvFind() {
  const got = HV_API.getGunDisplay(new HV_RL('egsf:hushi_display'), new HV_RL('egsf:hushi'))
  if (!got.isPresent()) return
  const model = got.get().getGunModel()
  if (!model || model === hvDone) return
  hvDone = model
  hvHook(model)
  const far = got.get().getLodModel()
  if (far) hvHook(far.getLeft())
}
ClientEvents.tick(event => {
  if (hvSaid > 4 || !event.player) return
  try {
    hvFind()
  } catch (e) {
    hvSaid++
    console.error('[eg_hushi] find: ' + e)
  }
})
