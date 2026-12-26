// Expedition Guild: the Arcanist's last staff, 蒼穹聖扉 · 緘默之翼 (egsf:broken_staff)
//
// The name is the Project Maintainer's (2026-12-26): 蒼穹聖扉 is the crown, 緘默之翼
// the staff that was broken off under it.
//
// docs/design/11 §13. The quest that hands it out waits for Ch10; until then only
//   /function egsf:creative/broken_staff
// What it does: server_scripts/eg_broken_staff.js.
//
// - Item type irons_spells_js:staff, as eg_frost_staff.js: right-click casts the
//   selected spell, sneaking and right-clicking opens the gate.
// - In a hand its own model is empty: client_scripts/eg_broken_staff_model.js
//   draws the parts there, because they move. Everywhere else it is a flat icon.
// - egsf:broken_staff_part only carries the models, one for each
//   CustomModelData; nobody gets one.
// The numbers stand in until Ch7-10 are balanced (凜冬: +18%, +12%, +12%).
//
// Models: scripts/art/build_broken_staff.py --ship, after a concept by Rei.
// Sources: forge:separate_transforms and forge:item_layers (forge 47.4.10,
// SeparateTransformsModel, ItemLayerModel); RenderHandEvent and
// RenderLivingEvent$Post (javap). First use of these four in this repo.

const BSI_NAME = '蒼穹聖扉 · 緘默之翼'
const BSI_FROM = [255, 206, 104]     // the gold of the crown
const BSI_TO = [104, 240, 200]       // the glass of the wings

// In this order they are the CustomModelData: add new ones at the end.
const BSM_PARTS = [
  'staff', 'wing_r', 'wing_l', 'crown', 'piece', 'shrine', 'motes',
  'tower_big_r', 'tower_big_l', 'tower_small_r', 'tower_small_l',
  'tower_big_r_out', 'tower_big_l_out', 'tower_small_r_out', 'tower_small_l_out',
  'glass_staff', 'glass_wing_r', 'glass_wing_l', 'glass_crown', 'glass_shrine',
  'glass_tower_big_r', 'glass_tower_big_l', 'glass_tower_small_r', 'glass_tower_small_l',
  'light_back', 'light_signs', 'light_paths', 'light_tray', 'light_tray_in', 'light_foot', 'light_ribbon',
  'light_draw_0', 'light_draw_1', 'light_draw_2', 'light_draw_3', 'light_draw_4', 'light_draw_5',
  'light_draw_6', 'light_draw_7', 'light_draw_8', 'light_draw_9', 'light_draw_10', 'light_draw_11',
  'light_seal', 'light_flare', 'light_pillar',
  'vane_up', 'vane_low', 'prong', 'gyro', 'gyro_big', 'glass_gyro', 'glass_gyro_big', 'light_pulse'
]
global.EG_BROKEN_STAFF_PARTS = BSM_PARTS

function bsiName() {
  const letters = BSI_NAME.split('')
  return Text.of({ text: '', italic: false, extra: letters.map((letter, i) => {
    let c = BSI_FROM.map((from, k) => Math.round(from + (BSI_TO[k] - from) * i / (letters.length - 1)))
    return { text: letter, color: c[0] * 65536 + c[1] * 256 + c[2] }
  }) })
}

global.EG_STAFF_NAMES = global.EG_STAFF_NAMES || {}
global.EG_STAFF_NAMES['egsf:broken_staff'] = bsiName()

const BSI_NOTHING = { textures: { particle: 'egsf:item/broken_staff/icon' }, elements: [] }

StartupEvents.registry('item', event => {
  event.create('egsf:broken_staff', 'irons_spells_js:staff')
    .modelJson({
      loader: 'forge:separate_transforms',
      gui_light: 'front',
      textures: { particle: 'egsf:item/broken_staff/icon' },
      base: { loader: 'forge:item_layers', gui_light: 'front', textures: { layer0: 'egsf:item/broken_staff/icon', particle: 'egsf:item/broken_staff/icon' } },
      perspectives: {
        firstperson_righthand: BSI_NOTHING, firstperson_lefthand: BSI_NOTHING,
        thirdperson_righthand: BSI_NOTHING, thirdperson_lefthand: BSI_NOTHING
      },
      display: {
        ground: { translation: [0, 2, 0], scale: [0.7, 0.7, 0.7] },
        fixed: { rotation: [0, 180, 0], scale: [1, 1, 1] }
      }
    })
    .unstackable()
    .rarity('epic')
    .tooltip(Text.of({ text: '蹲下按右鍵：打開一扇門。', color: 'aqua' }))
    .tooltip(Text.of({ text: '門關上的那一下，才是攻擊。', color: 'aqua' }))
    .setEnchantmentValue(0)
    .setTier(tier => tier
      .setDamage(9)
      .setSpeed(-2.5)
      .addAttribute('irons_spellbooks:spell_power', 0.30, 'multiply_base')
      .addAttribute('irons_spellbooks:cast_time_reduction', 0.15, 'multiply_base')
      .addAttribute('irons_spellbooks:cooldown_reduction', 0.15, 'multiply_base'))

  event.create('egsf:broken_staff_part').unstackable().modelJson({
    parent: 'minecraft:item/generated',
    textures: { layer0: 'egsf:item/broken_staff/icon' },
    overrides: BSM_PARTS.map((part, i) => ({ predicate: { custom_model_data: i + 1 }, model: 'egsf:item/broken_staff/' + part }))
  })
})

if (Platform.isClientEnvironment()) {
  ForgeEvents.onEvent('net.minecraftforge.client.event.RenderHandEvent', event => { if (global.EG_BROKEN_STAFF_HAND) global.EG_BROKEN_STAFF_HAND(event) })
  ForgeEvents.onEvent('net.minecraftforge.client.event.RenderLivingEvent$Post', event => { if (global.EG_BROKEN_STAFF_HELD) global.EG_BROKEN_STAFF_HELD(event) })
  ForgeEvents.onEvent('net.minecraftforge.client.event.RenderLevelStageEvent', event => { if (global.EG_BROKEN_STAFF_FLOAT) global.EG_BROKEN_STAFF_FLOAT(event) })
}
