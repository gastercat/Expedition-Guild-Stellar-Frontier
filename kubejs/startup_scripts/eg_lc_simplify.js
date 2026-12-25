// Lightman's Currency, trimmed down (2026-12-12). The Project Maintainer
// tried the shops and the auction house and couldn't follow them: JEI lists
// about 400 Lightman's items (every trader in every wood and colour, the six
// default coins we took out of the coin chain, gacha and slot machines,
// tickets...). This file decides which of them a player never needs to see.
// eg_lc_simplify.js in server_scripts removes their recipes and the one in
// client_scripts hides them from JEI. Blocks already placed keep working.
//
// The list lives here because startup scripts run on both sides, so the
// server and client scripts read the same global.egsfLcHidden.
//
// Item IDs: the block/item names in lightmanscurrency-1.20.1-2.3.0.6.jar's
// en_us.json. Colours are the 16 dye names; woods are every suffix other
// than _oak (vanilla woods plus Biomes O' Plenty / BWG / Quark ones that are
// only registered when those mods are installed).

const LC_COLOURS = 'white|orange|magenta|light_blue|yellow|lime|pink|gray|light_gray|cyan|purple|blue|brown|green|red|black'

// Always hidden: not a decision, just things that no longer work here.
const LC_ALWAYS = [
  // The default coin chain was replaced by 星輝幣 (config/lightmanscurrency/MasterCoinList.json).
  /^coin_(copper|iron|gold|emerald|diamond|netherite)$/,
  /^coin_chocolate_/, /^coinpile_/, /^coinblock_/,
  // Minting is turned off in lightmanscurrency-common.txt; the command trader is creative-only.
  /^coinmint$/, /^command_trader$/,
  // Only the oak version of each wooden trader, only the default colour of each coloured one.
  /^(auction_stand|card_display|bookshelf_trader|shelf|shelf_2x2)_(?!oak$)/,
  new RegExp(`^(vending_machine|vending_machine_large|freezer|gacha_machine)_(${LC_COLOURS})$`),
]

// Trader families a player could build. Each key is matched on the item ID
// without the "lightmanscurrency:" prefix.
const LC_FAMILIES = {
  vending_machine: /^vending_machine$/,            // 自動販賣機，4 格商品
  vending_machine_large: /^vending_machine_large$/, // 大型販賣機，12 格
  display_case: /^display_case$/,                  // 展示櫃，1 格
  shelf: /^shelf_oak$/,                            // 牆上的架子，3 格
  shelf_2x2: /^shelf_2x2_oak$/,                    // 2x2 架子
  card_display: /^card_display_oak$/,              // 卡片展示桌
  bookshelf_trader: /^bookshelf_trader_oak$/,      // 書櫃商店，只賣書
  freezer: /^freezer$/,                            // 冰箱，賣食物用的外觀
  armor_display: /^armor_display$/,                // 盔甲展示架
  network_trader: /^item_trader_server_/,          // 網路販賣機，會出現在交易終端
  auction_stand: /^auction_stand_oak$/,            // 拍賣台：不用終界之眼就能進拍賣所
  gacha: /^(gacha_machine|gacha_ball)$/,           // 扭蛋機
  slot_machine: /^slot_machine$/,                  // 拉霸機
  paygate: /^paygate$/,                            // 付費門，投錢輸出紅石
  tickets: /^(ticket_kiosk|ticket_machine|ticket|ticket_pass|ticket_stub|master_ticket|golden_ticket|golden_ticket_pass|golden_ticket_stub|golden_master_ticket|coupon)$/,
  tax_block: /^tax_block$/,                        // 稅收器，向附近的商店抽稅
  trader_interface: /^item_trader_interface$/,     // 讓漏斗和 Create 幫商店補貨
  coin_jars: /^(piggy_bank|coinjar_blue|sus_jar)$/, // 存錢筒
  cash_register: /^cash_register$/,                // 收銀機，一次開好幾間店
  coin_chest: /^coin_chest(_.+)?$/,                // 錢箱和只有它能用的升級
  money_bag: /^money_bag$/,                        // 錢袋
  gem_terminal: /^(portable_)?gem_terminal$/,      // 交易終端的寶石外觀
  interface_upgrades: /^(speed|interaction)_upgrade_\d$/, // 只有 trader_interface 能用
}

// Hidden (Project Maintainer, 2026-12-12, cut down to six blocks 2026-12-26):
// what stays is the ATM, the display case, the two vending machines, the
// auction stand (the auction house is open from the start) and the trading
// terminal. A shop gets into the terminal with a network upgrade ("Makes a
// trader visible from a trading terminal", for all non-network traders), so the
// network traders are not needed. Gacha and slot machines would move 星輝幣
// around at random, which doesn't fit "only the contract board pays out".
const LC_HIDDEN_FAMILIES = [
  'gacha', 'slot_machine', 'paygate', 'tickets', 'tax_block', 'trader_interface',
  'coin_jars', 'freezer', 'card_display', 'bookshelf_trader', 'shelf_2x2', 'armor_display',
  'shelf', 'network_trader', 'cash_register', 'coin_chest', 'money_bag', 'gem_terminal',
  'interface_upgrades',
]

global.egsfLcHidden = id => {
  const name = String(id).replace(/^lightmanscurrency:/, '')
  if (name === String(id)) return false
  if (LC_ALWAYS.some(r => r.test(name))) return true
  return LC_HIDDEN_FAMILIES.some(key => LC_FAMILIES[key] && LC_FAMILIES[key].test(name))
}
