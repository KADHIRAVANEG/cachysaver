#!/usr/bin/env bash
set -euo pipefail
source_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
config_home=${XDG_CONFIG_HOME:-$HOME/.config}
data_home=${XDG_DATA_HOME:-$HOME/.local/share}
install_dir=$data_home/cachysaver
config_dir=$config_home/cachysaver
bin_home=$HOME/.local/bin
integrate=false
rebrand=false
requested_name=''
requested_font=''
requested_terminal_font=''
install_widget=false
preview_choice=ask
while (( $# )); do
  case $1 in
    --integrate) integrate=true; shift ;;
    --rebrand) rebrand=true; shift ;;
    --name) requested_name=${2:?name required}; rebrand=true; shift 2 ;;
    --font) requested_font=${2:?font required}; rebrand=true; shift 2 ;;
    --terminal-font) requested_terminal_font=${2:?font family required}; rebrand=true; shift 2 ;;
    --widget) install_widget=true; shift ;;
    --preview) preview_choice=yes; shift ;;
    --no-preview) preview_choice=no; shift ;;
    *) echo 'usage: ./install.sh [--integrate] [--widget] [--preview|--no-preview] [--rebrand] [--name NAME] [--font FIGLET_FONT] [--terminal-font FAMILY]' >&2; exit 2 ;;
  esac
done
# Keep package installation explicit and run the per-user installer unprivileged.
if (( EUID == 0 )); then
  echo 'Run ./install.sh as your normal user. It requests sudo for system packages.' >&2
  exit 2
fi
confirm_install() {
  local answer
  [[ -t 0 ]] || { echo "Missing dependencies: $*. Run the installer interactively to approve installation." >&2; return 1; }
  read -r -p "Install missing dependencies ($*)? [y/N] " answer
  [[ ${answer,,} == y || ${answer,,} == yes ]]
}
install_packages() {
  command -v pacman >/dev/null || { echo "Install these packages with your distribution's package manager: $*" >&2; exit 2; }
  confirm_install "$*" || { echo 'Dependency installation declined.' >&2; exit 2; }
  command -v sudo >/dev/null || { echo 'Install sudo first, then rerun this installer.' >&2; exit 2; }
  sudo pacman -S --needed "$@"
}
packages=()
for pair in python:python flock:util-linux jq:jq niri:niri; do
  command -v "${pair%%:*}" >/dev/null || packages+=("${pair#*:}")
done
if ! command -v kitty >/dev/null && ! command -v foot >/dev/null && ! command -v alacritty >/dev/null; then packages+=(kitty); fi
if $integrate && ! $install_widget && ! command -v swayidle >/dev/null; then packages+=(swayidle); fi
if ! command -v figlet >/dev/null && ! command -v pyfiglet >/dev/null; then packages+=(figlet); fi
if ! command -v tte >/dev/null && ! command -v uv >/dev/null; then packages+=(uv); fi
if (( ${#packages[@]} )); then install_packages "${packages[@]}"; fi
python -c 'import sys; assert sys.version_info >= (3, 11), "Python 3.11 or newer is required"'
if ! command -v tte >/dev/null; then
  confirm_install 'TerminalTextEffects using uv (user installation)' || exit 2
  uv tool install terminaltexteffects
  export PATH="$HOME/.local/bin:$PATH"
  command -v tte >/dev/null || { echo 'tte is still unavailable. Add the uv tool bin directory to PATH.' >&2; exit 2; }
fi
if $install_widget && ! command -v noctalia >/dev/null; then
  echo 'Install and start Noctalia v5 with plugin API 24 before using --widget. See https://docs.noctalia.dev/' >&2
  exit 2
fi
"$source_dir/bin/cachysaver-banner"
color_output=false
if [[ -t 1 && ${TERM:-dumb} != dumb && -z ${NO_COLOR:-} ]]; then color_output=true; fi
section() {
  if $color_output; then
    printf '\n\033[1;38;2;100;164;255m◆ %s\033[0m\n' "$1"
  else
    printf '\n%s\n' "$1"
  fi
}
mkdir -p "$install_dir/bin" "$install_dir/branding" "$install_dir/fonts" "$install_dir/assets" "$config_dir/branding" "$bin_home"
for name in cachysaver cachysaver-update cachysaver-banner cachysaver-brand cachysaver-config cachysaver-motion cachysaver-effects cachysaver-halo cachysaver-tide cachysaver-noctalia cachysaver-pick-terminal cachysaver-render; do
  install -m 755 "$source_dir/bin/$name" "$install_dir/bin/$name"
done
install -m 644 "$source_dir/branding/screensaver.txt" "$install_dir/branding/screensaver.txt"
install -m 644 "$source_dir/branding/installer-logo.txt" "$install_dir/branding/installer-logo.txt"
install -m 644 "$source_dir/fonts/delta.flf" "$install_dir/fonts/delta.flf"
install -m 644 "$source_dir/assets/car-sprite.txt" "$install_dir/assets/car-sprite.txt"
mkdir -p "$data_home/man/man1"
install -m 644 "$source_dir/man/cachysaver.1" "$data_home/man/man1/cachysaver.1"
first_install=false
if [[ ! -e $config_dir/config.toml ]]; then
  install -m 644 "$source_dir/cachysaver.toml.example" "$config_dir/config.toml"
  first_install=true
  touch -- "$config_dir/disabled"
fi
if [[ ! -e $config_dir/branding/screensaver.txt ]]; then install -m 644 "$source_dir/branding/screensaver.txt" "$config_dir/branding/screensaver.txt"; fi
if [[ -e $bin_home/cachysaver && ! -L $bin_home/cachysaver ]]; then
  echo "cachysaver: $bin_home/cachysaver exists and is not a symlink" >&2; exit 2
fi
ln -sfn "$install_dir/bin/cachysaver" "$bin_home/cachysaver"
if $first_install || $rebrand; then
  section 'YOUR WORDMARK'
  mapfile -d '' -t cfg < <("$install_dir/bin/cachysaver-config" dump)
  display_name=${requested_name:-${cfg[10]}}
  logo_font=${requested_font:-${cfg[11]}}
  terminal_font=${requested_terminal_font:-${cfg[8]}}
  if [[ -t 0 ]]; then
    if [[ -z $requested_name ]]; then read -r -p "Display name [$display_name]: " answer; display_name=${answer:-$display_name}; fi
    if [[ -z $requested_font ]]; then read -r -p "ASCII font [$logo_font]: " answer; logo_font=${answer:-$logo_font}; fi
    if [[ -z $requested_terminal_font ]]; then read -r -p "Terminal font [$terminal_font]: " answer; terminal_font=${answer:-$terminal_font}; fi
  fi
  temp_art=$(mktemp "$config_dir/branding/.screensaver.XXXXXX")
  if ! "$install_dir/bin/cachysaver-brand" "$display_name" "$logo_font" > "$temp_art"; then
    unlink "$temp_art"
    exit 2
  fi
  mv "$temp_art" "$config_dir/branding/screensaver.txt"
  python - "$config_dir/config.toml" "$display_name" "$logo_font" "$terminal_font" <<'PY'
import json, re, sys
from pathlib import Path
path = Path(sys.argv[1])
content = path.read_text()
for key, value in zip(('display_name', 'logo_font', 'font_family'), sys.argv[2:]):
    line = f'{key} = {json.dumps(value)}'
    pattern = rf'^{key}\s*=.*$'
    if re.search(pattern, content, re.MULTILINE):
        content = re.sub(pattern, lambda _match: line, content, count=1, flags=re.MULTILINE)
    else:
        content += '\n' + line + '\n'
path.write_text(content)
PY
fi
if $install_widget; then
  section 'NOCTALIA INTEGRATION'
  widget_dir=$data_home/noctalia/plugins/cachysaver
  mkdir -p "$widget_dir"
  if [[ -f $widget_dir/plugin.toml ]] && grep -q '^id = "cachyos/cachysaver"$' "$widget_dir/plugin.toml"; then
    if command -v noctalia >/dev/null; then noctalia msg plugins disable cachyos/cachysaver >/dev/null 2>&1 || true; fi
  fi
  install -m 644 "$source_dir/noctalia/plugin.toml" "$source_dir/noctalia/widget.luau" "$widget_dir/"
  if command -v noctalia >/dev/null; then
    noctalia msg plugins enable kadhiravaneg/cachysaver || true
    "$install_dir/bin/cachysaver-noctalia" setup
    niri_config=$config_home/niri/config.kdl
    if [[ -f $niri_config ]] && grep -q 'BEGIN CACHYSAVER AUTOSTART' "$niri_config"; then
      tmp=$(mktemp)
      awk '/\/\/ BEGIN CACHYSAVER AUTOSTART/{skip=1; next} /\/\/ END CACHYSAVER AUTOSTART/{skip=0; next} !skip{print}' "$niri_config" > "$tmp"
      cat "$tmp" > "$niri_config"
      unlink "$tmp"
    fi
    [[ ! -e $config_home/swayidle/cachysaver.conf ]] || unlink "$config_home/swayidle/cachysaver.conf"
  fi
  echo 'Noctalia widget and idle action installed. Add kadhiravaneg/cachysaver:toggle to a bar in Noctalia settings.'
fi
if ! $integrate && ! $install_widget && [[ -t 0 ]]; then
  read -r -p 'Add swayidle autostart to niri? [y/N] ' answer
  [[ ${answer,,} == y || ${answer,,} == yes ]] && integrate=true
fi
if $integrate && ! $install_widget; then
  section 'NIRI IDLE INTEGRATION'
  if ! command -v swayidle >/dev/null; then install_packages swayidle; fi
  timeout=$("$install_dir/bin/cachysaver-config" dump | tr '\0' '\n' | head -1)
  mkdir -p "$config_home/swayidle" "$config_home/niri"
  printf "timeout %s 'cachysaver --idle' resume 'cachysaver --stop'\n" "$timeout" > "$config_home/swayidle/cachysaver.conf"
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
section 'NIRI FULLSCREEN'
niri_config=$config_home/niri/config.kdl
mkdir -p -- "$(dirname -- "$niri_config")"
if ! grep -q '^// BEGIN CACHYSAVER FULLSCREEN$' "$niri_config" 2>/dev/null; then
  candidate=$(mktemp "$(dirname -- "$niri_config")/.cachysaver-config.XXXXXX")
  if [[ -f $niri_config ]]; then cat -- "$niri_config" > "$candidate"; fi
  cat >> "$candidate" <<'KDL'

// BEGIN CACHYSAVER FULLSCREEN
window-rule {
    match app-id="^cachysaver$"
    open-fullscreen true
}
// END CACHYSAVER FULLSCREEN
KDL
  if ! niri validate -c "$candidate"; then
    unlink "$candidate"
    echo 'Could not validate the fullscreen rule. Your niri config was preserved.' >&2
    exit 2
  fi
  if [[ -f $niri_config ]]; then cp -p -- "$niri_config" "$niri_config.cachysaver-backup"; fi
  cat -- "$candidate" > "$niri_config"
  unlink "$candidate"
fi
if [[ -t 0 ]]; then
  current_timeout=$("$install_dir/bin/cachysaver-config" timeout)
  read -r -p "Animation idle timeout in seconds [$current_timeout]: " answer
  if [[ -n $answer ]]; then "$bin_home/cachysaver" --timeout "$answer"; fi
fi
section 'READY'
echo "CachySaver installed. The niri fullscreen rule is configured."
if [[ $preview_choice == ask && -t 0 ]]; then
  read -r -p 'Preview CachySaver now? [y/N] ' answer
  if [[ ${answer,,} == y || ${answer,,} == yes ]]; then preview_choice=yes; fi
fi
if [[ $preview_choice == yes ]]; then
  echo 'Opening preview. Press any key in the screensaver window to close it.'
  "$bin_home/cachysaver" --preview
fi
