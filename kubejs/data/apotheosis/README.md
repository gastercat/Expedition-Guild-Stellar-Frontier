# Apotheosis Adventure：世界來源全關

Project Maintainer 2026-12-11 決定：詞綴裝備、寶石和 Apotheosis 的 Boss 只從公會管道拿（討伐令、遺物鑑定）。世界上的來源全部關掉，因為留著的話，稀有度會跟著維度走，章節管不到。

大部分來源由 `config/apotheosis/adventure.cfg` 關掉（箱子與怪物掉落的 loot rules、隨機詞綴怪、寶石掉落、自然 Boss、Boss 地城、rogue spawner）。config 管不到的，放在這個資料夾：

- `tags/worldgen/biome/tower_*.json`：清空 4 種塔（主塔、樹葉、沙漠、雲杉）的 biome tag（`replace: true`）。塔的結構檔只用這些 tag，code 裡沒有別的地方引用。塔頂的書架、展示框裡的寶石和 `apotheosis:chests/tome_tower` 箱子會跟著消失。
- `wanderer_trades/affix/*.json`：wandering trader 的 3 筆詞綴交易（鐵製稀有、鐵木稀有、鑽石史詩）改成 `conditions: forge:false`。其他 26 筆交易要 village 模組才會載入，village 在 `apotheosis.cfg` 是關的。注意交易 registry 本身不受 village 開關影響：2026-12-11 探針在沒有這 3 個檔案時讀到 `wandererTrades=3`。
- `minibosses/**.json`：jar 裡 5 個 miniboss（主世界 3 個、下界 1 個、終界 1 個）改成 `conditions: forge:false`，Placebo 的 dynamic registry 會跳過這個檔案。miniboss 是自然生成的怪物有機率被換成帶裝備的強化版。

只對新生成的區塊有效；已經生成的塔還在。要重新開放某個來源時，刪掉對應的檔案。

## 詞綴與寶石的調整（2026-12-13）

- `affixes/ranged/attribute/*.json`：弓、弩、三叉戟的 4 個屬性詞綴調低。箭的傷害是基礎傷害 × 箭速，兩個詞綴會相乘，原版數值會讓弓遠遠超過其他武器。
- `affixes/sword/special/festive.json`：用 `forge:false` 停用。它有機率把怪的掉落物複製很多份。
- `gems/`：劍用的寶石加上法杖類別 `egsf_staff`。由 `scripts/build_staff_affixes.py` 產生，不要手改。
