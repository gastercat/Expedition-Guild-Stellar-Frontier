// Expedition Guild: the Arcanist's 守靈燈 (egsf:soul_lantern), Ch5 boss weapon
//
// docs/design/11_EGSF_Guild_Arsenal.md §6. Each spell lights a soul in it; the
// souls circle its holder and throw themselves before whoever nearby is hit.
// All rules and numbers: global.EG_LANTERN below and
// server_scripts/eg_soul_lantern.js; what is seen: client_scripts/eg_soul_lantern.js.
//
// Item type irons_spells_js:staff, as eg_frost_staff.js: right-click casts the
// selected spell, so the lantern can be played with the one hand. Sneaking and
// right-clicking lets the souls go.
// Weaker than 焚天 (spell power +12%, fire +15%, 10% / 10%): it is a side weapon.
//
// The cat (Project Maintainer, 2026-12-24) is an easter egg: the night watch had
// one, and it did not come home either. Who finds out how (server script) can
// change the lantern into it with sneak + F, as the Vanguard changes forms. EgCat
// in the NBT; same numbers, another attack. Its head is on springs: the model
// goes by the property egsf:night_cat, which the client script answers, so the
// stack itself does not change and the hand does not twitch. Models:
// scripts/art/build_cat_lantern.py.
// ItemEvents.modelProperties: as in eg_vanguard_forms_model.js.
//
// The hurt hook is here because ForgeEvents exist in startup scripts only.
// LivingDamageEvent is after armor, so what a soul takes is what the player
// would really have lost. getEntity, getSource, getAmount, setAmount: forge
// 47.4.10, javap.

const LANTERN_NAME = '長夜守燈 · 歸魂'
const LANTERN_FROM = [63, 120, 201]        // #3F78C9
const LANTERN_TO = [242, 251, 255]         // #F2FBFF
let lanternLogged = false

global.EG_LANTERN = {
  id: 'egsf:soul_lantern',
  souls: 6,
  lightMs: 1500,        // at most one new soul in this time, however fast the spells
  guard: 5,             // damage a soul takes
  least: 1.5,           // hits smaller than this are not worth one
  waitMs: 600,          // between two souls for the same player: not all six for one fire
  range: 12,            // blocks round the holder
  damage: 6,            // of a released soul, times spell power
  reach: 20,
  flight: 8,            // ticks until the first arrives
  apart: 3,             // ticks between two
  idleMs: 30000,        // without a spell for this long they go out, one by one
  // ---- the cat
  stage: 'eg.egg.night_cat',
  oddOne: 30,           // one soul in so many has ears
  switchMs: 1000,
  catTicks: 140,        // it is gone after this, hungry or not
  catStep: 0.1,         // blocks a tick: about 14 in all
  catEats: 0.15,        // so much of that while it has something to bite
  catReach: 1.1,        // blocks round it
  biteEvery: 10,        // ticks
  bites: 10             // it eats what the six souls would have dealt, in no fewer than this
}

function lanternName(name) {
  const letters = name.split('')
  return Text.of({ text: '', italic: false, extra: letters.map((letter, i) => {
    let c = LANTERN_FROM.map((from, k) => Math.round(from + (LANTERN_TO[k] - from) * i / (letters.length - 1)))
    return { text: letter, color: c[0] * 65536 + c[1] * 256 + c[2] }
  }) })
}

global.EG_STAFF_NAMES = global.EG_STAFF_NAMES || {}
const LANTERN_NAMES = [lanternName(LANTERN_NAME), lanternName('長夜守燈 · 喵魂')]
global.EG_STAFF_NAMES[global.EG_LANTERN.id] = stack => LANTERN_NAMES[stack.nbt && stack.nbt.getBoolean('EgCat') ? 1 : 0]

StartupEvents.registry('item', event => {
  event.create(global.EG_LANTERN.id, 'irons_spells_js:staff')
    .modelJson({
      parent: 'egsf:item/soul_lantern_model',
      overrides: [['', 0.2], ['_half', 0.5], ['_up', 0.8]].map(state => ({ predicate: { 'egsf:night_cat': state[1] }, model: `egsf:item/soul_lantern_cat${state[0]}_model` }))
    })
    .unstackable()
    .rarity('epic')
    .tooltip(Text.of({ text: '施法點亮一縷魂，最多六縷。', color: 'aqua' }))
    .tooltip(Text.of({ text: '附近的隊友挨打時，魂會飛去擋一下。', color: 'aqua' }))
    .tooltip(Text.of({ text: '蹲下按右鍵：把魂全部放出去。', color: 'aqua' }))
    .setEnchantmentValue(0)
    .setTier(tier => tier
      .setDamage(5)
      .setSpeed(-2.4)
      .addAttribute('irons_spellbooks:spell_power', 0.08, 'multiply_base')
      .addAttribute('irons_spellbooks:cooldown_reduction', 0.10, 'multiply_base'))
})

// 0: the lantern. For the cat 0.3 with its head down, up to 1 with it up.
ItemEvents.modelProperties(event => {
  event.register(global.EG_LANTERN.id, 'egsf:night_cat', (stack, level, entity, seed) => {
    if (!stack.nbt || !stack.nbt.getBoolean('EgCat')) return 0
    return 0.3 + 0.7 * (entity && global.EG_LANTERN_POP ? global.EG_LANTERN_POP(entity.getId()) : 0)
  })
})

// Sneak + F, as in eg_vanguard_forms_key.js.
ForgeEvents.onEvent('net.minecraftforge.event.entity.living.LivingSwapItemsEvent$Hands', event => {
  try {
    if (global.EG_LANTERN_SWITCH && global.EG_LANTERN_SWITCH(event.getEntity())) event.setCanceled(true)
  } catch (e) {
    if (!lanternLogged) console.error('[eg_soul_lantern] ' + e)
    lanternLogged = true
  }
})

ForgeEvents.onEvent('net.minecraftforge.event.entity.living.LivingDamageEvent', event => {
  if (!global.EG_LANTERN_GUARD || !event.getEntity().isPlayer()) return
  try {
    global.EG_LANTERN_GUARD(event)
  } catch (e) {
    if (!lanternLogged) console.error('[eg_soul_lantern] ' + e)
    lanternLogged = true
  }
})

if (Platform.isClientEnvironment()) {
  ForgeEvents.onEvent('net.minecraftforge.client.event.RenderLevelStageEvent', event => {
    if (global.EG_LANTERN_DRAW) global.EG_LANTERN_DRAW(event)
  })
}
