// Expedition Guild: 曜星龍魂鎧甲, the Ch6 armor set for every class
//
// Project Maintainer, 2026-12-13: Ch6 hands out one set for all three classes
// instead of three, and it must not be a straight trade for the Ch5 sets. So
// no Ch5 armor is taken back; each piece needs something from one of the four
// Ch6 bosses (functions/forge/ch6_dragon_soul_<slot>.mcfunction).
//
// Numbers (approved 2026-12-13): 24 armor and 12 toughness in all
// (data/egsf/armor_data/dragon_soul.json; the Ch5 sets have 18-24 and 0-10).
// All four pieces: damage taken x0.85, the same as the Ch5 LesRaisins Defender
// set, plus a bonus for the registered class
// (server_scripts/eg_dragon_soul_armor.js). Both need Ch5 finished, like the
// rest of the Ch6 gear (eg_weapon_penalty.js also cuts the armor before that).
//
// How: LesRaisins Armor's LrArmorItem is an ArmorItem that draws a GeckoLib
// model, so the guild can have horns and flames without a mod of its own.
// - new LrArmorItem(String suit, ArmorItem.Type, Item.Properties, Supplier
//   effect): the suit name picks the client files, always in the lrarmor
//   namespace: geo/item/armor/<suit>.geo.json and
//   textures/item/armor/<suit>.png (BedrockArmorRenderer). No effect: the
//   suit handler skips a null supplier.
// - The numbers come from data/<ns>/armor_data/<name>.json and go to the items
//   <ns>:<name>_<slot> (ArmorDataManager#apply), also over the network.
// - Model, texture and icons: scripts/art/build_dragon_soul_armor.py.
// Sources: lrarmor-1.20.1-0.1.4.4 (javap), RegistryEventJS#createCustom
// (kubejs-forge-2001.6.5, javap). Registration and numbers checked on the
// dedicated server, 2026-12-13. The model in game: not seen yet.
// LivingDamageEvent: after armor, as LesRaisins' own SuitHandler does it.
// Names are prefixed with ds2 because startup scripts share one scope.

const DS2_ITEM = Java.loadClass('me.xjqsh.lesraisinsarmor.item.LrArmorItem')
const DS2_TYPE = Java.loadClass('net.minecraft.world.item.ArmorItem$Type')
const DS2_PROPERTIES = Java.loadClass('net.minecraft.world.item.Item$Properties')
const DS2_SLOTS = { helmet: 'HELMET', chestplate: 'CHESTPLATE', leggings: 'LEGGINGS', boots: 'BOOTS' }
const DS2_PREFIX = 'egsf:dragon_soul_'
const DS2_DAMAGE_TAKEN = 0.85
const DS2_FINISHED = 5   // the chapter that must be finished

function ds2IsPiece(stack) {
  return String(stack.getId()).indexOf(DS2_PREFIX) === 0
}

// Wearing all four pieces, in the real armor slots, with Ch5 finished.
function ds2Active(player) {
  return ds2IsPiece(player.getHeadArmorItem()) && ds2IsPiece(player.getChestArmorItem()) &&
    ds2IsPiece(player.getLegsArmorItem()) && ds2IsPiece(player.getFeetArmorItem()) &&
    global.EG_GEAR.finishedChapter(player) >= DS2_FINISHED
}

global.EG_DRAGON_SOUL = { active: ds2Active, prefix: DS2_PREFIX, slots: Object.keys(DS2_SLOTS) }

function ds2Register(event, slot) {
  event.createCustom(DS2_PREFIX + slot, () => new DS2_ITEM('dragon_soul', DS2_TYPE[DS2_SLOTS[slot]], new DS2_PROPERTIES(), null))
}

StartupEvents.registry('item', event => {
  Object.keys(DS2_SLOTS).forEach(slot => ds2Register(event, slot))
})

ItemEvents.modification(event => {
  Object.keys(DS2_SLOTS).forEach(slot => event.modify(DS2_PREFIX + slot, item => { item.rarity = 'epic' }))
})

let ds2ErrorLogged = false
function ds2OnDamage(event) {
  const player = event.getEntity()
  if (!player.isPlayer() || !ds2Active(player)) return
  event.setAmount(event.getAmount() * DS2_DAMAGE_TAKEN)
}

ForgeEvents.onEvent('net.minecraftforge.event.entity.living.LivingDamageEvent', event => {
  try {
    ds2OnDamage(event)
  } catch (e) {
    if (!ds2ErrorLogged) {
      ds2ErrorLogged = true
      console.error(`[eg_dragon_soul_armor] ${e}`)
    }
  }
})
