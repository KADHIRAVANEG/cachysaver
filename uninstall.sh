#!/usr/bin/env bash
set -euo pipefail
config_home=${XDG_CONFIG_HOME:-$HOME/.config}
data_home=${XDG_DATA_HOME:-$HOME/.local/share}
install_dir=$data_home/cachysaver
link=$HOME/.local/bin/cachysaver
if [[ -L $link && $(readlink "$link") == "$install_dir/bin/cachysaver" ]]; then unlink "$link"; fi
for name in cachysaver cachysaver-brand cachysaver-config cachysaver-effects cachysaver-pick-terminal cachysaver-render; do
  [[ ! -e $install_dir/bin/$name ]] || unlink "$install_dir/bin/$name"
done
[[ ! -e $install_dir/branding/screensaver.txt ]] || unlink "$install_dir/branding/screensaver.txt"
rmdir "$install_dir/bin" "$install_dir/branding" "$install_dir" 2>/dev/null || true
[[ ! -e $config_home/swayidle/cachysaver.conf ]] || unlink "$config_home/swayidle/cachysaver.conf"
niri_config=$config_home/niri/config.kdl
if [[ -f $niri_config ]] && grep -q 'BEGIN CACHYSAVER AUTOSTART' "$niri_config"; then
  tmp=$(mktemp)
  awk '/\/\/ BEGIN CACHYSAVER AUTOSTART/{skip=1; next} /\/\/ END CACHYSAVER AUTOSTART/{skip=0; next} !skip{print}' "$niri_config" > "$tmp"
  cat "$tmp" > "$niri_config"
  unlink "$tmp"
fi
echo "CachySaver removed. Your personal $config_home/cachysaver settings and branding remain."
