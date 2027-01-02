// Expedition Guild: 星痕 and 引星, the Arcanist's class mechanic
//
// Magic lays stars: a spell that hurts a monster leaves a star on it, up to
// five. Sorcery spends them: with a guild staff in the main hand and the
// crosshair on a monster, holding the attack button draws a thread to it. The
// thread eats a star a second, hurts, and brings mana back; the last star of a
// full five bursts and heals. Without stars it only trickles, so holding the
// button all the time is the worst way to play.
//
// The other way to spend them is 元素刃 (server_scripts/eg_star_mark_blade.js):
// hold the key of the class skill, and the staff becomes a blade that burns half of
// all mana for two wide cuts. The thread is for far away and gives mana back,
// the blade is for close by and takes it.
//
// Rules: server_scripts/eg_star_mark.js. Button and looks:
// client_scripts/eg_star_mark.js. This file has the numbers and the Forge
// events, which exist in startup scripts only. Changes need a game restart.
//
// Sources: SpellDamageEvent getSpellDamageSource / getEntity (Iron's Spells
// 3.16.4, eg_weapon_penalty.js); InputEvent$MouseButton$Pre (cancelable,
// eg_vanguard_forms_wheel.js) getButton / getAction, forge 47.4.10. Cancelled
// before the key mapping hears of it, so neither mining nor Better Combat
// starts a swing.

global.EG_STARMARK = {
  first: 2,            // the chapter of the first staff that can do any of this: 啟明, not yet 初光
  max: 5,
  gapMs: 700,          // at most one star on a monster in this time, so lasting spells do not fill it at once
  lastsMs: 12000,      // without a new star or a thread
  range: 48,           // a dragon in the air circles 30 to 50 blocks away
  sightMs: 1000,       // out of sight for longer than this: the thread snaps
  heardMs: 1500,       // no word from the client for this long: the button is up
  every: 10,           // ticks between two hits; a star lasts two of them
  // a second of thread with a star, by the chapter of the staff, times spell power. 玉衡 (7) no more than Ch6: it has more
  // spell power, and the star cores (eg_star_codex.js)
  damage: { 2: 8, 3: 13, 4: 18, 5: 24, 6: 30, 7: 30, 11: 60 },
  trickle: 0.15,       // of that without a star
  burst: 2,            // seconds of thread in the burst
  mana: 14,            // a second with a star
  manaTrickle: 3,
  heal: 4,             // health points, by the burst
  castSpeed: 0.9,      // Iron's walks at 0.2 + this while casting: 1.1
  // the skills of 星殞 and 月祈 (server_scripts/eg_ch6_staff_skills.js); the
  // frostwave of 凜冬 to compare: about 11 to all around, and it slows
  staffs: {
    meteor: 16,        // times spell power, on the one it falls on
    splash: 0.5,       // of that, around it
    reach: 4,          // blocks
    fall: 12,          // ticks
    silver: 80,        // ticks the silver star waits
    relay: 10,         // to the monster, when it is taken
    heal: 2            // to who takes it
  },
  // 元素刃. Ticks unless it says otherwise; damage in seconds of thread, as burst.
  blade: {
    mana: 0.5,         // of the most the player can have, burnt bit by bit
    charge: 26,        // until it is full
    least: 8,          // a shorter press still waits this long
    keep: 60,          // it can be held full for this long, then it falls by itself
    cuts: [2, 15],     // after letting go
    over: 24,          // the staff is back
    bloom: 26,         // from the second cut until the star bursts
    rest: 100,         // from then until the next one
    reach: 10,         // blocks
    cut: 2,            // to everything in reach, each cut
    boom: 3.5,         // the burst, on the one that was marked
    star: 1.2,         // more for each star it ate
    splash: 0.4,       // of the burst, around it
    splashReach: 4.5
  }
}

// The chapter of the guild staff in this stack, or 0 if it is none or too early a one.
global.EG_STARMARK.staff = stack => {
  const gear = global.EG_GEAR.gearOf(stack)
  return gear && gear.cls === 'arcanist' && !gear.armor && gear.chapter >= global.EG_STARMARK.first ? gear.chapter : 0
}

let smLogged = false

function smTry(run) {
  try {
    run()
  } catch (e) {
    if (!smLogged) console.error('[eg_star_mark] ' + e)
    smLogged = true
  }
}

function smOnSpell(event) {
  if (!global.EG_STARMARK_HIT) return
  const player = event.getSpellDamageSource().getPlayer()
  if (!player || !player.getServer()) return      // also posted on the client, see eg_weapon_penalty.js
  global.EG_STARMARK_HIT(player, event.getEntity())
}

ForgeEvents.onEvent('io.redspace.ironsspellbooks.api.events.SpellDamageEvent', event => smTry(() => smOnSpell(event)))

if (Platform.isClientEnvironment()) {
  ForgeEvents.onEvent('net.minecraftforge.client.event.RenderLevelStageEvent', event => {
    if (global.EG_STARMARK_DRAW) global.EG_STARMARK_DRAW(event)
    if (global.EG_BLADE_DRAW) global.EG_BLADE_DRAW(event)
    if (global.EG_CH6_DRAW) global.EG_CH6_DRAW(event)
  })

  // the staff is the blade now
  ForgeEvents.onEvent('net.minecraftforge.client.event.RenderHandEvent', event => {
    if (global.EG_BLADE_HIDES) event.setCanceled(true)
  })

  ForgeEvents.onEvent('net.minecraftforge.client.event.ViewportEvent$ComputeCameraAngles', event => {
    if (global.EG_BLADE_CAMERA) global.EG_BLADE_CAMERA(event)
  })

  ForgeEvents.onEvent('net.minecraftforge.client.event.InputEvent$MouseButton$Pre', event => {
    if (global.EG_STARMARK_BUTTON && global.EG_STARMARK_BUTTON(event.getButton(), event.getAction())) event.setCanceled(true)
  })
}
