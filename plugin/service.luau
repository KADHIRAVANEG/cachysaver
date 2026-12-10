--!nonstrict
-- The compositor supplies idle notifications. No polling or extra daemon.
local watchId = nil

local function startWatch()
  if watchId then noctalia.idle.unwatch(watchId) end
  local seconds = tonumber(noctalia.getConfig("timeout")) or 120
  watchId = noctalia.idle.watch(seconds, function(idle)
    if idle then
      noctalia.layer.show("screen")
    else
      noctalia.layer.hide("screen")
    end
  end)
end

startWatch()

function onConfigChanged()
  startWatch()
end

function onIpc(event, _payload)
  if event == "show" then
    noctalia.layer.show("screen")
  elseif event == "hide" then
    noctalia.layer.hide("screen")
  end
end
