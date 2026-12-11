---
name: gateway
description: 新增或修改 EG:SF 的公會討伐令（Gateways to Eternity 的門，`kubejs/data/egsf/gateways/*.json`）時使用：設計每一波的怪物與獎勵、避開會讓戰場失控的怪、處理日照與 Boss 自帶的人數縮放、用任務發珍珠，最後在本機 server 確認門讀得到，並整理遊戲內測試步驟。
---

# /gateway

公會討伐令（Gateways to Eternity 的門）的操作步驟。規則以 [`AGENTS.md`](../../../AGENTS.md) 為準，已驗證的 JSON 欄位、反編譯結果與陷阱以 [`VERIFIED_FORMATS.md`](../../../docs/collaboration/VERIFIED_FORMATS.md) 的「Gateways to Eternity 的門」為準；本 skill 不重複列出格式，只說明什麼時候去查。

版本基線：`GatewaysToEternity-1.20.1-4.2.6`。升級後，反編譯查到的鍵名都要重新確認。

為什麼用門：Invasion-Mod 的入侵怪會從遠處的地底挖上來，多人守城變成各自混戰（`05` §7.1 的「反面教材」）。門的設計目標是**可控的戰場**：怪只從門邊出來，跑遠了會被拉回去，前鋒有一條守得住的前線。每次改門都要回頭問一次，這個改動有沒有破壞這一點。

## 1. 先查現況

- 範本是 `kubejs/data/egsf/gateways/ch4_dead_king.json`，新的門從它複製，不要從頭寫。
- 改任何一波前，先讀那個門目前的波次和 `rules`，以及 `kubejs/server_scripts/eg_gateways.js` 的人數分門（`gateWarrantSuffix`、`GATE_WARRANTS`）與 Boss 血量上限（`GATE_SELF_SCALING`）。
- 任務裡交回的貨幣（目前是 `invmod:rift_flux`）用 `grep -n 'rift_flux' config/ftbquests/quests/chapters/*.snbt` 算出一章總共要多少，門掉的量要夠用。

## 2. 設計波次

- **每一波考一個職業**：成群的近戰怪讓前鋒卡位，遠程怪（骷髏、流髑）讓銃士優先處理，女巫這類「看得到的魔法威脅」交給奧術師。魔法和無視護甲的敵人要克制，那是 RC 讓前鋒崩潰的原因。
- **不要放會飛的怪**（幻翼、惱鬼、龍）：`leash_range` 會一直把牠們拉回去。會飛的 Boss 由 script 在門外召喚，不放進波次。
- **不要放會爬牆的怪**（蜘蛛）：防線會失去意義。
- **Apotheosis 的 Boss 先用探針生成一次**：`apotheosis:overworld/stray` 會騎一隻蜘蛛，`createBoss` 回傳的是蜘蛛，等於把會爬牆的怪放進門裡（2026-12-11 踩到）。Boss 的稀有度由它自己的 `min_rarity`～`max_rarity` 決定，門不能指定。
- **怕太陽的不死族一定要戴頭盔**（殭屍、骷髏、流髑等），寫法見 `VERIFIED_FORMATS.md`。玩家可能白天開門，沒戴的話一出門就被燒。
- **時限**：`max_wave_time` 到了還沒清完，門就失敗。怪變多時時限要一起拉長；逾時太常發生，先調時限，不要先砍怪。
- **自訂名稱**：用 `CustomName` 加翻譯鍵，`desc` 用同一個鍵；新的鍵加進 `kubejs/assets/egsf/lang/zh_tw.json` 和 `en_us.json`。門自己的名稱鍵是 ID 把 `:` 換成 `.`。

## 3. 人數縮放

- 每張討伐令有三道門：`<id>.json` 是單人版，也是唯一要手改的檔案；`<id>_squad.json`（2–3 人）和 `<id>_full.json`（4 人以上）由 `python3 scripts/build_gateway_variants.py` 產生，數量 2 隻以上的怪和獎勵 ×1.5／×2，有加量的那一波時限 ×1.25／×1.5；`gateways:loot_table` 獎勵的 `rolls` 也照同樣倍率（1 → 2）。改完單人版一定要重跑，`--check` 可以確認產生的檔案沒過期。新的討伐令加進 script 的 `BASE_GATES`、`eg_gateways.js` 的 `GATE_WARRANTS`，並在兩個語言檔補 `_squad`、`_full` 的名稱。
- 小怪的血量不再依人數加乘（2026-12-08 起），人多靠怪變多。只有 1 隻的怪（Boss、龍的使者）三道門都一樣。
- 放進新的 Boss 前，先反編譯它的 `finalizeSpawn`，看它是不是自己就會依人數加血（死者之王會）。會的話，把它的 entity ID 加進 `GATE_SELF_SCALING`，不然血量會被乘兩次。
- 反編譯用 `python3 scripts/find_in_jars.py --javap <class> --mod <mod> --code`，找 `getPlayers`、`MULTIPLY_TOTAL`、`m_21153_`（`setHealth`）這類呼叫。

## 4. 用任務發門

- 任務不直接發珍珠，改用 command reward 執行 `egsf_warrant <id>`（`elevate_perms: true`、`team_reward: true`），由 `eg_gateways.js` 數領取當下隊伍在線的人數，發對應的那道門。整隊只有一張，逼大家打同一道門。
- 每一道門都要有一個 `can_repeat: true` 的「重新申請」任務，付一點代價再領一張。打輸時珍珠會消失，沒有這個任務就會卡關。
- 任務文案照 `/quest` skill 寫：要告訴玩家找平坦空地、用牆圍起來、每一波有時限、打輸怎麼辦。
- 新的門不能有合成配方：`eg_gateways.js` 已經移除整個 `gateways` namespace 的配方，自訂的門也不要另外加配方。

## 5. 本機驗證

照 `/kubejs` skill 第 4 步啟動 dedicated server，再確認：

- `latest.log` 的 `Registered N gateways.` 比改之前多了新的門。數字沒變代表 JSON 讀不到，通常是 JSON 語法或欄位型別錯了。
- `logs/kubejs/server.log` 沒有 `egsf_warrant error` 或 `Gate boss cap error`。

**這一步只證明門讀得到。** 怪在哪裡生成、會不會被拉回、手感如何，都要靠遊戲內測試。

## 6. 交給 Project Maintainer 測試

用 `/smoke` 一起測，或在 PR 說明寫測試步驟：

- 怎麼快速到達：用 `/ftbquests change_progress` 完成前置任務；也可以用 `/open_gateway <pos> <門的 ID> <玩家>` 不經任務直接開門。
- 每一波要看什麼：生成位置、拉回、自訂名稱與裝備、Boss 的血量、每波掉的貨幣數量。
- 故意讓一波逾時，確認門失敗、珍珠消失，再用「重新申請」拿到新的一張。
- 多人時看 server log 的 `Warrant egsf:<門> for <玩家> (N online)`，確認人數和發的門對得上。

Yoi 在遊戲裡確認後，把新確認的格式從 `VERIFIED_FORMATS.md` 的「只從 jar 反編譯確認」移到已確認的清單，附日期。
