--!nonstrict
-- Text effects inspired by Omarchy's ASCII screensaver, rendered by Noctalia.
noctalia.setUpdateInterval(130)

local art = {
  " ██████╗  █████╗  ██████╗██╗  ██╗██╗   ██╗",
  "██╔════╝ ██╔══██╗██╔════╝██║  ██║╚██╗ ██╔╝",
  "██║      ███████║██║     ███████║ ╚████╔╝ ",
  "██║      ██╔══██║██║     ██╔══██║  ╚██╔╝  ",
  "╚██████╗ ██║  ██║╚██████╗██║  ██║   ██║   ",
  " ╚═════╝ ╚═╝  ╚═╝ ╚═════╝╚═╝  ╚═╝   ╚═╝   ",
}
local palette = { cyan = "#79dce7", green = "#9ece6a", amber = "#e0af68" }
local tick = 0

function update()
  tick = tick + 1
  local accent = palette[noctalia.getConfig("accent")] or palette.cyan
  local logo = table.concat(art, "\n")
  local scanner = string.rep("· ", tick % 30) .. "◇" .. string.rep("· ", 29 - tick % 30)
  layer.render(ui.column({ fill = "#070b10", flexGrow = 1, align = "center", justify = "center", gap = 24 }, {
    ui.label({ text = scanner, fontFamily = "monospace", fontSize = 16, color = "#29434a", textAlign = "center" }),
    ui.label({ text = logo, fontFamily = "monospace", fontSize = 25, color = accent, textAlign = "center" }),
    ui.label({ text = os.date("%H:%M"), fontFamily = "monospace", fontSize = 66, color = "#e4f6f6", textAlign = "center" }),
    ui.label({ text = "C A C H Y O S   /   S C R E E N S A V E R", fontFamily = "monospace", fontSize = 14, color = "#658086", textAlign = "center" }),
    ui.label({ text = scanner, fontFamily = "monospace", fontSize = 16, color = "#29434a", textAlign = "center" }),
  }))
end

update()
