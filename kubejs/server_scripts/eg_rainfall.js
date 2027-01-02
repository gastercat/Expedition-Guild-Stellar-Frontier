// Expedition Guild: 謐靜星落 (celestisynth:rainfall_serenity), the Gunner's bow of Ch7 after the Harbinger
//
// docs/design/12 §3. 雷弦 becomes it at an altar of the Stellar Rites (eg_stellar_rites_list.js). The bow, its falling
// stars, its turret (thrown on the ground) and its five seconds unseen are Celestisynth's, all of them kept (Project
// Maintainer, 2027-01-02: limit what it deals instead). What it deals is the guild's:
// - By itself it is weak: a full draw with Power IV did 9 to 12, 7 a second, where 雷弦 does 48.6. RF_TIMES brings a
//   full draw to about 80.
// - RF_RATE is the most one monster takes from one Gunner's bow in a second, arrows, stars and turret together, a fifth
//   more than 雷弦. Kept like water in a bucket: RF_HOLDS at most, and RF_RATE runs in every second. What is not in it
//   is not dealt.
// - A turret that was shot down drops the bow worn out, and worn out it stands up no more. Ours does not wear and so cannot
//   be mended either: the wear is taken off where it falls.
// - Its blast and its stars hit whatever is near, so players, villagers, maids and owned animals are let off.
//
// Sources: RainfallSerenityItem, RainfallArrow, SkillCastRainfallRain, RainfallTurret (celestisynth 1.3.4, javap);
// LivingHurtEvent comes from startup_scripts/eg_rainfall.js. Measured on the local server 2027-01-02.

const RF_KINDS = /^celestisynth:.*rainfall/
const RF_TIMES = 8
const RF_RATE = 58
const RF_HOLDS = 90
const RF_SPARED = ['minecraft:villager', 'minecraft:wandering_trader', 'touhou_little_maid:maid', 'minecraft:armor_stand']
const rfWater = {}                       // '<who> <monster>' -> { left, at }

function rfFrom(entity) { return !!entity && RF_KINDS.test(String(entity.getType())) }

// Whose bow it is: the turret answers for its owner.
function rfWho(source) {
  const by = source.getActual()
  if (!by) return ''
  if (by.isPlayer()) return String(by.getStringUuid())
  const owner = rfFrom(by) && by.getOwner ? by.getOwner() : null
  return owner ? String(owner.getStringUuid()) : String(by.getStringUuid())
}

function rfSpares(hit) {
  return hit.isPlayer() || RF_SPARED.indexOf(String(hit.getType())) >= 0 || /Tame:1b|Owner:\[I;/.test(String(hit.getNbt()))
}

function rfDraw(key, wanted) {
  const now = Date.now()
  const had = rfWater[key]
  const left = had ? Math.min(RF_HOLDS, had.left + (now - had.at) / 1000 * RF_RATE) : RF_HOLDS
  const out = Math.min(left, wanted)
  rfWater[key] = { left: left - out, at: now }
  return out
}

global.EG_RAINFALL_HURT = function (event) {
  const source = event.getSource()
  if (!rfFrom(source.getImmediate()) && !rfFrom(source.getActual())) return
  const hit = event.getEntity()
  if (rfSpares(hit)) return event.setCanceled(true)
  const out = rfDraw(rfWho(source) + ' ' + hit.getId(), event.getAmount() * RF_TIMES)
  if (out < 0.5) event.setCanceled(true)
  else event.setAmount(out)
}

EntityEvents.spawned('minecraft:item', event => {
  const stack = event.entity.getItem()
  if (String(stack.id) === 'celestisynth:rainfall_serenity' && stack.nbt && stack.nbt.getBoolean('Unbreakable')) stack.nbt.remove('Damage')
})

// Buckets that are full again need not be remembered.
ServerEvents.tick(event => {
  if (event.server.getTickCount() % 1200 !== 0) return
  Object.keys(rfWater).forEach(key => { if (Date.now() - rfWater[key].at > 10000) delete rfWater[key] })
})
