local running = false

local function paint()
  barWidget.setGlyph(running and "player-stop" or "sparkles")
  barWidget.setText("Saver")
  barWidget.setTooltip(running and "Stop CachySaver" or "Start CachySaver")
  barWidget.setColor(running and "primary" or "on_surface")
end

local function refresh()
  noctalia.runAsync({ "cachysaver", "--status" }, function(result)
    running = result.exitCode == 0 and string.find(result.stdout or "", "running", 1, true) ~= nil
    paint()
  end)
end

function update()
  noctalia.setUpdateInterval(2000)
  refresh()
end

function onClick()
  if running then
    noctalia.runAsync({ "cachysaver", "--stop" }, function(_) refresh() end)
  else
    noctalia.runAsync("cachysaver >/dev/null 2>&1 &", function(_) refresh() end)
  end
end

function onIpc(event, _payload)
  if event == "refresh" then refresh() end
  if event == "toggle" then onClick() end
end
