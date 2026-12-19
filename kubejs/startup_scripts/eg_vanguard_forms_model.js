// Expedition Guild: PROBE, the change between forms, as item model steps
//
// docs/design/11_EGSF_Guild_Arsenal.md §2 三變形神兵. Test branch only, not to
// be merged. The three weapon models (assets/simplyswords/models/item/) list
// 14 steps each as overrides on egsf:form_morph, written by
// scripts/art/build_triform.py --pack. The value comes from
// client_scripts/eg_vanguard_forms_morph.js, through global: vanilla method
// names may not resolve in a startup script.
//
// Source: ItemModelPropertiesEventJS#register(ingredient, name, function) in
// kubejs-forge-2001.6.5-build.26.jar (javap); the function is vanilla's
// ClampedItemPropertyFunction (stack, level, entity, seed) -> 0-1. First use:
// confirm in game. Client only, the dedicated server never fires this event.

const VF_MODEL_ITEMS = ['simplyswords:sunfire', 'simplyswords:hiveheart', 'simplyswords:icewhisper', 'egsf:triform_shield_probe']

ItemEvents.modelProperties(event => {
  VF_MODEL_ITEMS.forEach(id => {
    event.register(id, 'egsf:form_morph', (stack, level, entity, seed) => {
      return global.EG_FORM_MORPH ? global.EG_FORM_MORPH(stack, level, entity, seed) : 0
    })
    // guild tier colours: F 0, E 0.1, D 0.2, C 0.3, from EgTier on the weapon
    event.register(id, 'egsf:form_tier', (stack, level, entity, seed) => {
      return global.EG_FORM_TIER ? global.EG_FORM_TIER(stack, entity) : 0
    })
  })
})

// The shield's looks only: put it in the off hand. It does not block. Better
// Combat hides the off hand for two-handed weapons, so it goes away by itself
// in the other two forms.
StartupEvents.registry('item', event => {
  event.create('egsf:triform_shield_probe')
    .maxStackSize(1)
    .displayName('三變形神兵的盾（只有外觀）')
    .parentModel('egsf:item/triform_shield_model')
})
