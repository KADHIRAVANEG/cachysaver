--!nonstrict
-- Independent ASCII text effects, one animated layer per output.
noctalia.setUpdateInterval(90)

local glyphs = {
  C = {" #### ", "#    #", "#     ", "#     ", "#     ", "#    #", " #### "},
  A = {"  ##  ", " #  # ", "#    #", "######", "#    #", "#    #", "#    #"},
  H = {"#    #", "#    #", "#    #", "######", "#    #", "#    #", "#    #"},
  Y = {"#    #", " #  # ", "  ##  ", "  ##  ", "  ##  ", "  ##  ", "  ##  "},
  O = {" #### ", "#    #", "#    #", "#    #", "#    #", "#    #", " #### "},
  S = {" #####", "#     ", "#     ", " #### ", "     #", "     #", "##### "},
}

local function buildLogo()
  local rows = {}
  for row = 1, 7 do
    local parts = {}
    for letter in string.gmatch("CACHYOS", ".") do
      parts[#parts + 1] = glyphs[letter][row]
    end
    rows[row] = table.concat(parts, "  ")
  end
  return rows
end

local logo = buildLogo()
local width = #logo[1]
local output = layer.outputName() or "default"
local seed = 0
for i = 1, #output do seed = seed + output:byte(i) * i end
local tick = 0
local palette = { cyan = "#79dce7", green = "#9ece6a", amber = "#e0af68" }
local noise = {".", ":", "+", "*", "|", "/"}

-- This local hash gives each monitor a stable but different pattern.
local function chance(row, col, salt)
  local n = (row * 149 + col * 317 + salt * 811 + seed * 43) % 997
  return n / 997
end

local function effectAt(row, col, ch, effect, phase)
  if ch == " " then return " " end
  local progress = phase / 80
  if effect == 0 then -- scan in, character by character
    return col / width < progress and ch or " "
  elseif effect == 1 then -- digital rain resolves into the logo
    local head = math.floor(progress * 13) - (col % 8)
    if row > head then return " " end
    if row == head then return noise[(col + tick) % #noise + 1] end
    return ch
  elseif effect == 2 then -- random dissolve and reassembly
    local threshold = progress < .5 and progress * 2 or (1 - progress) * 2
    return chance(row, col, 7) > threshold and ch or noise[(row + col + tick) % #noise + 1]
  else -- waves that briefly break the letter edges
    local stripe = (row * 3 + math.floor(phase / 3) + seed) % 18
    if stripe < 2 and chance(row, col, tick) < .35 then
      return noise[(col + tick) % #noise + 1]
    end
    return ch
  end
end

local function renderLogo(effect, phase)
  local rows = {}
  for row, source in ipairs(logo) do
    local chars = {}
    for col = 1, #source do
      chars[col] = effectAt(row, col, source:sub(col, col), effect, phase)
    end
    rows[row] = table.concat(chars)
  end
  return table.concat(rows, "\n")
end

function update()
  tick = tick + 1
  local effect = math.floor((tick - 1) / 80) % 4
  local phase = (tick - 1) % 80
  local accent = palette[noctalia.getConfig("accent")] or palette.cyan
  local logoText = renderLogo(effect, phase)
  local effectName = ({"ASSEMBLE", "DIGITAL RAIN", "DISSOLVE", "SIGNAL WAVE"})[effect + 1]
  layer.render(ui.column({ fill = "#05070a", flexGrow = 1, align = "center", justify = "center", gap = 25 }, {
    ui.label({ text = "· · ·  S C R E E N S A V E R  · · ·", fontFamily = "monospace", fontSize = 14, color = "#587077", textAlign = "center" }),
    ui.label({ text = logoText, fontFamily = "monospace", fontSize = 23, color = accent, textAlign = "center" }),
    ui.label({ text = effectName .. "  /  " .. os.date("%H:%M"), fontFamily = "monospace", fontSize = 17, color = "#b5c7ca", textAlign = "center" }),
    ui.label({ text = "MOVE OR PRESS A KEY TO RETURN", fontFamily = "monospace", fontSize = 12, color = "#587077", textAlign = "center" }),
  }))
end

update()
