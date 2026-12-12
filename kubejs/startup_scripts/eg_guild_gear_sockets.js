// Expedition Guild: gem sockets on guild gear follow the gear's chapter
//
// Project Maintainer 2026-12-11: guild gear (every entry of global.EG_GEAR,
// kubejs/startup_scripts/eg_weapon_penalty.js) may hold Apotheosis gems, but
// the socket count is set by the guild, not by the player:
//   Ch1-4 0, Ch5-8 1, Ch9-10 2, Ch11 3 (3 is the Sigil of Socketing cap,
//   data/apotheosis/recipes/add_sockets.json "max_sockets").
// Guns (Modern Ragnarok, 2026-12-11): every TaCZ gun is one item,
// tacz:modern_kinetic_gun, told apart by its GunId tag. Its chapter comes from
// global.EG_GEAR.guns (WP_GUN_CHAPTER); a gun outside that table gets 0. The
// tag is read with a regex on the SNBT string, like eg_thunder_guns.js, since
// CompoundTag methods are not remapped here.
// Players never add sockets themselves; eg_guild_gear_affix_lock.js keeps the
// sigil and the augmenting table away from guild gear. Reforging is allowed
// and writes its own socket count, which this event overrides.
//
// How: SocketHelper.getSockets(stack) reads affix_data.sockets and then posts
// GetItemSocketsEvent on the Forge bus; whatever the handler sets is what
// socketing, the tooltip and the gem bonuses see. So the count is never
// written to NBT and gear handed out before this script still gets it.
// Sources (Apotheosis-1.20.1-7.4.8, javap): SocketHelper#getSockets,
// dev.shadowsoffire.apotheosis.adventure.event.GetItemSocketsEvent
// #getStack/#getSockets/#setSockets. ForgeEvents.onEvent: eg_sniffer_lightning.js.
// First use of this event: confirm in game. Changes need a game restart.

// [first chapter, sockets], highest first. Chapters past the last row keep
// its count; anything below Ch5 (or no chapter) gets none.
const GS_SOCKET_STEPS = [[11, 3], [9, 2], [5, 1]]

// The socket count for guild gear handed out in `chapter`.
function egSocketCap(chapter) {
  if (typeof chapter !== 'number') return 0
  for (let i = 0; i < GS_SOCKET_STEPS.length; i++) {
    if (chapter >= GS_SOCKET_STEPS[i][0]) return GS_SOCKET_STEPS[i][1]
  }
  return 0
}

const GS_GUN_ITEM = 'tacz:modern_kinetic_gun'
const GS_GUN_ID = /GunId:"([^"]+)"/

// The chapter of a TaCZ gun from the gun ladder, or undefined.
function gsGunChapter(stack) {
  const match = GS_GUN_ID.exec(String(stack.nbt))
  return match ? global.EG_GEAR.guns[match[1]] : undefined
}

// Item ids that can be guild gear, to skip everything else cheaply:
// getSockets runs for every equipped item whenever attributes are rebuilt.
let gsGearIds = null
function gsIsCandidate(id) {
  const gear = global.EG_GEAR
  if (!gsGearIds) {
    if (!gear) return false
    gsGearIds = {}
    Object.keys(gear.items).forEach(k => { gsGearIds[k] = true })
    Object.keys(gear.nbtItems || {}).forEach(k => { gsGearIds[gear.nbtItems[k].item] = true })
  }
  return gsGearIds[id] === true
}

// Shared with eg_guild_gear_affix_lock.js (messages) and the tooltip.
global.EG_GEAR_SOCKETS = { cap: egSocketCap }

// A plain function, not inline in the arrow: a const inside the arrow's try
// block threw "redeclaration of var stack" on the second call (2026-12-11).
function gsOnGetSockets(event) {
  const stack = event.getStack()
  const id = String(stack.getId())
  if (id === GS_GUN_ITEM) {
    event.setSockets(egSocketCap(gsGunChapter(stack)))
    return
  }
  if (!gsIsCandidate(id)) return
  const g = global.EG_GEAR.gearOf(stack)
  if (!g) return
  event.setSockets(egSocketCap(g.chapter))
}

ForgeEvents.onEvent('dev.shadowsoffire.apotheosis.adventure.event.GetItemSocketsEvent', event => {
  try {
    gsOnGetSockets(event)
  } catch (e) {
    console.error(`[Expedition Guild] Guild gear sockets error: ${e}`)
  }
})

// Iron's Spells gems stay off guns (Project Maintainer 2026-12-11).
// Modern Ragnarok's EnderSurgeGemCompatMixin adds every gun category to any
// gem class keyed "anything". Iron's Spells 3.16.4 keys 12 of its 13 gems
// "anything" (all but spell_resist) while listing only the four armor slots,
// so spell power, cooldown, cast time, mana and summon damage gems became
// socketable into guns: useless to a Gunner, and a gem lost once socketed
// (smoke test 2026-12-11, blood gem in an SVD; probe: blood/fire types gained
// the four apotheosis_modern_ragnarok:* gun categories, spell_resist did not).
// SocketingRecipe#matches posts ItemSocketingEvent.CanSocket: ALLOW skips the
// category check, DENY refuses, DEFAULT falls back to GemInstance#canApplyTo
// (Apotheosis-1.20.1-7.4.8, javap). The gem's id is its "gem" tag.
const GS_EVENT_RESULT = Java.loadClass('net.minecraftforge.eventbus.api.Event$Result')
const GS_GEM_ID = /gem:"([^"]+)"/

function gsOnCanSocket(event) {
  if (String(event.getInputStack().getId()) !== GS_GUN_ITEM) return
  const m = GS_GEM_ID.exec(String(event.getInputGem().nbt))
  if (m && m[1].indexOf('irons_spellbooks:') === 0) event.setResult(GS_EVENT_RESULT.DENY)
}

ForgeEvents.onEvent('dev.shadowsoffire.apotheosis.adventure.event.ItemSocketingEvent$CanSocket', event => {
  try {
    gsOnCanSocket(event)
  } catch (e) {
    console.error(`[Expedition Guild] Guild gear socketing check error: ${e}`)
  }
})
