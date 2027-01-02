-- 弧矢 (docs/design/12 §3). One 弧光彈 a shot as a rifle. The marksman's form takes five,
-- or what is left for as much less, and lets all the heat of the gun go with the shot:
-- up to twice the damage. Tried with a probe on the local server 2027-01-02.
local M = {}
local ROUNDS = 5

function M.shoot(api)
    if api:getFireMode() ~= SEMI then
        api:setShotDamageMultiplier(1)
        api:shootOnce(api:isShootingNeedConsumeAmmo())
        return
    end
    local use = math.min(ROUNDS, api:getAmmoCountInMagazine())
    local hot = api:getHeatAmount() / api:getHeatMax()
    api:setShotDamageMultiplier((1 + hot) * use / ROUNDS)
    if api:isShootingNeedConsumeAmmo() and use > 1 then
        api:removeAmmoFromMagazine(use - 1)
    end
    api:shootOnce(api:isShootingNeedConsumeAmmo())
    api:setHeatAmount(0)
    api:setOverheatLocked(false)
end

return M
