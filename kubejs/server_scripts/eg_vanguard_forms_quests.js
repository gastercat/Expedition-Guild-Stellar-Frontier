// Expedition Guild: what the quests do to the transforming weapon
//
// docs/design/11_EGSF_Guild_Arsenal.md §2 變形神兵的解鎖與成長 (Project
// Maintainer, 2026-12-20). The quests of Chapters 1 to 6, the Chapter 2 ration
// and the quartermaster call `egsf_form <job>` as the player (command rewards
// with elevate_perms, or a mcfunction). Teaching and raising themselves are
// vgLearn and vgRaise in eg_vanguard_forms_growth.js.
//
// - Quest progress is shared by the team, but everybody has a weapon of their
//   own. So a job takes its materials from whoever claims it, like
//   forge/ch5_corona_decree: refused means nothing was taken. Since 2026-12-25
//   the master at the forge calls vqDo for the raising (eg_forge_orders.js) and
//   Rei hands out the first weapon (eg_class_desk.js), not the quests.
// - The weapon is raised where it is, in the hand or the bag. Enchantments,
//   affixes, gems and wear stay.
// - How far a player's weapon got is kept on the player too (GameStages
//   eg.form.step.<n>). The quartermaster gives back what was lost: never more
//   than the player had reached, nor more than that chapter's weapon.
//
// Sources: commandRegistry and Arguments.WORD as in eg_gateways.js; inventory
// getItem / shrink as in eg_guild_repair.js; player.give.

const VQ_STEP = 'eg.form.step.'
// step: the weapon's after the job. learn: new forms. cost: [item, count, name].
// free jobs hand out a weapon if the player carries none; the others need it there.
const VQ_JOBS = {
  ch1: { step: 1, learn: ['sword', 'greatsword'], free: true, once: true },
  ch2: { step: 2, learn: ['spear'], free: true },
  ch3_drill: { step: 3, free: true },
  ch3: { step: 4, cost: [['twilightforest:naga_scale', 4, 'Naga 鱗片']] },
  ch4: { step: 5, learn: ['twin'], cost: [['invmod:rift_flux', 4, '裂隙通量']] },
  ch5: { step: 6, cost: [['invmod:rift_flux', 6, '裂隙通量']] },
  ch5_dragon: { step: 7, learn: ['chain'], cost: [['iceandfire:dragonbone', 8, '龍骨']], bench: true },
  ch5_scythe: { learn: ['scythe'], cost: [['egsf:soulfire_ember', 4, '叛焰魂燼']] },
  ch6: { step: 8, learn: ['banner'], cost: [['iceandfire:dragonsteel_fire_ingot', 2, '火龍鋼錠']] },
  ch6_crossbow: { learn: ['crossbow'], cost: [['egsf:prowler_feeder', 4, '徘徊者供彈機'], ['cataclysm:lava_power_cell', 8, '動力熔岩電池']] }
}
// Quartermaster, by chapter: [least, most]. Somebody who became a Vanguard late
// gets the least; it is what the chapter before ends with.
const VQ_ISSUE = { issue_ch1: [1, 1], issue_ch2: [2, 2], issue_ch3: [3, 4], issue_ch4: [4, 5], issue_ch5: [5, 7], issue_ch6: [7, 8] }
// Forms nobody pays for, and the step they come with.
const VQ_BASIC = [['sword', 1], ['greatsword', 1], ['spear', 2]]

function vqKnows(player, key) {
  return vgStages.has(player, VG_PREFIX + key)
}

// Without a word, for what somebody missed by joining late.
function vqTeachBasics(player, step) {
  VQ_BASIC.forEach(basic => {
    if (basic[1] <= step && !vqKnows(player, basic[0])) vgStages.add(player, VG_PREFIX + basic[0])
  })
}

function vqReached(player) {
  let step = 0
  for (let i = 1; i < global.EG_FORM_STEPS.length; i++) {
    if (vgStages.has(player, VQ_STEP + i)) step = i
  }
  return step
}

function vqRemember(player, step) {
  if (!vgStages.has(player, VQ_STEP + step)) vgStages.add(player, VQ_STEP + step)
}

// ---- materials
function vqCount(player, id) {
  const inventory = player.getInventory()
  let count = 0
  for (let i = 0; i < 36; i++) {
    if (String(inventory.getItem(i).getId()) === id) count += inventory.getItem(i).getCount()
  }
  return count
}

function vqTake(player, id, count) {
  const inventory = player.getInventory()
  let left = count
  let part = 0
  for (let i = 0; i < 36 && left > 0; i++) {
    if (String(inventory.getItem(i).getId()) !== id) continue
    part = Math.min(left, inventory.getItem(i).getCount())
    inventory.getItem(i).shrink(part)
    left -= part
  }
}

// What is missing, as text; empty when everything is there.
function vqMissing(player, cost) {
  return cost.filter(entry => vqCount(player, entry[0]) < entry[1])
    .map(entry => `${entry[2]} ${vqCount(player, entry[0])}/${entry[1]}`).join('、')
}

// ---- the jobs. 1 when done, 0 when refused.
function vqNo(player, text) {
  player.tell(Text.red(`[鍛造部] ${text}`))
  return 0
}

function vqDo(player, name, wait) {
  const job = VQ_JOBS[name]
  const learn = job.learn || []
  const cost = job.cost || []
  if (!vgStages.has(player, VG_CLASS)) return vqNo(player, '這張單只有前鋒能用，什麼都沒收。')
  if (job.once && vqKnows(player, learn[0])) return vqNo(player, '你已經領過變形神兵了。弄丟的話，去軍需處補發。')
  const stack = vgWeapon(player)
  const fresh = learn.filter(key => !vqKnows(player, key))
  if (job.step && !stack && !job.free) return vqNo(player, '要強化的是你的變形神兵，先把它帶在身上。什麼都沒收；弄丟的話，去軍需處補發。')
  if (fresh.length === 0 && (!job.step || (stack && vgStep(stack) >= job.step))) return vqNo(player, '這一步你已經做過了，什麼都沒收。')
  const missing = vqMissing(player, cost)
  if (missing) return vqNo(player, `材料不夠：${missing}。什麼都沒收。`)
  cost.forEach(entry => vqTake(player, entry[0], entry[1]))
  if (job.step) vqStrengthen(player, stack, job.step)
  fresh.forEach(key => vgLearn(player, key, wait || 0))
  if (job.step) vqTeachBasics(player, job.step)
  if (job.bench && fresh.length > 0) vqBench(player)
  return 1
}

function vqStrengthen(player, stack, step) {
  vqRemember(player, step)
  const dps = global.EG_FORM_STEPS[step].dps
  if (!stack) {
    player.give(vgNew(step))
    player.tell(Text.gold(`[鍛造部] 變形神兵到手，面板 DPS ${dps}。蹲下按 F 換型態，按住 R 開輪盤。`))
  } else if (vgStep(stack) < step) {
    vgRaise(player, step)
    player.tell(Text.gold(`[鍛造部] 變形神兵強化好了，面板 DPS ${dps}。附魔、詞綴和寶石都還在。`))
  }
  player.getServer().runCommandSilent(`execute as ${player.getStringUuid()} at @s run playsound minecraft:block.smithing_table.use player @s ~ ~ ~ 1 0.9`)
}

function vqBench(player) {
  player.give(Item.of(VL_BENCH))
  player.tell(Text.gold('[鍛造部] 這台變形配置台送你。會的型態超過四種時，拿著武器點它，挑要帶哪四個。'))
}

function vqIssue(player, range) {
  if (!vgStages.has(player, VG_CLASS)) return vqNo(player, '變形神兵只發給前鋒。')
  const step = Math.max(range[0], Math.min(range[1], vqReached(player)))
  vqRemember(player, step)
  vqTeachBasics(player, step)
  player.give(vgNew(step))
  return 1
}

function vqRun(player, name) {
  if (VQ_ISSUE[name]) return vqIssue(player, VQ_ISSUE[name])
  return VQ_JOBS[name] ? vqDo(player, name) : 0
}

ServerEvents.commandRegistry(event => {
  const { commands: Commands, arguments: Arguments } = event
  event.register(Commands.literal('egsf_form')
    .requires(source => source.hasPermission(2))
    .then(Commands.argument('job', Arguments.WORD.create(event))
      .executes(ctx => {
        try {
          return vqRun(ctx.source.getPlayerOrException(), String(Arguments.WORD.getResult(ctx, 'job')))
        } catch (e) {
          console.error(`[Expedition Guild] egsf_form error: ${e}`)
          return 0
        }
      })))
})

// A second bench, or one that was lost. The first is a gift (ch5_dragon).
ServerEvents.recipes(event => {
  event.custom({
    type: 'minecraft:crafting_shaped',
    pattern: ['SSS', 'CTC', 'LLL'],
    key: {
      S: { item: 'create:iron_sheet' },
      C: { item: 'create:andesite_casing' },
      T: { item: 'minecraft:smithing_table' },
      L: { item: 'create:andesite_alloy' }
    },
    result: { item: VL_BENCH }
  }).id('egsf:transform_bench')
})
