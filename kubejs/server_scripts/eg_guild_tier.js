// Expedition Guild: Guild Tier shown in front of the player's name
//
// Decided 2026-12-06 (Project Maintainer): seven ranks F-S. Since 2027-01-02 every letter
// from E to A is two chapters: the letter, then the letter with a star. Before, a letter came with a
// major boss, and C alone had two stars. The rank is the player's own highest finished
// chapter, so it shows as [E★ · 餘燼] on the name tag, the tab list and in
// chat. Display only: monster scaling stays per chapter in
// eg_difficulty_tiers.js.
//
// How: one vanilla scoreboard team per rank (gtTeamName), with a
// coloured prefix. A player is moved to the team of their rank on login and
// whenever a stage changes. Nothing else in the pack uses vanilla teams
// (checked 2026-12-06: no `team add/join` in kubejs/ or config/; FTB Teams
// keeps its own data).
//
// Sources:
// - /team add|modify|join: vanilla 1.20.1. prefix takes a JSON text
//   component (hex colours and bold allowed). The team "color" option is not
//   set, so the player name keeps its default colour.
// - ServerEvents.loaded (bindings/event/ServerEvents LOADED,
//   kubejs-forge-2001.6.5), GameStageEvents.stageAdded / stageRemoved,
//   PlayerEvents.loggedIn, server.scheduleInTicks, runCommandSilent: as in
//   eg_classes.js.
// - Chapter stages: eg_stages.js (eg.chapter.0-11).

const GT_CHAPTER_STAGES = [
  'eg.chapter.0.handbook',
  'eg.chapter.1.class_training',
  'eg.chapter.2.boss_prep',
  'eg.chapter.3.first_hunt',
  'eg.chapter.4.first_defense',
  'eg.chapter.5.calamity_foreshadowing',
  'eg.chapter.6.mid_gear',
  'eg.chapter.7.astral_prep',
  'eg.chapter.8.outpost_rating',
  'eg.chapter.9.hybridization',
  'eg.chapter.10.endgame_calamity',
  'eg.chapter.11.postgame'
]

// One entry per finished chapter (index = chapter number).
const GT_RANKS = [
  { letter: 'F', stars: 0 }, // joined the guild (also after Ch0)
  { letter: 'E', stars: 0 }, // Ch1
  { letter: 'E', stars: 1 }, // Ch2
  { letter: 'D', stars: 0 }, // Ch3 Naga
  { letter: 'D', stars: 1 }, // Ch4
  { letter: 'C', stars: 0 }, // Ch5 dragon
  { letter: 'C', stars: 1 }, // Ch6
  { letter: 'B', stars: 0 }, // Ch7 Harbinger
  { letter: 'B', stars: 1 }, // Ch8
  { letter: 'A', stars: 0 }, // Ch9
  { letter: 'A', stars: 1 }, // Ch10
  { letter: 'S', stars: 0 }  // Ch11
]

const GT_TITLES = {
  F: '微塵', E: '餘燼', D: '弦月', C: '曜星', B: '輝日', A: '超新星', S: '奇點'
}

// Colours chosen by the Project Maintainer (2026-12-06), written as
// MiniMessage, e.g. <dark_gray>[<#E06D3B>E<#FFD700>★<#E06D3B> · 餘燼<dark_gray>].
// Vanilla text components take hex colours and bold, so no mod is needed: a
// gradient is a precomputed colour per character.
// - main: colour of the letter and title; star: colour of the stars.
// - gradient: colour stops across "A · 超新星" (replaces main/star), bold.
const GT_BRACKET_COLOR = 'dark_gray'
const GT_STYLES = {
  F: { main: '#A0A5B1', star: '#FFD700' },
  E: { main: '#E06D3B', star: '#FFD700' },
  D: { main: '#5CE1E6', star: '#FFD700' },
  C: { main: '#FFD166', star: '#FFFFFF' },
  B: { main: '#FF4D6D', star: '#FFD700' },
  A: { gradient: ['#C77DFF', '#FF70A6'], bold: true },
  S: { gradient: ['#7B2CBF', '#00F5D4', '#FFE66D'], bold: true }
}

// Team names sort the tab list: vanilla orders players by team name, so the
// highest rank gets the lowest number (S = egsf_rank_00 ... F = egsf_rank_11).
const GT_TEAM_PREFIX = 'egsf_rank_'
const GT_SOUND_RANGE = 16 // blocks around the promoted player that hear the sound
let gtTeamsReady = false

function gtTeamName(rankIndex) {
  const order = GT_RANKS.length - 1 - rankIndex
  return GT_TEAM_PREFIX + (order < 10 ? '0' : '') + order
}

// Rank index of the team the player is in now, or -1 (no rank team yet).
// Entity#getTeam / PlayerTeam#getName: vanilla (Mojang names).
function gtCurrentRank(player) {
  const team = player.getTeam()
  if (!team) return -1
  const name = String(team.getName())
  if (name.indexOf(GT_TEAM_PREFIX) !== 0) return -1
  return GT_RANKS.length - 1 - parseInt(name.substring(GT_TEAM_PREFIX.length), 10)
}

function gtStars(rank) {
  let stars = ''
  for (let i = 0; i < rank.stars; i++) stars += '★'
  return stars
}

function gtHex(hex) {
  return [1, 3, 5].map(i => parseInt(hex.substring(i, i + 2), 16))
}

// Colour at position t (0..1) along the stops, as #RRGGBB.
function gtGradientAt(stops, t) {
  const span = stops.length - 1
  const seg = Math.min(Math.floor(t * span), span - 1)
  const local = t * span - seg
  const from = gtHex(stops[seg])
  const to = gtHex(stops[seg + 1])
  let out = '#'
  for (let c = 0; c < 3; c++) {
    let v = Math.round(from[c] + (to[c] - from[c]) * local)
    out += (v < 16 ? '0' : '') + v.toString(16).toUpperCase()
  }
  return out
}

// Text component for "[E★ · 餘燼] ". Parts go in "extra" of an empty root so
// no part inherits another part's colour.
function gtPrefixComponent(rank) {
  const style = GT_STYLES[rank.letter]
  const label = `${rank.letter}${gtStars(rank)} · ${GT_TITLES[rank.letter]}`
  const parts = [{ text: '[', color: GT_BRACKET_COLOR }]
  // declared at function level: a block-level const used in the forEach
  // closure throws "redeclaration" on the second call in Rhino
  const chars = label.split('') // every character here is in the BMP
  if (style.gradient) {
    chars.forEach((ch, i) => {
      let t = chars.length > 1 ? i / (chars.length - 1) : 0
      parts.push({ text: ch, color: gtGradientAt(style.gradient, t), bold: !!style.bold })
    })
  } else {
    parts.push({ text: rank.letter, color: style.main })
    if (rank.stars > 0) parts.push({ text: gtStars(rank), color: style.star })
    parts.push({ text: ` · ${GT_TITLES[rank.letter]}`, color: style.main })
  }
  parts.push({ text: '] ', color: GT_BRACKET_COLOR })
  return { text: '', extra: parts }
}

function gtSetupTeams(server) {
  GT_RANKS.forEach((rank, i) => {
    let team = gtTeamName(i)
    let prefix = JSON.stringify(gtPrefixComponent(rank))
    // add fails harmlessly when the team already exists (saved with the world)
    server.runCommandSilent(`team add ${team}`)
    server.runCommandSilent(`team modify ${team} prefix ${prefix}`)
  })
  gtTeamsReady = true
  console.info(`[Expedition Guild] Guild tier: ${GT_RANKS.length} teams ready`)
}

// Highest finished chapter. A new player starts at F (index 0) on first
// login (Project Maintainer, 2026-12-06), so finishing Ch0 keeps F.
function gtPlayerRank(player) {
  let rank = 0
  GT_CHAPTER_STAGES.forEach((stage, i) => {
    if (player.stages.has(stage)) rank = i
  })
  return rank
}

// Sound for a promotion, heard by everyone within GT_SOUND_RANGE blocks.
// Returns a sound event id. Chosen by the Project Maintainer (2026-12-06):
// - new letter: Terramity's ascension sound (subtitle "Ascension Success",
//   terramity sounds.json "ascendedtop")
// - new star: the Invasion Nexus chime (invmod sounds.json "block.nexus.chime")
// Both mods are installed on every client. A renamed or removed id fails
// silently (no sound, no error), so keep the ids only here.
function gtPromotionSound(oldRank, newRank) {
  const letterChanged = GT_RANKS[oldRank].letter !== GT_RANKS[newRank].letter
  return letterChanged ? 'terramity:ascendedtop' : 'invmod:block.nexus.chime'
}

// Server-wide message and a local sound when a player's rank goes up.
function gtAnnounce(player, oldRank, newRank) {
  const server = player.getServer()
  const name = player.getName().getString()
  const badge = gtPrefixComponent(GT_RANKS[newRank])
  const message = { text: '', extra: [
    { text: '[公會公告] ', color: 'gold' },
    { text: name, color: 'white' },
    { text: ' 晉升為 ', color: 'gray' },
    badge
  ] }
  server.runCommandSilent(`tellraw @a ${JSON.stringify(message)}`)
  const sound = gtPromotionSound(oldRank, newRank)
  server.runCommandSilent(`execute at ${name} run playsound ${sound} player @a[distance=..${GT_SOUND_RANGE}] ~ ~ ~ 1 1`)
}

// Move the player to the team of their rank. announce: only for stage
// changes, so logging in never broadcasts.
function gtSync(player, announce) {
  const server = player.getServer()
  if (!gtTeamsReady) gtSetupTeams(server)
  const name = player.getName().getString()
  const oldRank = gtCurrentRank(player)
  const rank = gtPlayerRank(player)
  if (oldRank === rank) return
  server.runCommandSilent(`team join ${gtTeamName(rank)} ${name}`)
  if (announce && oldRank >= 0 && rank > oldRank) gtAnnounce(player, oldRank, rank)
}

// Rhino pitfall (VERIFIED_FORMATS.md): logic in plain functions, handlers only
// wrap the call.
ServerEvents.loaded(event => {
  try {
    gtSetupTeams(event.server)
  } catch (e) {
    console.error(`[Expedition Guild] Guild tier setup error: ${e}`)
  }
})

PlayerEvents.loggedIn(event => {
  try {
    gtSync(event.player, false)
  } catch (e) {
    console.error(`[Expedition Guild] Guild tier error: ${e}`)
  }
})

// Only chapter stages change the rank; run next tick so the stage is stored.
function gtOnStageChange(event) {
  if (!GT_CHAPTER_STAGES.includes(event.stage)) return
  const player = event.player
  player.getServer().scheduleInTicks(1, () => gtSync(player, true))
}

GameStageEvents.stageAdded(event => {
  try {
    gtOnStageChange(event)
  } catch (e) {
    console.error(`[Expedition Guild] Guild tier error: ${e}`)
  }
})

GameStageEvents.stageRemoved(event => {
  try {
    gtOnStageChange(event)
  } catch (e) {
    console.error(`[Expedition Guild] Guild tier error: ${e}`)
  }
})
