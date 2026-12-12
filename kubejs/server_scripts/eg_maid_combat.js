// Expedition Guild: maid combat follows the guild's progress
//
// Decided 2026-12-12 (docs/design/backlog/EGSF_Hypixel_Style_Life_RPG_Backlog.md
// §2): Touhou Little Maid is a life companion, not a fourth class, and must not
// automate the main combat loop (`05` §6). Life tasks (farming, feeding,
// fishing, torches, ...) are open from the start. Each combat task opens when
// the maid's owner has finished the chapter listed in MAID_COMBAT_STAGES.
//
// How the lock works (javap of touhoulittlemaid-1.5.3-forge+mc1.20.1):
// - network/message/MaidTaskMessage posts MaidTaskEnableEvent on the server
//   before switching a maid's task, and returns without switching when the
//   event is canceled.
// - compat/kubejs/event/CommonEventsPostJS posts it to KubeJS as
//   MaidEvents.maidTaskEnable with ScriptType.SERVER on the server side, keyed
//   by the task UID, and cancels the Forge event when the handler returns
//   false (EventResult#interruptFalse), i.e. event.cancel().
// - The same event fires on the client only to grey out the task list; it is
//   not used to decide anything, so a server script is enough to enforce it.
// - Task UIDs come from each task's static UID field: entity/task/TaskAttack
//   (attack), TaskBowAttack (ranged_attack), TaskCrossBowAttack
//   (crossbow_attack), TaskTridentAttack (trident_attack), TaskDanmakuAttack
//   (danmaku_attack), compat/gun/common/task/TaskGunAttack (gun_attack, TaCZ).
//
// A maid that already has a combat task keeps it: stages only ever get added,
// so this only matters for switching. The owner is the maid's owner, not the
// player who clicked (only the owner can open the maid's task screen anyway).

// Task UID -> chapter completion stage (granted by each chapter's last quest).
// Chapter stages: eg.chapter.1.class_training (Ch1), eg.chapter.2.boss_prep
// (Ch2), eg.chapter.3.first_hunt (Ch3), eg.chapter.4.first_defense (Ch4,
// the Dead King), eg.chapter.5.calamity_foreshadowing (Ch5, the dragon).
const MAID_COMBAT_STAGES = {
  // Melee first, so a maid can at least defend herself once classes exist.
  'touhou_little_maid:attack': 'eg.chapter.1.class_training',
  'touhou_little_maid:ranged_attack': 'eg.chapter.2.boss_prep',
  'touhou_little_maid:crossbow_attack': 'eg.chapter.2.boss_prep',
  'touhou_little_maid:trident_attack': 'eg.chapter.3.first_hunt',
  // Danmaku is the strongest, most "stand there and clear the area" mode.
  'touhou_little_maid:danmaku_attack': 'eg.chapter.4.first_defense',
  // Guns follow the gun ladder: full auto only after the dragon (Ch5).
  'touhou_little_maid:gun_attack': 'eg.chapter.5.calamity_foreshadowing'
}

// What the chapter is called in the message to the owner.
const MAID_STAGE_NAMES = {
  'eg.chapter.1.class_training': '第 1 章',
  'eg.chapter.2.boss_prep': '第 2 章',
  'eg.chapter.3.first_hunt': '第 3 章',
  'eg.chapter.4.first_defense': '第 4 章',
  'eg.chapter.5.calamity_foreshadowing': '第 5 章'
}

MaidEvents.maidTaskEnable(event => {
  const uid = String(event.getTargetTask().getUid())
  const stage = MAID_COMBAT_STAGES[uid]
  if (!stage) return

  const owner = event.getEntityMaid().getOwner()
  if (owner && owner.isPlayer() && owner.stages.has(stage)) return

  if (owner && owner.isPlayer()) {
    owner.tell(Text.gold(`[公會] 女僕還沒拿到上戰場的許可。完成${MAID_STAGE_NAMES[stage] || '下一章'}之後，公會才會批准這個工作模式。`))
  }
  event.cancel()
})
