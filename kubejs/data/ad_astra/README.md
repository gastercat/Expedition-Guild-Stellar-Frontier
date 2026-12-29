# Ad Astra：火箭收哪些燃料

2026-12-29 Project Maintainer 決定：柴油會在引擎的冷卻管裡結焦，要先精煉成 RP-1（`egsf:rp1`）才能飛。

`tags/fluids/tier_1_rocket_fuel.json` 與 `tier_2_rocket_fuel.json` 用 `replace: true` 換掉原本的 `#ad_astra:fuel`（柴油、生質柴油、Ad Astra 的燃料與低溫燃料都在裡面），只留 RP-1。三、四階火箭還沒動，章節也還沒開放。

之後的燃料（Ch7 的返航燃料組、Ch8 的甲烷）加在這裡，路線表在 `docs/design/12_EGSF_Chapter_Content.md` §3「燃料」。
