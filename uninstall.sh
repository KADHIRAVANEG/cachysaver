#!/usr/bin/env bash
set -euo pipefail
config_home=${XDG_CONFIG_HOME:-$HOME/.config}
data_home=${XDG_DATA_HOME:-$HOME/.local/share}
install_dir=$data_home/cachysaver
link=$HOME/.local/bin/cachysaver
if [[ -e $config_home/cachysaver/noctalia-integration ]]; then
  "$install_dir/bin/cachysaver-noctalia" off || { echo "Could not disable the Noctalia idle action. Restore Noctalia access and retry uninstall." >&2; exit 1; }
  unlink "$config_home/cachysaver/noctalia-integration"
fi
if [[ -L $link && $(readlink "$link") == "$install_dir/bin/cachysaver" ]]; then unlink "$link"; fi
for name in cachysaver cachysaver-update cachysaver-banner cachysaver-brand cachysaver-config cachysaver-motion cachysaver-effects cachysaver-halo cachysaver-tide cachysaver-noctalia cachysaver-pick-terminal cachysaver-render; do
  [[ ! -e $install_dir/bin/$name ]] || unlink "$install_dir/bin/$name"
done
[[ ! -e $install_dir/branding/screensaver.txt ]] || unlink "$install_dir/branding/screensaver.txt"
[[ ! -e $install_dir/branding/installer-logo.txt ]] || unlink "$install_dir/branding/installer-logo.txt"
[[ ! -e $install_dir/fonts/delta.flf ]] || unlink "$install_dir/fonts/delta.flf"
[[ ! -e $install_dir/assets/car-sprite.txt ]] || unlink "$install_dir/assets/car-sprite.txt"
rmdir "$install_dir/bin" "$install_dir/branding" "$install_dir/fonts" "$install_dir/assets" "$install_dir" 2>/dev/null || true
[[ ! -e $data_home/man/man1/cachysaver.1 ]] || unlink "$data_home/man/man1/cachysaver.1"
widget_dir=$data_home/noctalia/plugins/cachysaver
if [[ -f $widget_dir/plugin.toml ]] && grep -Eq '^id = "(cachyos|kadhiravaneg)/cachysaver"$' "$widget_dir/plugin.toml"; then
  if command -v noctalia >/dev/null; then
    noctalia msg plugins disable cachyos/cachysaver >/dev/null 2>&1 || true
    noctalia msg plugins disable kadhiravaneg/cachysaver >/dev/null 2>&1 || true
  fi
  unlink "$widget_dir/plugin.toml"
  [[ ! -e $widget_dir/widget.luau ]] || unlink "$widget_dir/widget.luau"
  rmdir "$widget_dir" 2>/dev/null || true
fi
[[ ! -e $config_home/swayidle/cachysaver.conf ]] || unlink "$config_home/swayidle/cachysaver.conf"
niri_config=$config_home/niri/config.kdl
if [[ -f $niri_config ]] && grep -q 'BEGIN CACHYSAVER AUTOSTART' "$niri_config"; then
  tmp=$(mktemp)
  awk '/\/\/ BEGIN CACHYSAVER AUTOSTART/{skip=1; next} /\/\/ END CACHYSAVER AUTOSTART/{skip=0; next} !skip{print}' "$niri_config" > "$tmp"
  cat "$tmp" > "$niri_config"
  unlink "$tmp"
fi
if [[ -f $niri_config ]] && grep -q '^// BEGIN CACHYSAVER FULLSCREEN$' "$niri_config"; then
  tmp=$(mktemp)
  awk '/^\/\/ BEGIN CACHYSAVER FULLSCREEN$/{skip=1; next} /^\/\/ END CACHYSAVER FULLSCREEN$/{skip=0; next} !skip{print}' "$niri_config" > "$tmp"
  cat "$tmp" > "$niri_config"
  unlink "$tmp"
fi
echo "CachySaver removed. Your personal $config_home/cachysaver settings and branding remain."
