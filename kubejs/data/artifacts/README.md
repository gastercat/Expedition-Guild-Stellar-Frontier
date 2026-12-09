# Artifacts：地底營地的箱子

2026-12-09 Project Maintainer 決定。

飾品的箱子注入、考古、寶箱怪等來源由 `config/artifacts/common.json5` 關掉（見 `docs/operations/COMPATIBILITY.md`），這個資料夾只處理營地箱本身的內容。

## 營地箱

`loot_tables/chests/campsite_chest.json` 是 jar 原檔（`artifacts-forge-9.5.19.jar`）拿掉 `minecraft:enchanted_golden_apple`（權重 1），權重併給同一個 pool 的 `minecraft:golden_apple`（4 → 5），其他照原檔。

為什麼：營地生成在主世界的地底洞穴，每個 chunk 嘗試 4 次（`campsite.count`），Ch0 挖礦就會一直遇到。原本每個營地箱約 2.3% 出附魔金蘋果（「treasure」pool 有 `random_chance` 0.3，抽中後 1/13），單箱機率和原版地牢差不多，但營地數量多得多，Ch0 累積下來最容易拿到。Dungeon Crawl 寶藏室（要打穿整座地牢）和原版結構的機率維持不變。

Artifacts 升級時，要拿新版的原檔重做一次。要重新開放時，刪掉 `loot_tables/chests/campsite_chest.json`。
