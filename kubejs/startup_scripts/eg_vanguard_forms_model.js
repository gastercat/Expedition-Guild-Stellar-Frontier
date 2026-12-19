// Expedition Guild: PROBE, the change between forms, as item model steps
//
// docs/design/11_EGSF_Guild_Arsenal.md §2 三變形神兵. Test branch only, not to
// be merged. The three weapon models (assets/egsf/models/item/triform_*.json) list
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
    { id: 'egsf:triform_sword', name: '永晝', shield: true, note: '右鍵舉盾，擋下攻擊累積充能', click: 'minecraft:item.armor.equip_iron player @a[distance=..12] ~ ~ ~ 1 0.9', damage: 12.75, speed: -2.4 },
    { id: 'egsf:triform_greatsword', name: '碎星', note: '右鍵橫掃，用掉所有充能', click: 'minecraft:block.anvil.place player @a[distance=..12] ~ ~ ~ 0.35 1.7', damage: 21, speed: -3 },
    { id: 'egsf:triform_spear', name: '裂空', note: '右鍵突刺，把敵人抓過來', click: 'minecraft:item.trident.return player @a[distance=..12] ~ ~ ~ 1 1.1', damage: 15.92, speed: -2.7 },
    // the first extra form (Project Maintainer, 2026-12-19): from the Chapter 5
    // 燎原, whose name it keeps, always unlocked in this probe. Its fire makes up
    // for the lower damage (SK_FIRE in eg_vanguard_forms_skills.js).
    { id: 'egsf:triform_chain', name: '燎原', note: '右鍵甩鎖，第一圈點燃，第二圈引爆', click: 'minecraft:block.chain.place player @a[distance=..12] ~ ~ ~ 1.2 0.8', damage: 14.2, speed: -2.7 },
    // the second extra form: from the Chapter 6 星焰, whose name it keeps
    { id: 'egsf:triform_banner', name: '星焰', note: '右鍵插旗，用掉充能提高隊友傷害', click: 'minecraft:item.armor.equip_leather player @a[distance=..12] ~ ~ ~ 1.2 0.8', damage: 15.92, speed: -2.7 },
    // the third extra form: from the stolen arms of Chapter 5
    { id: 'egsf:triform_scythe', name: '殘月', note: '命中疊印記，右鍵收割並回血', click: 'minecraft:item.armor.equip_chain player @a[distance=..12] ~ ~ ~ 1.2 0.7', damage: 17.33, speed: -2.8 },
    // the last extra form: from the stolen arms of Chapter 6. It shoots
    // (eg_vanguard_forms_shoot.js) bolts that burst.
    { id: 'egsf:triform_crossbow', name: '落日', note: '左鍵射爆裂箭，右鍵釘住敵人後引爆', click: 'minecraft:item.crossbow.loading_end player @a[distance=..12] ~ ~ ~ 1.2 0.8', damage: 43, speed: -3.5 }
  ]
]

const VF_SHIELD_ITEM = Java.loadClass('net.minecraft.world.item.ShieldItem')
const VF_PROPERTIES = Java.loadClass('net.minecraft.world.item.Item$Properties')
const VF_MODEL_ITEMS = ['egsf:triform_sword', 'egsf:triform_greatsword', 'egsf:triform_spear', 'egsf:triform_chain', 'egsf:triform_banner', 'egsf:triform_scythe', 'egsf:triform_crossbow', 'egsf:triform_shield']

ItemEvents.modelProperties(event => {
  VF_MODEL_ITEMS.forEach(id => {
    event.register(id, 'egsf:form_morph', (stack, level, entity, seed) => {
      return global.EG_FORM_MORPH ? global.EG_FORM_MORPH(stack, level, entity, seed) : 0
    })
    // the number of the form it came from, / 10 (EgFrom on the weapon)
    event.register(id, 'egsf:form_from', (stack, level, entity, seed) => {
      return global.EG_FORM_FROM ? global.EG_FORM_FROM(stack) / 10 : 0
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

// The crossbow without its bolt, from the shot until the next one is ready.
ItemEvents.modelProperties(event => {
  event.register('egsf:triform_crossbow', 'egsf:form_empty', (stack, level, entity, seed) => {
    return global.EG_FORM_EMPTY ? global.EG_FORM_EMPTY(stack, level, entity, seed) : 0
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
  event.register('egsf:triform_shield', 'egsf:form_block', (stack, level, entity, seed) => {
    return global.EG_FORM_BLOCK ? global.EG_FORM_BLOCK(entity) : 0
  })
})

// The weapons are plain swords: damage and speed come from the NBT the switch
// writes, and these defaults (netherite adds 4) are the same for /give.
// Models are files of the same name, not .parentModel: overrides are not
// inherited from a parent model.
function vfRegisterWeapon(event, id, damage, speed) {
  event.create(id, 'sword')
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
  vfRegisterWeapon(event, 'egsf:triform_sword', 12.75, -2.4)
  vfRegisterWeapon(event, 'egsf:triform_greatsword', 21, -3)
  vfRegisterWeapon(event, 'egsf:triform_spear', 15.92, -2.7)
  vfRegisterWeapon(event, 'egsf:triform_chain', 14.2, -2.7)
  vfRegisterWeapon(event, 'egsf:triform_banner', 15.92, -2.7)
  vfRegisterWeapon(event, 'egsf:triform_scythe', 17.33, -2.8)
  vfRegisterWeapon(event, 'egsf:triform_crossbow', 43, -3.5)
  event.createCustom('egsf:triform_shield', () => new VF_SHIELD_ITEM(new VF_PROPERTIES()))
})

ItemEvents.modification(event => {
  event.modify('egsf:triform_shield', item => { item.maxStackSize = 1 })
})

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
