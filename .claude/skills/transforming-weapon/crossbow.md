# 落日（TaCZ 的槍）

[`/transforming-weapon`](SKILL.md) 的附檔，只在改落日、箭匣或它的模型時讀。共用的規則與驗證方法在 `SKILL.md`。

落日是 TaCZ 的槍（Project Maintainer 2026-12-20 定，傷害與 40 格射程試玩後定案）：

- 變形先播在我們自己的物品 `egsf:triform_crossbow` 上，15 tick 後由 `sbArm()` 換成 `tacz:modern_kinetic_gun`（`GunId` 是 `egsf:setting_sun`），兩者長得一樣。NBT 整份帶著走，剩幾發箭、裝哪個箭匣，換去別的型態再回來都還在。
- 判斷「是不是落日」一律用 `vfId()`／`global.EG_FORM_ID`，不要直接比物品 ID：所有 TaCZ 的槍都是同一個物品。冷卻也是，所以換到落日不上 3 秒鎖。
- 模型由 `scripts/art/build_setting_sun_gun.py` 從 `FORMS['crossbow']` 轉出來，骨架、動畫、狀態機與音效用 Helldivers 槍包的 CB-9，缺了那個槍包就不能動。改了弩的外觀，兩支 script 都要重跑。
- 技能是擴充彈匣那一格的箭匣：沒裝是 5 發爆裂箭，釘箭匣 3 發、擴充箭匣 8 發，強化版是 5 發與 12 發（`eg_tacz_mags.js` 的 `CASE_UPGRADES`）。破甲箭匣 5 發，不爆炸、疊破甲（`SK_PIERCE`）。擴容等級 1–3 已經用完，新箭匣只能用 3、5、8、12 發。判斷用 `IGun#getAttachmentId`。箭匣在軍需處賣（`scripts/build_contracts.py`）。
- 爆炸自己算（`sbBlast`），不用 TaCZ 或原版的 explosion，才不會破壞方塊或傷到隊友與寵物。範圍量到怪的邊緣，不是中心。
- 瞄準鏡立在 `sight_folded` 的墊高座上，才不會被箭匣擋住；沒裝鏡時顯示 `sight` 的準星。這兩根骨骼由 TaCZ 自動切換。
- 換彈不吃子彈：槍的 data 寫 `"reload": {"infinite": true}`。
- 變形時弩是平放的，拿法寫在 `FLAT`，由 `flat_display()` 從直立慢慢轉過去。第一人稱轉向時要往下沉，否則會掃過準心。
- R 同時是換彈與輪盤：拿著落日時點一下只換彈，按住 5 tick 以上才開輪盤。
