local enabled = true

local function paint()
  barWidget.setGlyph("sparkles")
  barWidget.setText("Saver")
  barWidget.setTooltip(enabled and "Automatic screensaver on · click to turn off" or "Automatic screensaver off · click to turn on")
  barWidget.setColor(enabled and "primary" or "on_surface")
end

local function refresh()
  noctalia.runAsync({ "cachysaver", "--enabled" }, function(result)
    enabled = result.exitCode == 0 and string.find(result.stdout or "", "enabled", 1, true) ~= nil
    paint()
  end)
end

function update()
  noctalia.setUpdateInterval(2000)
  refresh()
end

function onClick()
  noctalia.runAsync({ "cachysaver", enabled and "--disable" or "--enable" }, function(_) refresh() end)
end

function onIpc(event, _payload)
  if event == "refresh" then refresh() end
  if event == "toggle" then onClick() end
end
