// Expedition Guild: the key of the class skill, and its picture on the screen
//
// Client only. What they do is in client_scripts/eg_class_skill.js; called through
// global, as in eg_vanguard_forms_wheel.js, which is also the source for
// RegisterKeyMappingsEvent and RenderGuiEvent$Post.
//
// X by default. Every letter is taken by some mod; on X they are the skills of
// weapons and armor of Cataclysm and Terramity that a Vanguard does not wear, and
// a dragon's way down, for riders. It can be changed in the controls screen.

const CK_KEY_X = 88    // GLFW_KEY_X

function ckRegister(event) {
  const KeyMapping = Java.loadClass('net.minecraft.client.KeyMapping')
  global.EG_CLASS_SKILL_KEY = new KeyMapping('key.egsf.class_skill', CK_KEY_X, 'key.categories.egsf')
  event.register(global.EG_CLASS_SKILL_KEY)
}

if (Platform.isClientEnvironment()) {
  ForgeModEvents.onEvent('net.minecraftforge.client.event.RegisterKeyMappingsEvent', event => {
    try {
      ckRegister(event)
    } catch (e) {
      console.error('[eg_class_skill] ' + e)
    }
  })

  ForgeEvents.onEvent('net.minecraftforge.client.event.RenderGuiEvent$Post', event => {
    if (global.EG_CLASS_SKILL_DRAW) global.EG_CLASS_SKILL_DRAW(event.getGuiGraphics())
  })
}
