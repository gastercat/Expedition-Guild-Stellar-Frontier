// Expedition Guild: the change between forms, as item model steps
//
// docs/design/11_EGSF_Guild_Arsenal.md §2 三變形神兵.
// The three weapon models (assets/egsf/models/item/triform_*.json) list
// 14 steps each as overrides on egsf:form_morph, written by
// scripts/art/build_triform.py --pack. The value comes from
// client_scripts/eg_vanguard_forms_morph.js, through global: vanilla method
// names may not resolve in a startup script.
//
// Source: ItemModelPropertiesEventJS#register(ingredient, name, function) in
// kubejs-forge-2001.6.5-build.26.jar (javap); the function is vanilla's
// ClampedItemPropertyFunction (stack, level, entity, seed) -> 0-1. First use:
// confirm in game. Client only, the dedicated server never fires this event.

// In switching order. damage + 1 and speed + 4 are what the player gets.
global.EG_FORM_SETS = [
  [
    // 永晝 is a two-handed tower shield since 2026-12-21 (Project Maintainer, after
    // the multiplayer test): shield bashes, slower and heavier, 18.33 x 1.2 = 22.
    { id: 'egsf:triform_sword', name: '永晝', source: 'Ch1 登記前鋒', tower: true, note: '按住右鍵舉盾，擋下攻擊會放出震波', click: 'minecraft:item.armor.equip_iron player @a[distance=..12] ~ ~ ~ 1 0.9', damage: 17.33, speed: -2.8 },
    { id: 'egsf:triform_greatsword', name: '碎星', source: 'Ch1 登記前鋒', note: '按住右鍵格擋並反劈，蹲下右鍵橫掃', click: 'minecraft:block.anvil.place player @a[distance=..12] ~ ~ ~ 0.35 1.7', damage: 21, speed: -3 },
    { id: 'egsf:triform_spear', name: '裂空', source: 'Ch2 公會配給', note: '右鍵突刺，把敵人抓過來', click: 'minecraft:item.trident.return player @a[distance=..12] ~ ~ ~ 1 1.1', damage: 15.92, speed: -2.7 },
    // the first extra form (Project Maintainer, 2026-12-19): from the Chapter 5
    // 燎原, whose name it keeps. Its fire makes up
    // for the lower damage (SK_FIRE in eg_vanguard_forms_skills.js).
    { id: 'egsf:triform_chain', name: '燎原', source: 'Ch5 打完火龍，用龍骨鍛造', note: '右鍵甩鎖，第一圈點燃，第二圈引爆', click: 'minecraft:block.chain.place player @a[distance=..12] ~ ~ ~ 1.2 0.8', damage: 14.2, speed: -2.7 },
    // the second extra form: from the Chapter 6 星焰, whose name it keeps
    { id: 'egsf:triform_banner', name: '星焰', source: 'Ch6 用火龍鋼鍛造', note: '右鍵插旗強化隊友並降下星焰，充能越多越強', click: 'minecraft:item.armor.equip_leather player @a[distance=..12] ~ ~ ~ 1.2 0.8', damage: 15.92, speed: -2.7 },
    // the third extra form: from the stolen arms of Chapter 5
    { id: 'egsf:triform_scythe', name: '殘月', source: 'Ch5 失竊軍械 · 叛焰', note: '命中疊印記，右鍵收割並回血', click: 'minecraft:item.armor.equip_chain player @a[distance=..12] ~ ~ ~ 1.2 0.7', damage: 17.33, speed: -2.8 },
    // the last extra form: from the stolen arms of Chapter 6. This item is only
    // there while the weapon changes; then it becomes a TaCZ gun
    // (eg_vanguard_forms_shoot.js), which has its own damage and speed.
    { id: 'egsf:triform_crossbow', name: '落日', source: 'Ch6 失竊軍械 · 徘徊者', gun: true, note: '爆裂箭，右鍵瞄準，R 換箭匣', click: 'minecraft:item.crossbow.loading_end player @a[distance=..12] ~ ~ ~ 1.2 0.8', damage: 3, speed: -3 },
    // 晨曦 in the main hand and 暮影 in the other (Project Maintainer,
    // 2026-12-20). Last in this list because the numbers are saved on weapons.
    // Better Combat makes two weapons strike 1.2 times as fast. Was 8.17 / -2:
    // 9.17 x 2 x 1.2 = 22, but each strike is x0.9 (weapon_attributes), so
    // 19.8, the weakest form in the multiplayer test. 2026-12-21 (Project
    // Maintainer): 9 / -1.7, 10 x 2.3 x 1.2 x 0.9 = 24.8, a little above the
    // others' 22 for the form that asks the most of the player.
    { id: 'egsf:triform_twin', name: '晨昏', source: 'Ch4 打完死者之王', twin: true, note: '右鍵往前衝，蹲下右鍵晨昏絕響', click: 'minecraft:item.trident.return player @a[distance=..12] ~ ~ ~ 1 1.6', damage: 9, speed: -1.7 }
  ]
]

const VF_SHIELD_ITEM = Java.loadClass('net.minecraft.world.item.ShieldItem')
const VF_PROPERTIES = Java.loadClass('net.minecraft.world.item.Item$Properties')
const VF_MODEL_ITEMS = ['egsf:triform_sword', 'egsf:triform_greatsword', 'egsf:triform_spear', 'egsf:triform_chain', 'egsf:triform_banner', 'egsf:triform_scythe', 'egsf:triform_crossbow', 'egsf:triform_twin', 'egsf:triform_shield', 'egsf:triform_dusk']

ItemEvents.modelProperties(event => {
  VF_MODEL_ITEMS.forEach(id => {
    event.register(id, 'egsf:form_morph', (stack, level, entity, seed) => {
      return global.EG_FORM_MORPH ? global.EG_FORM_MORPH(stack, level, entity, seed) : 0
    })
    // the number of the form it came from, / 10 (EgFrom on the weapon)
    event.register(id, 'egsf:form_from', (stack, level, entity, seed) => {
      return global.EG_FORM_FROM ? global.EG_FORM_FROM(stack, entity) / 10 : 0
    })
    // guild tier colours: F 0, E 0.1, D 0.2, C 0.3, from EgTier on the weapon
    event.register(id, 'egsf:form_tier', (stack, level, entity, seed) => {
      return global.EG_FORM_TIER ? global.EG_FORM_TIER(stack, entity) : 0
    })
  })
})

// How far the chain blade's head is out, 0-1.
ItemEvents.modelProperties(event => {
  event.register('egsf:triform_chain', 'egsf:form_whip', (stack, level, entity, seed) => {
    return global.EG_FORM_WHIP ? global.EG_FORM_WHIP(entity) : 0
  })
})

// The banner waves: which of its six models, 0-1.
ItemEvents.modelProperties(event => {
  event.register('egsf:triform_banner', 'egsf:form_wave', (stack, level, entity, seed) => {
    return global.EG_FORM_WAVE ? global.EG_FORM_WAVE(stack, level, entity, seed) : 0
  })
})

// The raised shield has its own place in both views.
ItemEvents.modelProperties(event => {
  ['egsf:triform_shield', 'egsf:triform_sword', 'egsf:triform_greatsword'].forEach(id => event.register(id, 'egsf:form_block', (stack, level, entity, seed) => {
    return global.EG_FORM_BLOCK ? global.EG_FORM_BLOCK(entity) : 0
  }))
})

// 碎星's guard after it stopped a hit (skGuarded): not to be raised again until
// this stand-in is off cooldown. Asked on both sides, or the player's own client
// would show a guard the server does not count.
const VF_GUARD_WAIT = 'egsf:triform_guard_cooldown'
function vfGuardReady(player) {
  try {
    return !player.getCooldowns().isOnCooldown(Item.of(VF_GUARD_WAIT).getItem())
  } catch (e) {
    console.error('[eg_vanguard_forms] guard ' + e)
    return true
  }
}

// The weapons are plain swords: damage and speed come from the NBT the switch
// writes, and these defaults (netherite adds 4) are the same for /give.
// Models are files of the same name, not .parentModel: overrides are not
// inherited from a parent model.
function vfRegisterWeapon(event, id, damage, speed) {
  return event.create(id, 'sword')
    .tier('netherite')
    .attackDamageBaseline(damage - 4)
    .speedBaseline(speed)
    .rarity('epic')
}

// The shield has to be a real ShieldItem: Forge's LivingEntity#isBlocking asks
// for ToolActions.SHIELD_BLOCK, which a KubeJS basic item never has (javap,
// 47.4.10). It has no durability, the weapon takes the wear. createCustom: as
// in eg_dragon_soul_armor.js. It belongs to the weapon and only exists in the
// off hand (server_scripts/eg_vanguard_forms_skills.js).
StartupEvents.registry('item', event => {
  // 永晝 guards like 碎星 below: the use gives the pose, skGuardHit stops the hit.
  vfRegisterWeapon(event, 'egsf:triform_sword', 17.33, -2.8)
    .useAnimation('block')
    .useDuration(stack => 72000)
    .use((level, player, hand) => true)
  // 碎星 guards while right click is held (Project Maintainer, 2026-12-21). The
  // use only gives the BLOCK pose: Forge's isBlocking still asks for
  // SHIELD_BLOCK, so the hit is stopped by server_scripts/
  // eg_vanguard_forms_skills.js (skGuardHit). Sneak + right click sweeps, and
  // ItemEvents.rightClicked cancels the use first. ItemBuilder useAnimation /
  // useDuration / use on a 'sword' type: local-server probe 2026-12-21
  // (getUseAnimation BLOCK, use -> CONSUME, isUsingItem true, isBlocking false).
  vfRegisterWeapon(event, 'egsf:triform_greatsword', 21, -3)
    .useAnimation('block')
    .useDuration(stack => 72000)
    .use((level, player, hand) => vfGuardReady(player))
  // The sweep's cooldown sits on this item instead of the greatsword: vanilla
  // will not use an item on cooldown, so on the greatsword it would stop the
  // guard too. Nobody ever holds it; the wheel reads it (EG_FORM_COOLDOWN_ITEM).
  event.create('egsf:triform_sweep_cooldown').maxStackSize(1)
  // The same for the guard's own cooldown: on the greatsword it would stop the
  // sweep, because KubeJS sends no rightClicked for an item on cooldown.
  event.create(VF_GUARD_WAIT).maxStackSize(1)
  vfRegisterWeapon(event, 'egsf:triform_spear', 15.92, -2.7)
  vfRegisterWeapon(event, 'egsf:triform_chain', 14.2, -2.7)
  vfRegisterWeapon(event, 'egsf:triform_banner', 15.92, -2.7)
  vfRegisterWeapon(event, 'egsf:triform_scythe', 17.33, -2.8)
  vfRegisterWeapon(event, 'egsf:triform_crossbow', 4, -3)
  vfRegisterWeapon(event, 'egsf:triform_twin', 9, -1.7)
  // 暮影: a real sword, or Better Combat would not strike with it. Like the
  // shield it only exists in the off hand.
  vfRegisterWeapon(event, 'egsf:triform_dusk', 9, -1.7)
  event.createCustom('egsf:triform_shield', () => new VF_SHIELD_ITEM(new VF_PROPERTIES()))
})

ItemEvents.modification(event => {
  event.modify('egsf:triform_shield', item => { item.maxStackSize = 1 })
})

// Which item holds a form's ability cooldown: its own, or a stand-in when the
// form must still be usable while the ability waits.
const VF_COOLDOWN_ITEM = { 'egsf:triform_greatsword': 'egsf:triform_sweep_cooldown' }
global.EG_FORM_COOLDOWN_ITEM = id => VF_COOLDOWN_ITEM[String(id)] || String(id)

// Source: net.minecraftforge.event.entity.living.ShieldBlockEvent (javap,
// 47.4.10). LivingEntity#hurt posts it on the server only, after the block
// counts. First use: confirm in game.
ForgeEvents.onEvent('net.minecraftforge.event.entity.living.ShieldBlockEvent', event => {
  try {
    if (global.EG_FORM_BLOCKED) global.EG_FORM_BLOCKED(event.getEntity(), event.getDamageSource(), event.getBlockedDamage())
  } catch (e) {
    console.error('[eg_vanguard_forms] ' + e)
  }
})
