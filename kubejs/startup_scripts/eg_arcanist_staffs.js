// Expedition Guild: the Arcanist's own staffs, after pictures by Rei and rena
// (docs/design/11 §14)
//
// Ch1 初光, Ch2 啟明, Ch3 星律, then three lines of one each a chapter:
//        fire           ice         lightning
//   Ch4  炎律           霜律        雷律
//   Ch5  焚天           凝天        裂天
//   Ch6  星殞           凜冬        月祈
// The names are the Project Maintainer's choice (2026-12-28).
//
// - 初光 is part of the starter kit (functions/class/grant/arcanist). It casts and
//   no more: 星痕, 引星 and 元素刃 begin with 啟明 (EG_STARMARK.first), so that the
//   second staff is a step up (Project Maintainer, 2026-12-28).
// - 焚天 (egsf:corona_judgment) and 凜冬 (egsf:ice_dragonsteel_staff) are the items
//   there were: eg_corona_staff.js and eg_frost_staff.js register them, only their
//   looks come from here. So staffs in old saves change with them.
// - 啟明 comes with the ration of Ch2, 星律 and the three of Ch4 from Rei
//   (class_issue.snbt), those of Ch5 and Ch6 from the old master
//   (server_scripts/eg_forge_orders.js), each for the one before it in its line.
//   Old saves: server_scripts/eg_arcanist_staff_swap.js.
//
// The numbers are those of what each stands beside: Ch2 to Ch4 the staffs of
// Iron's Spells (StaffTier GRAYBEARD, ARTIFICER, PYRIUM_STAFF, ICE_STAFF,
// LIGHTNING_ROD; 3.16.4, javap), Ch5 焚天, Ch6 凜冬, each with the school of its
// line. 月祈 is for support: lightning and holy share what the others have in one.
// Their skills: server_scripts/eg_ch6_staff_skills.js; 凜冬 has its frostwave.
//
// In a hand they are drawn by client_scripts/eg_arcanist_staff_model.js, because
// parts of them float. egsf:<name>_part only carries the models, one for each
// CustomModelData; nobody gets one.
//
// Models: scripts/art/build_{first_light,daystar,law,corona_new,winter}_staff(s).py --ship.
// Sources: everything as in eg_broken_staff_item.js.

const ARCANIST_LAW = ['staff', 'crystal', 'ring_a', 'ring_b', 'glass_crystal', 'light_gleam']
const ARCANIST_CORONA = ['staff', 'crystal', 'ring_a', 'glass_staff', 'glass_crystal', 'light_gleam']
const ARCANIST_WINTER = ['staff', 'crystal', 'halo', 'collar', 'shards', 'glass_staff', 'glass_crystal', 'glass_shards', 'light_gleam', 'light_orbit', 'light_ribbon']

// parts: in this order they are the CustomModelData, add new ones at the end.
// id: only where it is not egsf:<name>_staff. attributes: of irons_spellbooks.
// name: from one colour to another. Which chapter: WP_STAFF_CHAPTER in eg_weapon_penalty.js.
const ARCANIST_STAFFS = {
  first_light: { rarity: 'common', damage: 2, speed: -3, attributes: { spell_power: 0.05, mana_regen: 0.10 }, parts: ['staff', 'crystal', 'glass_crystal', 'light_gleam'] },
  daystar: { rarity: 'uncommon', damage: 2, speed: -3, attributes: { spell_power: 0.10, mana_regen: 0.25 }, parts: ['shaft', 'guard', 'crystal', 'ring_a', 'ring_b', 'glass_crystal', 'light_gleam'] },
  star_law: { rarity: 'uncommon', damage: 3, speed: -3, attributes: { spell_power: 0.10, cast_time_reduction: 0.10, cooldown_reduction: 0.10 }, parts: ARCANIST_LAW },
  fire_law: { rarity: 'rare', damage: 8, speed: -2.5, attributes: { fire_spell_power: 0.15, cast_time_reduction: 0.10, spell_power: 0.05 }, parts: ARCANIST_LAW },
  ice_law: { rarity: 'rare', damage: 4, speed: -3, attributes: { ice_spell_power: 0.15, mana_regen: 0.25, spell_power: 0.05 }, parts: ARCANIST_LAW.concat(['glass_staff']) },
  thunder_law: { rarity: 'rare', damage: 4, speed: -3, attributes: { lightning_spell_power: 0.15, cooldown_reduction: 0.10, spell_power: 0.05 }, parts: ARCANIST_LAW },
  corona_fire: { id: 'egsf:corona_judgment', parts: ARCANIST_CORONA.concat(['crescents']) },
  corona_ice: { rarity: 'epic', damage: 7, speed: -2.5, attributes: { spell_power: 0.12, ice_spell_power: 0.15, cast_time_reduction: 0.10, cooldown_reduction: 0.10 }, parts: ARCANIST_CORONA, name: ['凝天', [170, 240, 255], [64, 160, 240]] },
  corona_thunder: { rarity: 'epic', damage: 7, speed: -2.5, attributes: { spell_power: 0.12, lightning_spell_power: 0.15, cast_time_reduction: 0.10, cooldown_reduction: 0.10 }, parts: ARCANIST_CORONA.concat(['crescents']), name: ['裂天', [150, 214, 255], [156, 84, 255]] },
  winter: { id: 'egsf:ice_dragonsteel_staff', parts: ARCANIST_WINTER.concat(['glass_halo']) },
  starfall: { rarity: 'epic', damage: 8, speed: -2.5, attributes: { spell_power: 0.18, fire_spell_power: 0.20, cast_time_reduction: 0.12, cooldown_reduction: 0.12 }, parts: ARCANIST_WINTER.concat(['glass_halo']), name: ['霜冠秘典 · 星殞', [226, 190, 255], [150, 60, 240]] },
  moonprayer: { rarity: 'epic', damage: 8, speed: -2.5, attributes: { spell_power: 0.18, lightning_spell_power: 0.10, holy_spell_power: 0.10, cast_time_reduction: 0.12, cooldown_reduction: 0.12 }, parts: ARCANIST_WINTER, name: ['霜冠秘典 · 月祈', [255, 255, 255], [156, 186, 232]] },
  // Ch7: the three ways of Ch6 in one (Project Maintainer, 2027-01-02). No school of its own; which of the three lights
  // is in its ring follows the spells that are cast (server_scripts/eg_yuheng.js). All three at once is for Ch10.
  // Model, with the three rings of 璇璣: scripts/art/build_yuheng_staff.py.
  yuheng: { rarity: 'epic', damage: 9, speed: -2.5, attributes: { spell_power: 0.28, cast_time_reduction: 0.14, cooldown_reduction: 0.14 }, parts: ['staff', 'wing_r', 'wing_l', 'glow_violet', 'glow_ice', 'glow_silver', 'outer', 'middle', 'inner'], icons: ['violet', 'ice', 'silver'], name: ['玉衡', [255, 255, 255], [92, 225, 230]] }
}
global.EG_ARCANIST_STAFFS = ARCANIST_STAFFS

// Which of the three skills of Ch6 a staff has: 'starfall', 'winter', 'moonprayer', or null. 玉衡 keeps its own in EgLight.
const ARCANIST_LIGHTS = { 'egsf:starfall_staff': 'starfall', 'egsf:ice_dragonsteel_staff': 'winter', 'egsf:moonprayer_staff': 'moonprayer' }
global.EG_YUHENG = 'egsf:yuheng_staff'
const ARCANIST_TURNS = ['starfall', 'winter', 'moonprayer']
// What is in the tag of 玉衡 for a light: the light, and the number of its icon.
global.EG_YUHENG_TAG = light => 'EgLight:"' + light + '",CustomModelData:' + (ARCANIST_TURNS.indexOf(light) + 1)
global.EG_STAFF_LIGHT = stack => {
  const id = String(stack.getId())
  if (id !== global.EG_YUHENG) return ARCANIST_LIGHTS[id] || null
  return stack.nbt && stack.nbt.contains('EgLight') ? String(stack.nbt.getString('EgLight')) : 'starfall'
}
Object.keys(ARCANIST_STAFFS).forEach(name => { ARCANIST_STAFFS[name].id = ARCANIST_STAFFS[name].id || 'egsf:' + name + '_staff' })

// The item model of a staff: nothing in a hand, a flat icon everywhere else. Also
// for eg_corona_staff.js and eg_frost_staff.js.
global.EG_ARCANIST_STAFF_ITEM = name => {
  const icon = 'egsf:item/' + name + '_staff/icon'
  const nothing = { textures: { particle: icon }, elements: [] }
  return {
    loader: 'forge:separate_transforms',
    gui_light: 'front',
    textures: { particle: icon },
    base: { loader: 'forge:item_layers', gui_light: 'front', textures: { layer0: icon, particle: icon } },
    perspectives: {
      firstperson_righthand: nothing, firstperson_lefthand: nothing,
      thirdperson_righthand: nothing, thirdperson_lefthand: nothing
    },
    display: {
      ground: { translation: [0, 2, 0], scale: [0.7, 0.7, 0.7] },
      fixed: { rotation: [0, 180, 0], scale: [1, 1, 1] }
    },
    overrides: (ARCANIST_STAFFS[name].icons || []).map((icon2, i) => ({ predicate: { custom_model_data: i + 1 }, model: 'egsf:item/' + name + '_staff/icon_' + icon2 }))
  }
}

function arcanistName(name) {
  const letters = name[0].split('')
  return Text.of({ text: '', italic: false, extra: letters.map((letter, i) => {
    let c = name[1].map((from, k) => Math.round(from + (name[2][k] - from) * i / (letters.length - 1)))
    return { text: letter, color: c[0] * 65536 + c[1] * 256 + c[2] }
  }) })
}

function arcanistStaff(event, name, staff) {
  event.create('egsf:' + name + '_staff', 'irons_spells_js:staff')
    .modelJson(global.EG_ARCANIST_STAFF_ITEM(name))
    .unstackable()
    .rarity(staff.rarity)
    .setEnchantmentValue(staff.name ? 0 : 20)                  // the enchanting table takes the plain ones, as it took Iron's; not what is forged
    .setTier(tier => {
      tier.setDamage(staff.damage).setSpeed(staff.speed)
      Object.keys(staff.attributes).forEach(key => tier.addAttribute('irons_spellbooks:' + key, staff.attributes[key], 'multiply_base'))
      return tier
    })
}

function arcanistPart(event, name, staff) {
  event.create('egsf:' + name + '_part').unstackable().modelJson({
    parent: 'minecraft:item/generated',
    textures: { layer0: 'egsf:item/' + name + '_staff/icon' },
    overrides: staff.parts.map((part, i) => ({ predicate: { custom_model_data: i + 1 }, model: 'egsf:item/' + name + '_staff/' + part }))
  })
}

global.EG_STAFF_NAMES = global.EG_STAFF_NAMES || {}
Object.keys(ARCANIST_STAFFS).forEach(name => { if (ARCANIST_STAFFS[name].name) global.EG_STAFF_NAMES[ARCANIST_STAFFS[name].id] = arcanistName(ARCANIST_STAFFS[name].name) })

StartupEvents.registry('item', event => {
  Object.keys(ARCANIST_STAFFS).forEach(name => {
    if (ARCANIST_STAFFS[name].attributes) arcanistStaff(event, name, ARCANIST_STAFFS[name])
    arcanistPart(event, name, ARCANIST_STAFFS[name])
  })
})

if (Platform.isClientEnvironment()) {
  ForgeEvents.onEvent('net.minecraftforge.client.event.RenderHandEvent', event => { if (global.EG_ARCANIST_STAFF_HAND) global.EG_ARCANIST_STAFF_HAND(event) })
  ForgeEvents.onEvent('net.minecraftforge.client.event.RenderLivingEvent$Post', event => { if (global.EG_ARCANIST_STAFF_HELD) global.EG_ARCANIST_STAFF_HELD(event) })
  ForgeEvents.onEvent('net.minecraftforge.client.event.RenderLevelStageEvent', event => { if (global.EG_ARCANIST_STAFF_LAST) global.EG_ARCANIST_STAFF_LAST(event) })
}
