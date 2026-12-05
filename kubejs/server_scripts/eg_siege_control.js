// Expedition Guild: siege control for the Invasion Nexus
//
// RC feedback (2026-12-05): an invasion never ends on its own, keeps hitting
// the Nexus while everyone is away, and nobody far away knows a wave started.
// Decided 2026-12-06 (docs/design/10_EGSF_Siege_Control_And_Content_Gaps.md
// §5.3 B, §5.4, §5.5). Once a second this script looks at the active Nexus:
//
// - End conditions:
//   * The chapter boss is dead (Ch4 Dead King from eg_ch4_dead_king.js, Ch5
//     dragon from eg_dragon_finale.js): the invasion stops once the current
//     wave is cleared. Not at once, because rift flux is produced while the
//     waves run (Nexus#generateFlux every tick), and Ch4 守住 Nexus needs 8.
//   * The chapter's last wave is cleared: Ch4 wave 6, Ch5 wave 9. This also
//     keeps a Ch4 guild from reaching the dragon at wave 8.
//   * Unattended for too long (below): the guild retreats.
//   Rewards stay with the quests: the boss kill tasks and the 8 flux. Retreat
//   takes nothing away and gives nothing.
// - Unattended pause: no player within the Nexus spawn radius + SIEGE_MARGIN
//   for SIEGE_AWAY_SECONDS pauses the invasion; a player coming back resumes
//   it. Paused for SIEGE_RETREAT_SECONDS stops it as a retreat. Only pauses
//   started here are resumed here; an OP's /invasion pause is left alone.
//   Paused invaders are frozen (setNoAi) but can still be hurt; nobody is near
//   them while this pause runs, so that does not matter here.
// - Notices: every player online hears when a wave starts and when the Nexus
//   drops below half and a quarter health, in any dimension. Players away from
//   the Nexus also get a title and a bell, since the mod's own messages only
//   reach players near it.
//
// Chapter: Ch4 while a player near the Nexus does not have
// eg.chapter.4.first_defense (same test as eg_ch4_dead_king.js), else Ch5.
// Decided when the invasion is first seen running with a player online.
//
// Sources (invasion-4.6.0-1.20.1forge-neoforge.jar, javap):
// - com.invasion.nexus.WorldNexusStorage.of(ServerLevel).getNexus() returns
//   Optional<ControllableNexusAccess>, the level's active Nexus.
// - ControllableNexusAccess / NexusAccess: isActive, isPaused, togglePause,
//   stop(boolean), getCurrentWave, getMobsLeftInWave, getMobsToKillInWave,
//   getHealthPercent, getSpawnRadius, getOrigin.
// - /invasion stop calls stop(true) (InvasionCommand), which also kills the
//   wave's mobs; the Dead King and the dragon are not wave mobs and stay.
// - /invasion pause and continue both call togglePause, guarded by isPaused.
// - Nexus#tick returns before doInvasion while paused, so the wave timers
//   stop too; the chunks stay force-loaded (NexusChunkLoader.force runs first).
// First use of Java.loadClass and of a mod's Java API in this repo: confirm in
// latest.log that the "Siege control" lines appear during an invasion.

const SIEGE_STORAGE = Java.loadClass('com.invasion.nexus.WorldNexusStorage')

const SIEGE_CHECK_TICKS = 20
const SIEGE_CH4_STAGE = 'eg.chapter.4.first_defense'
const SIEGE_LAST_WAVE = { ch4: 6, ch5: 9 }
const SIEGE_BOSS = {
  ch4: { type: 'irons_spellbooks:dead_king', tag: 'eg_ch4_dead_king', name: '死者之王' },
  ch5: { type: 'iceandfire:fire_dragon', tag: 'eg_finale_dragon', name: '火龍' }
}
const SIEGE_MARGIN = 16             // blocks beyond the Nexus spawn radius that still count as "at the siege"
const SIEGE_AWAY_SECONDS = 30
const SIEGE_RETREAT_SECONDS = 10 * 60
const SIEGE_HEALTH_WARNINGS = [50, 25] // percent

// Saved in server.persistentData so a restart during an unattended pause does
// not leave the Nexus paused forever.
const SIEGE_KEY_PAUSED = 'egSiegeAutoPaused'
const SIEGE_KEY_PAUSED_SECONDS = 'egSiegePausedSeconds'

// Per running invasion; reset when no Nexus is active.
let siege = null
let siegeTicks = 0

function siegeNew() {
  return { chapter: null, wave: 0, awaySeconds: 0, bossDown: false, healthWarned: [] }
}

// Returns { nexus, level } for the first level with an active Nexus, or null.
function siegeFindNexus(server) {
  let found = null
  server.getAllLevels().forEach(level => {
    if (found) return
    const nexus = SIEGE_STORAGE.of(level).getNexus()
    if (nexus.isPresent() && nexus.get().isActive()) found = { nexus: nexus.get(), level: level }
  })
  return found
}

function siegeRange(nexus) {
  return nexus.getSpawnRadius() + SIEGE_MARGIN
}

// server.getPlayers() is a Java list: copy into a JS array before filter/some.
function siegeAllPlayers(server) {
  const players = []
  server.getPlayers().forEach(player => players.push(player))
  return players
}

function siegePlayersNear(server, found) {
  const origin = found.nexus.getOrigin()
  const range = siegeRange(found.nexus)
  const dimension = String(found.level.dimension)
  return siegeAllPlayers(server).filter(player =>
    player.isAlive() && !player.isSpectator() &&
    String(player.level.dimension) === dimension &&
    Math.abs(player.getX() - origin.x) <= range &&
    Math.abs(player.getY() - origin.y) <= range &&
    Math.abs(player.getZ() - origin.z) <= range)
}

// Players near the Nexus decide; if nobody is there (a restart mid-invasion),
// everyone online. With nobody online it stays undecided (null) and the end
// checks wait, so a Ch4 guild is never given the Ch5 wave limit by mistake.
function siegeChapter(server, near) {
  const players = near.length > 0 ? near : siegeAllPlayers(server)
  if (players.length === 0) return null
  return players.some(player => !player.stages.has(SIEGE_CH4_STAGE)) ? 'ch4' : 'ch5'
}

// Chat for everyone; a title and a bell for players away from the Nexus.
function siegeNotify(server, near, title, chat) {
  server.tell(chat)
  const nearNames = near.map(player => String(player.getProfile().getName()))
  siegeAllPlayers(server).forEach(player => {
    const name = String(player.getProfile().getName())
    if (nearNames.includes(name)) return
    server.runCommandSilent(`title ${name} title {"text":"${title}","color":"red"}`)
    server.runCommandSilent(`execute as ${name} at @s run playsound minecraft:block.bell.use master @s ~ ~ ~ 1 1`)
  })
}

function siegeWhere(nexus) {
  const origin = nexus.getOrigin()
  return `${origin.x} ${origin.y} ${origin.z}`
}

function siegeStop(server, found, chat, reason) {
  // stop() does not clear the pause flag; unpause first so the next invasion
  // does not start frozen.
  const wave = found.nexus.getCurrentWave()
  if (found.nexus.isPaused()) found.nexus.togglePause()
  found.nexus.stop(true)
  server.persistentData.putBoolean(SIEGE_KEY_PAUSED, false)
  server.persistentData.putInt(SIEGE_KEY_PAUSED_SECONDS, 0)
  server.tell(chat)
  console.info(`[Expedition Guild] Siege control: invasion stopped (${reason}) at wave ${wave}`)
  siege = null
}

// true once wave `wave` has been fought to the end.
function siegeWaveCleared(nexus, wave) {
  const current = nexus.getCurrentWave()
  if (current > wave) return true
  return current === wave && nexus.getMobsToKillInWave() > 0 && nexus.getMobsLeftInWave() === 0
}

// Returns true when the invasion was stopped.
function siegeCheckEnd(server, found) {
  const nexus = found.nexus
  const boss = SIEGE_BOSS[siege.chapter]
  if (siege.bossDown && siegeWaveCleared(nexus, siege.wave)) {
    siegeStop(server, found, `§a[公會公告] ${boss.name}倒下了，入侵軍撤退。Nexus 守住了！`, 'boss defeated')
    return true
  }
  const lastWave = SIEGE_LAST_WAVE[siege.chapter]
  if (siegeWaveCleared(nexus, lastWave)) {
    const bossNote = siege.bossDown ? '' : `不過${boss.name}還在附近，別鬆懈。`
    siegeStop(server, found, `§a[公會公告] 第 ${lastWave} 波守住了，入侵軍撤退。${bossNote}`, `wave ${lastWave} cleared`)
    return true
  }
  return false
}

// Returns true when the invasion was stopped.
function siegeCheckAttendance(server, found, near) {
  const nexus = found.nexus
  const data = server.persistentData
  const autoPaused = data.getBoolean(SIEGE_KEY_PAUSED)

  if (near.length > 0) {
    siege.awaySeconds = 0
    if (autoPaused) {
      if (nexus.isPaused()) nexus.togglePause()
      data.putBoolean(SIEGE_KEY_PAUSED, false)
      data.putInt(SIEGE_KEY_PAUSED_SECONDS, 0)
      server.tell('§e[公會公告] 有人回到 Nexus 了，入侵繼續。')
      console.info('[Expedition Guild] Siege control: resumed, a player is back')
    }
    return false
  }

  if (autoPaused) {
    const seconds = data.getInt(SIEGE_KEY_PAUSED_SECONDS) + 1
    data.putInt(SIEGE_KEY_PAUSED_SECONDS, seconds)
    if (seconds >= SIEGE_RETREAT_SECONDS) {
      siegeStop(server, found, '§6[公會公告] Nexus 太久沒人守，公會下令撤退。這場入侵結束了，拿到的裂隙通量照樣算數。', 'retreat')
      return true
    }
    return false
  }

  // An OP paused it by hand: not ours to resume or time out.
  if (nexus.isPaused()) return false

  siege.awaySeconds++
  if (siege.awaySeconds < SIEGE_AWAY_SECONDS) return false
  nexus.togglePause()
  data.putBoolean(SIEGE_KEY_PAUSED, true)
  data.putInt(SIEGE_KEY_PAUSED_SECONDS, 0)
  server.tell(`§e[公會公告] Nexus 附近沒有人，入侵先暫停。回到 Nexus（${siegeWhere(nexus)}）就會繼續；${SIEGE_RETREAT_SECONDS / 60} 分鐘沒人回來就算撤退。`)
  console.info('[Expedition Guild] Siege control: paused, nobody near the Nexus')
  return false
}

function siegeCheckNotices(server, found, near) {
  const nexus = found.nexus
  const wave = nexus.getCurrentWave()
  if (wave > siege.wave) {
    siege.wave = wave
    siegeNotify(server, near, `第 ${wave} 波來襲`, `§c[公會警報] 第 ${wave} 波入侵開始了！Nexus 在 ${siegeWhere(nexus)}。`)
  }
  const health = nexus.getHealthPercent()
  SIEGE_HEALTH_WARNINGS.forEach(limit => {
    if (health > limit || siege.healthWarned.includes(limit)) return
    siege.healthWarned.push(limit)
    siegeNotify(server, near, `Nexus 剩 ${health}%`, `§c[公會警報] Nexus 只剩 ${health}% 了！快回去守（${siegeWhere(nexus)}）。`)
  })
}

function siegeTick(server) {
  siegeTicks++
  if (siegeTicks < SIEGE_CHECK_TICKS) return
  siegeTicks = 0

  const found = siegeFindNexus(server)
  if (!found) {
    siege = null
    return
  }
  const near = siegePlayersNear(server, found)
  if (!siege) {
    siege = siegeNew()
    siege.wave = found.nexus.getCurrentWave()
    console.info(`[Expedition Guild] Siege control: invasion seen at wave ${siege.wave}`)
  }
  if (!siege.chapter) {
    siege.chapter = siegeChapter(server, near)
    if (siege.chapter) console.info(`[Expedition Guild] Siege control: ${siege.chapter}, last wave ${SIEGE_LAST_WAVE[siege.chapter]}`)
  }
  if (siegeCheckAttendance(server, found, near)) return
  if (found.nexus.isPaused()) return
  if (siege.chapter && siegeCheckEnd(server, found)) return
  siegeCheckNotices(server, found, near)
}

function siegeOnDeath(entity) {
  if (!siege || !siege.chapter) return
  const boss = SIEGE_BOSS[siege.chapter]
  if (String(entity.type) !== boss.type || !entity.getTags().contains(boss.tag)) return
  if (siege.bossDown) return
  siege.bossDown = true
  entity.getServer().tell(`§a[公會公告] ${boss.name}倒下了！撐完這一波，入侵就結束。`)
  console.info(`[Expedition Guild] Siege control: ${boss.type} defeated during wave ${siege.wave}`)
}

// Rhino pitfall (VERIFIED_FORMATS.md): logic in plain functions, the handlers
// only wrap the call.
ServerEvents.tick(event => {
  try {
    siegeTick(event.getServer())
  } catch (e) {
    siege = null
    console.error(`[Expedition Guild] Siege control error: ${e}`)
  }
})

EntityEvents.death(event => {
  try {
    siegeOnDeath(event.entity)
  } catch (e) {
    console.error(`[Expedition Guild] Siege control death check error: ${e}`)
  }
})
