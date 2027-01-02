// Expedition Guild: 星界法典 and 璇璣, what both sides need
//
// docs/design/12_EGSF_Chapter_Content.md §3. The book 《星界秘儀》 wakes (EgCodex in its tag); held in the off hand by an
// Arcanist, three rings with a dark star float by the left shoulder. A spell from the spellbook lets them send a star
// core: slow, it finds its way. Where it strikes it falls in on itself, draws the small ones together and bursts.
// Rules: server_scripts/eg_star_codex.js. Looks: client_scripts/eg_star_codex.js.
//
// Ticks unless it says otherwise; damage times spell power. Proposed 2027-01-02, measured on the local server.

global.EG_CODEX = {
  book: 'egsf:stellar_rites',
  restMs: 1500,           // between two cores
  reach: 28,              // blocks it looks for somebody
  speed: 0.5,             // blocks a tick
  turn: 0.16,             // of the way towards where it should fly, each tick
  life: 80,
  hit: 8,                 // the core itself
  pull: 6,                // blocks
  hold: 26,               // ticks the hole stays
  boom: 3.2,              // blocks
  burst: 12,
  is: stack => !!stack && !stack.isEmpty() && String(stack.getId()) === 'egsf:stellar_rites' && !!stack.nbt && stack.nbt.getBoolean('EgCodex')
}

if (Platform.isClientEnvironment()) {
  ForgeEvents.onEvent('net.minecraftforge.client.event.RenderLevelStageEvent', event => { if (global.EG_CODEX_DRAW) global.EG_CODEX_DRAW(event) })
}
