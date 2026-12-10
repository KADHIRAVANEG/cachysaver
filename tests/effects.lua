local frames = {}
noctalia = {
  setUpdateInterval = function(ms) assert(ms > 0 and ms <= 200) end,
  getConfig = function(key) assert(key == 'accent'); return 'cyan' end,
}
layer = {
  outputName = function() return 'eDP-1' end,
  render = function(tree) frames[#frames + 1] = tree end,
}
ui = {
  column = function(props, children) return {props = props, children = children} end,
  label = function(props) return props end,
}
dofile('plugin/screen.luau')
for _ = 1, 319 do update() end
assert(#frames == 320)
local names, logos = {}, {}
for _, frame in ipairs(frames) do
  assert(frame.props.fill == '#05070a')
  names[frame.children[3].text:match('^(.-)  /')] = true
  logos[frame.children[2].text] = true
  assert(frame.children[2].text:find('\n'))
end
assert(names['ASSEMBLE'] and names['DIGITAL RAIN'] and names['DISSOLVE'] and names['SIGNAL WAVE'])
local count = 0
for _ in pairs(logos) do count = count + 1 end
assert(count > 30, 'logo should animate across many frames')
print('320 frames, 4 effects, ' .. count .. ' distinct logo frames: PASS')
