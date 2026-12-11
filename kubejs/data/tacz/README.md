# TaCZ：槍包的戰利品注入

2026-12-11 Project Maintainer 決定。

## 關掉的東西

`loot_modifiers/loot_table_injector.json` 覆寫 TaCZ 自己的 global loot modifier `tacz:loot_table_injector`，加上永遠不成立的條件（`minecraft:random_chance` 0.0），寫法跟 `kubejs/data/customglint/loot_modifiers/` 一樣。

這個 modifier 會讀所有槍包的 `data/<namespace>/tacz_loot_injectors/*.json`，把裡面的 pool 塞進指定的戰利品表。目前整個包只有一個注入器：TaCZ 預設槍包的 `tacz_default_gun/data/tacz/tacz_loot_injectors/spawn_bonus_chest_taurus943.json`，會在出生獎勵箱（`minecraft:chests/spawn_bonus_chest`）放一把 Taurus 943 和 38–45 發 .22 WMR。

為什麼：槍只從公會任務拿（槍械階梯，`kubejs/startup_scripts/eg_weapon_penalty.js` 的 `WP_GUN_CHAPTER`），槍匠台也被 `eg_tacz_gates.js` 拿掉了。單人建世界時勾「獎勵箱」，第 0 章就會拿到一把公會沒發的槍。整個 modifier 一起關，之後加的槍包如果有注入器，也一樣擋住。

Modern Ragnarok 的箱子注入走它自己的 config（`config/apotheosis_modern_ragnarok-common.toml`），不經過這個 modifier。

## 原本在哪

`tacz-forge-1.20.1-1.2.0-hotfix.jar` 的 `data/tacz/loot_modifiers/loot_table_injector.json`（`"conditions": []`），由 `data/forge/loot_modifiers/global_loot_modifiers.json` 加進清單。

## 要重新開放

刪掉 `loot_modifiers/loot_table_injector.json`。TaCZ 升級時，確認 modifier 的 ID 和 `type` 沒有改。
