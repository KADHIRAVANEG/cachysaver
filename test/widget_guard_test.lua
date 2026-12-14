-- Exercise the real widget callbacks with fixed and older helper responses.
local calls, outputs, tooltip = {}, {}, ""
barWidget = {
  setGlyph = function() end,
  setText = function() end,
  setGlyphColor = function() end,
  setTooltip = function(value) tooltip = value end,
}
noctalia = {
  setUpdateInterval = function() end,
  runAsync = function(command, callback)
    local arg = command[2]
    calls[#calls + 1] = arg
    callback(outputs[arg] or { exitCode = 2, stdout = "" })
  end,
}
assert(loadfile("noctalia/widget.luau"))()

outputs["--noctalia-ready"] = { exitCode = 2, stdout = "" }
outputs["--enabled"] = { exitCode = 0, stdout = "enabled\n" }
update()
onClick()
assert(#calls == 2 and calls[1] == "--noctalia-ready" and calls[2] == "--noctalia-ready")
assert(tooltip:find("Update CachySaver", 1, true))

outputs["--noctalia-ready"] = { exitCode = 1, stdout = "" }
onClick()
assert(#calls == 3 and calls[3] == "--noctalia-ready")

outputs["--noctalia-ready"] = { exitCode = 0, stdout = "cachysaver-noctalia-safe-v1\n" }
onClick()
assert(calls[#calls] == "--noctalia-ready")

outputs["--noctalia-ready"] = { exitCode = 0, stdout = "cachysaver-noctalia-safe-v2\n" }
onClick()
assert(calls[#calls] == "--noctalia-ready")

outputs["--noctalia-ready"] = { exitCode = 0, stdout = "cachysaver-noctalia-safe-v3\n" }
update()
assert(calls[#calls] == "--enabled")
onClick()
assert(calls[#calls - 2] == "--disable")

outputs["--enabled"] = { exitCode = 0, stdout = "disabled\n" }
update()
onClick()
assert(calls[#calls - 2] == "--enable")
outputs["--enabled"] = { exitCode = 0, stdout = "unexpected\n" }
local count = #calls
onClick()
assert(calls[#calls] == "--enabled" or calls[#calls] == "--noctalia-ready")
assert(not table.concat(calls, ",", count + 1):find("%-%-disable"))
assert(not table.concat(calls, ",", count + 1):find("%-%-enable,"))
print("Noctalia widget guard: PASS")
