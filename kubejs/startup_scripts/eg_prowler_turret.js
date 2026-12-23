// Expedition Guild: the Arcanist's 徘徊者砲台 (egsf:prowler_turret), Ch6 boss weapon
//
// docs/design/11_EGSF_Guild_Arsenal.md §6. Put on the ground it shoots a small
// laser at whatever comes near. An Arcanist's spells nearby load it, one lamp
// each; with all eight lit it lets go eight homing missiles.
// The rules are in server_scripts/eg_prowler_turret.js, what is seen in
// client_scripts/eg_prowler_turret.js.
//
// The turret is no entity: the server keeps it in memory and tells the clients,
// which draw it, like 墜星 (eg_falling_star.js). So nothing is left standing when
// its owner logs out or the server stops, and nothing can push or steal it.
//
// Numbers: a first guess, to be tuned after the Project Maintainer has played it. About a quarter of what an
// Arcanist does in Ch6 (43 damage a second, EG_FORM_STEPS): 5 a second from the
// laser and 64 for eight spells.
// Models: scripts/art/build_prowler_turret.py. CustomModelData 1 to 4 are its
// parts, only the drawing script asks for them.

const TURRET_NAME = '獸鳴哨衛 · 齊鳴'
const TURRET_FROM = [217, 162, 74]          // #D9A24A
const TURRET_TO = [166, 107, 255]           // #A66BFF

global.EG_TURRET = {
  id: 'egsf:prowler_turret',
  parts: ['base', 'head', 'lamp', 'missile'],
  headY: 1.171875,      // blocks from the ground to where the head turns, see the art script
  lampStep: 0.09375,    // blocks between two lamps
  muzzle: [0, 0.48, -0.5],   // from there to the end of the barrel, facing north
  lasts: 1200,          // ticks
  restTicks: 100,       // before it can be put somewhere else
  range: 16,            // of the laser
  far: 24,              // of the missiles
  every: 20,            // ticks between two shots
  laser: 5,             // damage, times spell power
  load: 12,             // blocks: a spell cast within loads it
  loadMs: 1000,         // at most one lamp in this time for each caster
  lamps: 8,
  missile: 8,           // damage, times spell power
  flight: 16,           // ticks until the first arrives
  apart: 2,
  leash: 48             // blocks its owner can go away
}

function turretName() {
  const letters = TURRET_NAME.split('')
  return Text.of({ text: '', italic: false, extra: letters.map((letter, i) => {
    let c = TURRET_FROM.map((from, k) => Math.round(from + (TURRET_TO[k] - from) * i / (letters.length - 1)))
    return { text: letter, color: c[0] * 65536 + c[1] * 256 + c[2] }
  }) })
}

StartupEvents.registry('item', event => {
  event.create(global.EG_TURRET.id).unstackable().rarity('epic')
    .formattedDisplayName(turretName())
    .tooltip(Text.of({ text: '對著地面按右鍵放下，自己會射附近的怪。', color: 'aqua' }))
    .tooltip(Text.of({ text: '在旁邊施法就是裝彈，八格全亮時齊射飛彈。', color: 'aqua' }))
    .tooltip(Text.of({ text: '蹲下按右鍵收回。一個人一座。', color: 'aqua' }))
    .modelJson({
      parent: 'egsf:item/prowler_turret_model',
      overrides: global.EG_TURRET.parts.map((part, i) => ({ predicate: { custom_model_data: i + 1 }, model: `egsf:item/prowler_turret_${part}_model` }))
    })
})

if (Platform.isClientEnvironment()) {
  ForgeEvents.onEvent('net.minecraftforge.client.event.RenderLevelStageEvent', event => {
    if (global.EG_TURRET_DRAW) global.EG_TURRET_DRAW(event)
  })
}
