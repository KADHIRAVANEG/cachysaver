-- Exercise the real widget callbacks with fixed and older helper responses.
local calls, outputs, tooltip = {}, {}, ""
barWidget = {
  setGlyph = function() end,
  setText = function() end,
  setGlyphColor = function() end,
  setTooltip = function(value) tooltip = value end,
}
noctalia = {
  getConfig = function() return nil end,
  setUpdateInterval = function() end,
  runAsync = function(command, callback)
    local arg = command[2]
    calls[#calls + 1] = arg
    callback(outputs[arg] or { exitCode = 2, stdout = "" })
  end,
}
assert(loadfile("noctalia/widget.luau"))()

outputs["--widget-capability"] = { exitCode = 2, stdout = "" }
outputs["--enabled"] = { exitCode = 0, stdout = "enabled\n" }
update()
onClick()
assert(#calls == 2 and calls[1] == "--widget-capability" and calls[2] == "--widget-capability")
assert(tooltip:find("Update CachySaver", 1, true))

outputs["--widget-capability"] = { exitCode = 1, stdout = "" }
onClick()
assert(#calls == 3 and calls[3] == "--widget-capability")

outputs["--widget-capability"] = { exitCode = 0, stdout = "cachysaver-noctalia-safe-v1\n" }
onClick()
assert(calls[#calls] == "--widget-capability")

outputs["--widget-capability"] = { exitCode = 0, stdout = "cachysaver-noctalia-safe-v2\n" }
onClick()
assert(calls[#calls] == "--widget-capability")

outputs["--widget-capability"] = { exitCode = 0, stdout = "cachysaver-noctalia-safe-v4\n" }
update()
assert(calls[#calls - 1] == "--enabled")
onClick()
assert(calls[#calls - 3] == "--disable")

outputs["--enabled"] = { exitCode = 0, stdout = "disabled\n" }
update()
onClick()
assert(calls[#calls - 3] == "--enable")
outputs["--enabled"] = { exitCode = 0, stdout = "unexpected\n" }
local count = #calls
onClick()
assert(calls[#calls] == "--timeout")
assert(not table.concat(calls, ",", count + 1):find("%-%-disable"))
assert(not table.concat(calls, ",", count + 1):find("%-%-enable,"))
print("Noctalia widget guard: PASS")

-- Opening a new widget with the manifest default must preserve the app's delay.
local field = 180
local saved = 300
local writes = 0
noctalia.getConfig = function() return field end
noctalia.runAsync = function(cmd, callback)
  if cmd[2] == "--timeout" then
    if cmd[3] then
      saved = tonumber(cmd[3])
      writes = writes + 1
    end
    callback({exitCode = 0, stdout = tostring(saved) .. "\n"})
  else
    callback(outputs[cmd[2]])
  end
end
outputs["--enabled"] = {exitCode = 0, stdout = "enabled\n"}
dofile("noctalia/widget.luau")
onConfigChanged()
for _ = 1, 10 do update() end
assert(saved == 300 and writes == 0)
assert(tooltip:find("300 s idle delay", 1, true))
field = 240
update()
onConfigChanged()
assert(saved == 240 and writes == 1)
print("Widget startup preserves 300 seconds and applies an explicit edit: PASS")
for _, invalid in ipairs({0, -1, 86401, 2.5, "300"}) do
  field = invalid
  update()
  onConfigChanged()
end
assert(saved == 240 and writes == 1)
for _, boundary in ipairs({1, 86400}) do
  field = boundary
  update()
  assert(saved == boundary)
end
assert(writes == 3)
print("Widget timeout rejects invalid values and accepts both boundaries: PASS")
