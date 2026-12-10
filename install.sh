#!/usr/bin/env bash
set -euo pipefail
source_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
config_home=${XDG_CONFIG_HOME:-$HOME/.config}
data_home=${XDG_DATA_HOME:-$HOME/.local/share}
install_dir=$data_home/cachysaver
config_dir=$config_home/cachysaver
bin_home=$HOME/.local/bin
mkdir -p "$install_dir/bin" "$install_dir/branding" "$config_dir/branding" "$bin_home"
for name in cachysaver cachysaver-config cachysaver-effects cachysaver-pick-terminal cachysaver-render; do
  install -m 755 "$source_dir/bin/$name" "$install_dir/bin/$name"
done
install -m 644 "$source_dir/branding/screensaver.txt" "$install_dir/branding/screensaver.txt"
if [[ ! -e $config_dir/config.toml ]]; then install -m 644 "$source_dir/cachysaver.toml.example" "$config_dir/config.toml"; fi
if [[ ! -e $config_dir/branding/screensaver.txt ]]; then install -m 644 "$source_dir/branding/screensaver.txt" "$config_dir/branding/screensaver.txt"; fi
if [[ -e $bin_home/cachysaver && ! -L $bin_home/cachysaver ]]; then
  echo "cachysaver: $bin_home/cachysaver exists and is not a symlink" >&2; exit 2
fi
ln -sfn "$install_dir/bin/cachysaver" "$bin_home/cachysaver"
if ! command -v tte >/dev/null; then echo 'Install TTE: paru -S python-terminaltexteffects (or uv tool install terminaltexteffects)'; fi
if ! command -v swayidle >/dev/null; then echo 'Install swayidle: sudo pacman -S swayidle'; fi
integrate=false
case ${1:-} in
  --integrate) integrate=true ;;
  '') if [[ -t 0 ]]; then read -r -p 'Add swayidle autostart to niri? [y/N] ' answer; [[ ${answer,,} == y || ${answer,,} == yes ]] && integrate=true; fi ;;
  *) echo 'usage: ./install.sh [--integrate]' >&2; exit 2 ;;
esac
if $integrate; then
  command -v swayidle >/dev/null || { echo 'cachysaver: swayidle missing; integration skipped' >&2; exit 2; }
  timeout=$("$install_dir/bin/cachysaver-config" dump | tr '\0' '\n' | head -1)
  mkdir -p "$config_home/swayidle" "$config_home/niri"
  printf "timeout %s 'cachysaver' resume 'cachysaver --stop'\n" "$timeout" > "$config_home/swayidle/cachysaver.conf"
  niri_config=$config_home/niri/config.kdl
  touch "$niri_config"
  if ! grep -q 'BEGIN CACHYSAVER AUTOSTART' "$niri_config"; then
    {
      echo '// BEGIN CACHYSAVER AUTOSTART'
      printf 'spawn-at-startup "swayidle" "-C" "%s"\n' "$config_home/swayidle/cachysaver.conf"
      echo '// END CACHYSAVER AUTOSTART'
    } >> "$niri_config"
  fi
  echo 'swayidle autostart added; log out and back in to activate.'
fi
echo "CachySaver installed. Add the niri window rule from $source_dir/config/niri-window-rule.kdl.example to $config_home/niri/config.kdl."
