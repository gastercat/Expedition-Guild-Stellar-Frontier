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
  idleMs: 30000         // without a spell for this long they go out, one by one
}

function lanternName() {
  const letters = LANTERN_NAME.split('')
  return Text.of({ text: '', italic: false, extra: letters.map((letter, i) => {
    let c = LANTERN_FROM.map((from, k) => Math.round(from + (LANTERN_TO[k] - from) * i / (letters.length - 1)))
    return { text: letter, color: c[0] * 65536 + c[1] * 256 + c[2] }
  }) })
}

global.EG_STAFF_NAMES = global.EG_STAFF_NAMES || {}
global.EG_STAFF_NAMES[global.EG_LANTERN.id] = lanternName()

StartupEvents.registry('item', event => {
  event.create(global.EG_LANTERN.id, 'irons_spells_js:staff')
    .parentModel('egsf:item/soul_lantern_model')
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
