# lrarmor 資料覆寫

`armor_data/*.json` 覆寫 LesRaisins Armor（銃士的四套防具）的數值。這個 mod 每次都從這些 JSON 讀耐久，不吃 KubeJS 的 `maxDamage`，所以耐久要改這裡。

- `maxDurability`：照 `kubejs/startup_scripts/eg_guild_armor_durability.js` 的章節倍率算（部位基數 × 倍率），scout Ch2、attacker Ch3、medical Ch4、defender Ch5。改倍率時兩邊一起改，龍魂甲在 `kubejs/data/egsf/armor_data/dragon_soul.json`。
- `defender.json` 除了 `maxDurability`，其他數值照 lrarmor-1.20.1-0.1.4.4 原檔。
