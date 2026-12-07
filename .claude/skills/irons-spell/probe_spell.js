// TEMP smoke probe: copy into the test server's kubejs/server_scripts/ only,
// never into the repo (see SKILL.md step 4). Casts an Iron's spell's effect
// straight through AbstractSpell.onCast as the player who types in chat:
//   probe <spell> <level>      e.g. probe heat_surge 6
//   probe pre <spell> <level>  runs checkPreCastConditions first (aim at a mob)
//   probe shield <n>           Twilight Forest temporary shields on yourself
// <spell> is an irons_spellbooks spell id without the namespace.
//
// Written 2026-12-08 for Elemental Surge; the three traps it hit are in
// VERIFIED_FORMATS.md: cancel() throws EventExit (keep it out of try), chat
// runs on a worker thread (scheduleInTicks back to the server thread), and
// getSpell is overloaded (call it by signature).
const ProbeSpells = Java.loadClass('io.redspace.ironsspellbooks.api.registry.SpellRegistry')
const ProbeMagic = Java.loadClass('io.redspace.ironsspellbooks.api.magic.MagicData')
const ProbeSource = Java.loadClass('io.redspace.ironsspellbooks.api.spells.CastSource')

function probeCast(player, id, lvl, pre) {
  const spell = ProbeSpells['getSpell(java.lang.String)'](`irons_spellbooks:${id}`)
  const level = player.level
  const magic = ProbeMagic.getPlayerMagicData(player)
  let ok = true
  if (pre) ok = spell.checkPreCastConditions(level, lvl, player, magic)
  spell.onCast(level, lvl, player, ProbeSource.COMMAND, magic)
  magic.resetAdditionalCastData()
  const msg = `[Probe] ${spell.getSpellId()} lv${lvl} type=${spell.getCastType()} pre=${pre ? ok : 'skipped'}`
  player.tell(msg)
  console.info(msg)
}

function probeRun(player, words) {
  if (words[1] === 'shield') {
    player.getServer().runCommand(`twilightforest shield ${player.getProfile().getName()} add ${words[2] || 1} true`)
    player.tell(`[Probe] shield +${words[2] || 1}`)
    return
  }
  if (words[1] === 'pre') probeCast(player, words[2], parseInt(words[3] || '1'), true)
  else probeCast(player, words[1], parseInt(words[2] || '1'), false)
}

PlayerEvents.chat(event => {
  const words = String(event.message).trim().split(/\s+/)
  if (words[0] !== 'probe') return
  const player = event.player
  player.getServer().scheduleInTicks(1, () => {
    try { probeRun(player, words) } catch (err) {
      console.error(`[Probe] ${err}`)
      player.tell(`[Probe] error: ${err}`)
    }
  })
  event.cancel()
})
