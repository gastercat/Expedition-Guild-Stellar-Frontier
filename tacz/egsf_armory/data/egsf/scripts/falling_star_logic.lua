-- 墜星 (docs/design/11 §9). One 軌道星核 is one item but a whole beam: 120 shots.
-- TaCZ takes one item for one shot, so the reload is written here. Only whole
-- cores are loaded: with three and a half inside there is room for none.
-- Based on tacz:hk_mk23_logic for the order of a reload.
local M = {}
local PER_CORE = 120
local COOLDOWN = 900              -- ticks from as hot as it gets to cold
local FEED, DONE = 3500, 4000     -- milliseconds, as reload in falling_star_data.json

function M.start_reload(api)
    if api:getNeededAmmoAmount() < PER_CORE or not api:hasAmmoToConsume() then
        return false
    end
    api:cacheScriptData({ loaded = false })
    return true
end

function M.tick_reload(api)
    local cache = api:getCachedScriptData()
    if cache == nil then           -- another gun was in the hand when it started
        return NOT_RELOADING, -1
    end
    local time = api:getReloadTime()
    if time < FEED then
        return EMPTY_RELOAD_FEEDING, FEED - time
    end
    if not cache.loaded then
        local cores = math.floor(api:getNeededAmmoAmount() / PER_CORE)
        if cores > 0 and api:isReloadingNeedConsumeAmmo() then
            cores = api:consumeAmmoFromPlayer(cores)
        end
        api:putAmmoInMagazine(cores * PER_CORE)
        cache.loaded = true
        api:cacheScriptData(cache)
    end
    if time < DONE then
        return EMPTY_RELOAD_FINISHING, DONE - time
    end
    return NOT_RELOADING, -1
end

-- By the same amount every tick, so that 45 seconds are 45 seconds. TaCZ's own
-- cooling gets faster the longer one waits. In the bag inventory_cooling_per_tick
-- does it, with the same number (scripts/art/build_falling_star_gun.py). Not
-- while it fires: TaCZ really shoots about 17 times a second, not 20, so it would
-- cool as it goes and never overheat.
function M.tick_heat(api, heatTimestamp)
    local heat = api:getHeatAmount()
    if heat <= 0 or api:getCurrentTimestamp() - heatTimestamp < 300 then
        return
    end
    heat = math.max(0, heat - api:getHeatMax() / COOLDOWN)
    api:setHeatAmount(heat)
    if heat <= 0 then
        api:setOverheatLocked(false)
    end
end

return M
