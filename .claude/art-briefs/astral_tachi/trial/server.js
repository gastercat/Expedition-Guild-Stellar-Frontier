// Trial: Epic Fight sleeps until the tachi is in hand, so Better Combat, TaCZ and the spells keep their own moves.
const TF_CAP = Java.loadClass('yesman.epicfight.world.capabilities.EpicFightCapabilities'), TF_SLOTS = Java.loadClass('yesman.epicfight.skill.SkillSlots'), TF_SKILLS = Java.loadClass('yesman.epicfight.gameasset.EpicFightSkills')
let tfRules = false
function tfMode(p) {
  const q = TF_CAP.getServerPlayerPatch(p); if (!q) return
  const want = global.EG_TACHI_EF(p.getMainHandItem()); if (want) { tgListen(p, q); tgWatch(p, q) }
  if (want === q.isEpicFightMode()) return
  if (want) q.toEpicFightMode(true); else q.toVanillaMode(true)
}
function tfTick(s) {
  if (!tfRules) { tfRules = true; ['disableEntityUI true', 'canSwitchPlayerMode false', 'initialMode 0', 'hasFallAnimation false', 'noMobsInBossfight false'].forEach(r => s.runCommand('gamerule ' + r)) }
  s.getPlayerList().getPlayers().forEach(p => tfMode(p))
}
ServerEvents.tick(event => { try { tfTick(event.server) } catch (e) { console.error('[TACHI] ef ' + e) } })
// /kubejs custom_command tachi_1 | tachi_2 | tachi_3 | tachi_foes | tachi_foes_still | tachi_clear
function tfDo(s, id, p) {
  if (/^tachi_[123]$/.test(id)) { p.give(Item.of('egsf:undertow_' + id.slice(6))); s.runCommand(`epicfight skill add ${p.getUsername()} guard epicfight:parrying`) }
  if (id === 'tachi_clear') s.runCommandSilent('kill @e[tag=tachi_trial]')
  if (id.indexOf('tachi_foes') !== 0) return
  const still = id === 'tachi_foes_still', v = p.getViewVector(1), h = Math.max(0.01, Math.sqrt(v.x() * v.x() + v.z() * v.z()))
  for (let i = -1; i <= 1; i++) {
    let x = p.getX() + v.x() / h * (still ? 2.6 : 6) - v.z() / h * i * 1.5, z = p.getZ() + v.z() / h * (still ? 2.6 : 6) + v.x() / h * i * 1.5
    s.runCommandSilent(`execute in ${p.getLevel().getDimension()} run summon minecraft:husk ${x.toFixed(2)} ${p.getY().toFixed(2)} ${z.toFixed(2)} {Tags:["tachi_trial"],PersistenceRequired:1b,NoAI:${still ? 1 : 0}b,Health:300f,Attributes:[{Name:"generic.max_health",Base:300}]}`)
  }
}
ServerEvents.customCommand(event => { const id = String(event.id); if (id.indexOf('tachi') === 0) try { tfDo(event.server, id, event.player || event.server.getPlayerList().getPlayers().toArray()[0]) } catch (e) { console.error('[TACHI] ef ' + e) } })
// These moves sweep wide: pets, villagers and the guild's people are let off
function tfSpared(e) { const id = String(e.getType()); return e.isPlayer() || id === 'minecraft:villager' || id === 'minecraft:wandering_trader' || id === 'touhou_little_maid:maid' || id === 'minecraft:armor_stand' || /Tame:1b|Owner:\[I;/.test(String(e.getNbt())) }
function tfSparing(event) { const by = event.getSource().getActual(); return !!by && by.isPlayer() && global.EG_TACHI_EF(by.getMainHandItem()) && tfSpared(event.getEntity()) }
EntityEvents.hurt(event => { if (tfSparing(event)) event.cancel() })
// Guard. Perfect (Nightfall's own verdict, parry_window 15 ticks in murasama_parry.json): nothing gets through, 1 charge.
// Otherwise 40% gets through and it costs stamina by how hard the blow was; too little stamina and the whole blow lands.
const TG_LEAK = 0.4, TG_COST = 0.25, TG_LEAST = 1.5, TG_MOST = 6, TG_ID = Java.loadClass('java.util.UUID').fromString('5b0f6c3e-7f0a-4d4e-9a55-0d5f2a7c1e01')
const TG_TYPE = Java.loadClass('yesman.epicfight.world.entity.eventlistener.PlayerEventListener$EventType').TAKE_DAMAGE_EVENT_ATTACK
const TG_SOURCE = Java.loadClass('net.minecraft.world.damagesource.DamageSource')
const tgSeen = {}
function tgOf(p) { const id = p.getStringUuid(); if (!tgSeen[id]) tgSeen[id] = { parried: -1, listens: null, up: false, down: -1000, met: false, sharp: true, leaking: false }; return tgSeen[id] }
function tgListen(p, q) {
  const g = tgOf(p), l = q.getEventListener(); if (g.listens === l) return
  g.listens = l
  l.removeListener(TG_TYPE, TG_ID)
  l.addEventListener(TG_TYPE, TG_ID, e => { if (e.isParried()) g.parried = p.getServer().getTickCount() }, -1000)
}
function tgGuards(q) { const c = q['getSkill(yesman.epicfight.skill.SkillSlot)'](TF_SLOTS.WEAPON_INNATE); return !!c && !!c.getSkill() && c.getSkill().isGuardActive(c) }
// Raised again within TG_AGAIN of a guard that met nothing: no perfect one, or tapping the button would always be one
const TG_AGAIN = 20
function tgWatch(p, q) {
  const g = tgOf(p), now = p.getServer().getTickCount(), up = tgGuards(q); if (up === g.up) return
  g.up = up
  if (up) { g.sharp = now - g.down >= TG_AGAIN; g.met = false } else if (!g.met) g.down = now
}
function tgLeak(p, source, hard) { p.getServer().scheduleInTicks(1, () => { const g = tgOf(p); p.invulnerableTime = 0; g.leaking = true; let ok = false; try { ok = p.attack(source, hard) } finally { g.leaking = false }; if (global.EG_TACHI_LOG) console.info('[TACHI] leak ' + hard.toFixed(1) + ' ' + ok + ' hp ' + p.getHealth().toFixed(1)) }) }
global.EG_TACHI_GUARD = function (event) {
  const p = event.getEntity(); if (!p.isPlayer() || !p.getServer() || !event.isCanceled() || !global.EG_TACHI_EF(p.getMainHandItem())) return
  const q = TF_CAP.getServerPlayerPatch(p), g = tgOf(p); if (!q || g.leaking || p.isCreative() || !tgGuards(q)) return
  g.met = true
  const now = p.getServer().getTickCount(), hard = event.getAmount()
  if (g.parried === now && g.sharp) { skSetCharge(p, skCharge(p) + 1); p.setStatusMessage('§b完美格擋'); if (global.EG_TACHI_LOG) console.info('[TACHI] perfect ' + hard); return }
  const cost = Math.max(TG_LEAST, Math.min(TG_MOST, hard * TG_COST)), broken = q.getStamina() < cost
  q.setStamina(Math.max(0, q.getStamina() - cost)); q.setStaminaRegenAwaitTicks(30)
  // the blow itself stays stopped (Epic Fight never lets go of it): its part comes as one of the same kind without an attacker, which no guard stops
  tgLeak(p, new TG_SOURCE(event.getSource().typeHolder()), hard * (broken ? 1 : TG_LEAK))
  p.setStatusMessage(broken ? '§c架勢被打破' : '§7格擋')
  if (global.EG_TACHI_LOG) console.info('[TACHI] ' + (broken ? 'broken' : 'guarded') + ' ' + hard + ' cost ' + cost.toFixed(1))
}
