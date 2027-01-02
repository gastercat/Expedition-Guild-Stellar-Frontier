// Expedition Guild: 星紋 (star engravings), engraving a weapon and the effects
//
// The three rare ones have their effects in eg_rare_engravings.js.
// What they are, the shared tables and the items:
// kubejs/startup_scripts/eg_engravings.js. Every number to balance is in EN_FX.
//
// Engraving: sneak and right-click with the engraving in the main hand and the
// weapon in the off hand. The wrong class or the wrong weapon costs nothing.
// Engraving over another one destroys the old, so it needs a second click
// within EN_CONFIRM_MS.
//
// Effects (all Iron's Spells, cast for the player; one replaces the weapon's
// own effect):
// - bloodburn: a melee hit burns 10% of the holder's current health and casts
//   Blood Slash, every 3 s. The blade heals 15% of what it deals.
// - gravity: a melee hit casts Gravity Fissure, every 8 s. No damage. The
//   spell sends the rift flying forward, which dragged mobs 5 blocks away from
//   the blade (local probe, 2026-12-12), so enGravity holds it in place.
//   BlackHole pulls boss-tagged mobs at half strength, and knockback
//   resistance weakens it (BlackHole#handleGravity, javap).
// - hunter: hits on one target add up (huntCount); at the weapon's count a
//   Magic Arrow flies where the player looks, at most every 4 s.
// - frostfield: a hit bursts a Snowball on the target, every 8 s. The player's
//   own throw would fall short of a gunfight, so the Snowball entity is made
//   here and dropped on the target, with the spell's own radius and duration.
//   It only chills and leaves a frost field; a mob that stays in it long
//   enough is frozen solid (Iron's ice tomb, local probe 2026-12-12).
// - echo: a spellbook cast puts a Healing Circle under the caster, every 12 s.
// - triad: three different spells from the spellbook within 10 s set off the
//   staff's Frostwave with double damage (frostCast in eg_frost_staff.js,
//   confirmed in game 2026-12-10), at most every 8 s. Not Shockwave: that one
//   charges every creeper it does not kill (ShockwaveSpell, javap).
//
// Which hits count: melee needs the player as both actual and immediate
// source, guns need tacz:bullet, the bow an arrow, so the spells' own hits
// never trigger another one (eg_thunder_guns.js). Effects run one tick later.
//
// Sources (irons_spellbooks-1.20.1-3.16.4, javap): BloodSlashSpell INSTANT,
// power 10 + 1 per level; GravityFissureSpell LONG, radius 3.5, BlackHole with
// damage 0; MagicArrowSpell LONG, power 10 + 2 per level; HealingCircleSpell
// LONG, takes its place from TargetEntityCastData, radius 5, 10 s;
// SnowballSpell getRadius / getDuration, Snowball(Level, LivingEntity),
// setExplosionRadius, setDamage (= the field's duration), shoot(Vec3).
// onCast with CastSource.COMMAND: eg_elemental_surge.js. ISSEvents.spellOnCast
// and the SPELLBOOK rule: eg_frost_staff.js. ItemEvents.rightClicked:
// eg_vanguard_war_cry.js. First use: the five spells other than Frostwave,
// getOrCreateTag().putString on a held weapon, setHealth. Confirm in game.

const EN_FX = {
  bloodburn: { spell: 'irons_spellbooks:blood_slash', level: 5, cooldownMs: 3000, healthCost: 0.10 },
  gravity: { spell: 'irons_spellbooks:gravity_fissure', level: 5, cooldownMs: 8000 },
  hunter: { spell: 'irons_spellbooks:magic_arrow', level: 10, cooldownMs: 4000, hits: { assault: 10, marksman: 4, mg: 18, dual: 25, bow: 2 } },
  frostfield: { spell: 'irons_spellbooks:snowball', level: 5, cooldownMs: 8000 },
  echo: { spell: 'irons_spellbooks:healing_circle', level: 5, cooldownMs: 12000 },
  triad: { spells: 3, windowMs: 10000, cooldownMs: 8000, multiplier: 2 }
}
const EN_CONFIRM_MS = 5000
const EN_HUNT_MEMORY_MS = 5000
const EN_SPELL_PASS_MS = 3000   // long enough for a projectile to land
const EN_RIFT = 'irons_spellbooks:black_hole'
// Which hunter count a gun uses. The counts follow damage, not shots: about 180
// for the automatic guns (18 x 10, 10 x 18, 7 x 25), so a faster gun does not
// hunt faster. Every gun in EN_WEAPONS.gun needs a line here.
const EN_GUN_KINDS = {
  'egsf:thunder_assault': 'assault', 'egsf:thunder_marksman': 'marksman', 'egsf:hushi': 'assault',
  'egsf:mg3': 'mg', 'egsf:dual_mac10': 'dual'
}
const EN_HIT_GUN = /GunId:"([^"]+)"/
const EN_ARROWS = ['minecraft:arrow', 'minecraft:spectral_arrow', 'celestisynth:rainfall_arrow']
const EN_SPELLS = Java.loadClass('io.redspace.ironsspellbooks.api.registry.SpellRegistry')
const EN_MAGIC = Java.loadClass('io.redspace.ironsspellbooks.api.magic.MagicData')
const EN_SOURCE = Java.loadClass('io.redspace.ironsspellbooks.api.spells.CastSource')
const EN_TARGET = Java.loadClass('io.redspace.ironsspellbooks.capabilities.magic.TargetEntityCastData')
const EN_SNOWBALL = Java.loadClass('io.redspace.ironsspellbooks.entity.spells.snowball.Snowball')
const EN_VEC3 = Java.loadClass('net.minecraft.world.phys.Vec3')

const enLast = {}       // player uuid + key -> Date.now() of the last effect
const enHunts = {}      // player uuid -> { target, count, at }
const enSongs = {}      // player uuid -> [{ spell, at }]
const enConfirms = {}   // player uuid -> { text, at }
// True while a script deals damage in the player's name that is no melee hit
// (the blasts of 落日, eg_vanguard_forms_shoot.js).
let enMuted = false

function enSpell(id) {
  return EN_SPELLS['getSpell(java.lang.String)'](id)
}

function enCoolingDown(uuid, key) {
  const last = enLast[uuid + key]
  return !!last && Date.now() - last < EN_FX[key].cooldownMs
}

// target: the entity the spell is aimed at, or null for "where I look".
function enCast(player, key, target) {
  const fx = EN_FX[key]
  const magic = EN_MAGIC.getPlayerMagicData(player)
  global.EG_ENGRAVING.allowSpell(player, fx.spell, EN_SPELL_PASS_MS)
  if (target) magic.setAdditionalCastData(new EN_TARGET(target))
  try {
    enSpell(fx.spell).onCast(player.level, fx.level, player, EN_SOURCE.COMMAND, magic)
  } finally {
    if (target) magic.resetAdditionalCastData()
  }
}

function enBloodburn(player) {
  player.setHealth(player.getHealth() * (1 - EN_FX.bloodburn.healthCost))
  enCast(player, 'bloodburn', null)
}

function enGravity(player) {
  enCast(player, 'gravity', null)
  const uuid = String(player.getStringUuid())
  player.level.getEntitiesWithin(player.getBoundingBox().inflate(8)).forEach(rift => {
    if (String(rift.getType()) !== EN_RIFT) return
    const owner = rift.getOwner()
    if (owner && String(owner.getStringUuid()) === uuid) rift.setDeltaMovement(new EN_VEC3(0, 0, 0))
  })
}

function enFrostfield(player, x, y, z) {
  const fx = EN_FX.frostfield
  const spell = enSpell(fx.spell)
  const ball = new EN_SNOWBALL(player.level, player)
  ball.setPos(new EN_VEC3(x, y, z))
  ball.setExplosionRadius(spell.getRadius(fx.level, player))
  ball.setDamage(spell.getDuration(fx.level, player))
  ball['shoot(net.minecraft.world.phys.Vec3)'](new EN_VEC3(0, -1, 0))
  player.level.addFreshEntity(ball)
}

// The new count of hits for 追獵 after a hit: another target halves it, so one
// stray shot in a crowd does not waste the hunt, and a pause longer than
// EN_HUNT_MEMORY_MS ends it (Project Maintainer, 2026-12-12).
// hunt: the last hit { target, count, at }, or undefined on the first one.
// targetId: uuid of the mob hit now. now: Date.now().
function huntCount(hunt, targetId, now) {
  if (!hunt || now - hunt.at > EN_HUNT_MEMORY_MS) return 1
  if (hunt.target !== targetId) return Math.floor(hunt.count / 2) + 1
  return hunt.count + 1
}

// weapon: a key of EN_FX.hunter.hits. Returns true when the hunt is full.
function enHuntFull(uuid, targetId, weapon) {
  const now = Date.now()
  // Capped, so hits made during the cooldown do not carry over to a new target.
  const count = Math.min(huntCount(enHunts[uuid], targetId, now), EN_FX.hunter.hits[weapon])
  enHunts[uuid] = { target: targetId, count: count, at: now }
  if (count < EN_FX.hunter.hits[weapon] || enCoolingDown(uuid, 'hunter')) return false
  enHunts[uuid].count = 0
  return true
}

// Runs an effect one tick after the hit or cast that set it off.
function enLater(player, key, action) {
  enLast[String(player.getStringUuid()) + key] = Date.now()
  player.getServer().scheduleInTicks(1, () => {
    try {
      if (player.isAlive()) action()
    } catch (e) {
      console.error(`[Expedition Guild] engraving ${key} failed: ${e}`)
    }
  })
}

// The engraved weapon behind a hit: { key, weapon } or null.
function enHitWith(player, projectile) {
  if (enMuted) return null
  const hand = player.getMainHandItem()
  if (String(projectile.getStringUuid()) === String(player.getStringUuid())) {
    return { key: global.EG_ENGRAVING.of(hand), weapon: 'melee' }
  }
  const kind = String(projectile.getType())
  if (kind === 'tacz:bullet') {
    const gun = EN_HIT_GUN.exec(String(hand.nbt))
    const gunKind = gun && EN_GUN_KINDS[gun[1]]
    return gunKind ? { key: global.EG_ENGRAVING.of(hand), weapon: gunKind } : null
  }
  if (EN_ARROWS.indexOf(kind) < 0) return null
  return { key: global.EG_ENGRAVING.of(hand) || global.EG_ENGRAVING.of(player.getOffHandItem()), weapon: 'bow' }
}

function enOnHurt(event) {
  const source = event.getSource()
  const player = source.getActual()
  const projectile = source.getImmediate()
  if (!player || !projectile || !player.isPlayer()) return
  const target = event.getEntity()
  const uuid = String(player.getStringUuid())
  const targetId = String(target.getStringUuid())
  if (targetId === uuid || target.isPlayer()) return
  const hit = enHitWith(player, projectile)
  if (!hit || !hit.key) return
  // The rare ones: eg_rare_engravings.js.
  if (global.EG_ENGRAVING.list[hit.key].rare) return
  const cls = global.EG_ENGRAVING.list[hit.key].cls
  if (!player.stages.has('eg.class.' + cls)) return
  // A blade engraving answers to melee hits only, a gun's to shots only.
  if ((cls === 'vanguard') !== (hit.weapon === 'melee')) return
  if (hit.key === 'hunter') {
    if (enHuntFull(uuid, targetId, hit.weapon)) enLater(player, 'hunter', () => enCast(player, 'hunter', null))
    return
  }
  if (enCoolingDown(uuid, hit.key)) return
  if (hit.key === 'bloodburn') enLater(player, 'bloodburn', () => enBloodburn(player))
  if (hit.key === 'gravity') enLater(player, 'gravity', () => enGravity(player))
  if (hit.key === 'frostfield') {
    enFrostfieldAt(player, target.x, target.y + target.getBbHeight() + 0.5, target.z)
  }
}

// The place is fixed at the hit, so it works even if the shot killed the mob.
function enFrostfieldAt(player, x, y, z) {
  enLater(player, 'frostfield', () => enFrostfield(player, x, y, z))
}

// Adds a cast to the player's song; true when it holds enough different spells.
function enSongFull(uuid, spellId) {
  const now = Date.now()
  const song = (enSongs[uuid] || []).filter(note => now - note.at < EN_FX.triad.windowMs && note.spell !== spellId)
  song.push({ spell: spellId, at: now })
  enSongs[uuid] = song
  if (song.length < EN_FX.triad.spells || enCoolingDown(uuid, 'triad')) return false
  enSongs[uuid] = []
  return true
}

function enOnCast(event) {
  const player = event.getEntity()
  if (!player || !player.isPlayer()) return
  if (String(event.getCastSource()) !== 'SPELLBOOK') return
  const key = global.EG_ENGRAVING.of(player.getMainHandItem())
  if (key !== 'echo' && key !== 'triad') return
  if (!player.stages.has('eg.class.arcanist')) return
  const uuid = String(player.getStringUuid())
  if (key === 'triad') {
    if (enSongFull(uuid, String(event.getSpellId()))) enLater(player, 'triad', () => frostCast(player, EN_FX.triad.multiplier))
    return
  }
  if (!enCoolingDown(uuid, 'echo')) enLater(player, 'echo', () => enCast(player, 'echo', player))
}

// Returns what to tell the player. Takes the engraving only on success.
function enEngrave(player, item, key) {
  const engraving = global.EG_ENGRAVING.list[key]
  // the slot itself: Better Combat hides two-handed weapons from getOffHandItem
  const weapon = player.getInventory().getItem(40)
  const formChapter = global.EG_ENGRAVING.formChapter(weapon)
  if (!player.stages.has('eg.class.' + engraving.cls)) {
    return `[鍛造部] 這是${engraving.who}的星紋，你刻不了。拿去交易所問問，總有人要。`
  }
  if (global.EG_ENGRAVING.weaponClass(weapon) !== engraving.cls) {
    if (formChapter > 0 && engraving.cls === 'vanguard') return '[鍛造部] 這把變形神兵還吃不住星紋，強化到第 6 章再拿來。星紋先還你。'
    return `[鍛造部] 副手要拿${engraving.who}的${global.EG_ENGRAVING.fits(engraving.cls)}，其他的刻不進去。星紋先還你。`
  }
  const old = global.EG_ENGRAVING.of(weapon)
  if (old === key) return '[鍛造部] 這把已經刻了一樣的星紋，再刻一次也不會比較亮。'
  const uuid = String(player.getStringUuid())
  const confirm = enConfirms[uuid]
  const wanted = old + '>' + key
  if (old && !(confirm && confirm.text === wanted && Date.now() - confirm.at < EN_CONFIRM_MS)) {
    enConfirms[uuid] = { text: wanted, at: Date.now() }
    return `[鍛造部] 刻上去，原本的「${global.EG_ENGRAVING.list[old].name}」就沒了。確定的話，5 秒內再按一次。`
  }
  delete enConfirms[uuid]
  weapon.getOrCreateTag().putString('EgEngraving', key)
  item.shrink(1)
  player.getInventory().setChanged()
  if (formChapter > 0) return `[鍛造部] 「${engraving.name}」刻好了，怎麼變形都不會掉，技能也照常。只有落日射出去的箭不會觸發。`
  return `[鍛造部] 「${engraving.name}」刻好了。武器原本的特效退場，換它上班。`
}

function enOnUse(event, key) {
  const player = event.getEntity()
  if (String(event.getHand()) !== 'MAIN_HAND' || !player.isShiftKeyDown()) return
  player.tell(Text.gold(enEngrave(player, event.getItem(), key)))
}

function enHoldsEngraving(player) {
  return String(player.getMainHandItem().id).indexOf('egsf:engraving_') === 0
}

Object.keys(global.EG_ENGRAVING.list).forEach(key => {
  ItemEvents.rightClicked('egsf:engraving_' + key, event => {
    try {
      enOnUse(event, key)
    } catch (e) {
      console.error(`[Expedition Guild] engraving a weapon failed: ${e}`)
    }
  })
})

EntityEvents.hurt(event => {
  try {
    enOnHurt(event)
  } catch (e) {
    console.error(`[Expedition Guild] engravings (hit) failed: ${e}`)
  }
})

// Right-clicking with the engraving also uses the staff in the off hand, which
// would cast the selected spell (CastingItem#use). No casting while the main
// hand holds an engraving.
ISSEvents.spellPreCast(event => {
  if (enHoldsEngraving(event.getEntity())) event.cancel()
})

ISSEvents.spellOnCast(event => {
  try {
    enOnCast(event)
  } catch (e) {
    console.error(`[Expedition Guild] engravings (cast) failed: ${e}`)
  }
})
