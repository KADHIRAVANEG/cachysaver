#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
temp=$(mktemp -d)
trap 'rm -rf -- "$temp"' EXIT
git archive v0.12.3 bin branding | tar -x -C "$temp"
mkdir -p "$temp/config/cachysaver" "$temp/runtime" "$temp/stubs"
touch "$temp/config/cachysaver/noctalia-integration"
export XDG_CONFIG_HOME="$temp/config" XDG_RUNTIME_DIR="$temp/runtime" CACHY_TEST_LOG="$temp/launched"
for name in noctalia tte kitty foot alacritty niri; do
  printf '%s\n' '#!/bin/sh' 'echo invoked >> "$CACHY_TEST_LOG"' > "$temp/stubs/$name"
  chmod +x "$temp/stubs/$name"
done
export PATH="$temp/bin:$temp/stubs:$PATH"
lua - <<'LUA'
barWidget = {setGlyph=function() end,setText=function() end,setGlyphColor=function() end,setTooltip=function() end}
noctalia = {getConfig=function() return nil end,setUpdateInterval=function() end,runAsync=function(cmd,cb)
  assert(cmd[1]=="cachysaver" and cmd[2]=="--widget-capability")
  local p=assert(io.popen("cachysaver --widget-capability 2>/dev/null"))
  local out=p:read("*a")
  local ok,_,status=p:close()
  assert(not ok and status==2)
  cb({exitCode=status,stdout=out})
end}
dofile("noctalia/widget.luau")
for i=1,10 do update(); onClick(); onIpc("toggle") end
LUA
test ! -e "$CACHY_TEST_LOG"
echo 'v0.12.3 widget polling and toggles: PASS'
