# Maintainer: CachySaver contributors
pkgname=cachysaver
pkgver=0.3.0
pkgrel=1
pkgdesc='Omarchy-inspired terminal screensaver for CachyOS and niri'
arch=('any')
license=('MIT')
depends=('bash' 'python' 'util-linux' 'systemd' 'figlet' 'python-terminaltexteffects')
optdepends=('swayidle: idle launch and resume' 'niri: Wayland compositor integration' 'jq: output placement on niri' 'kitty: terminal emulator' 'foot: terminal emulator' 'alacritty: terminal emulator' 'swaylock: optional lock after exit')
source=()
sha256sums=()

package() {
  local root="$startdir"
  for name in cachysaver cachysaver-brand cachysaver-config cachysaver-effects cachysaver-pick-terminal cachysaver-render; do
    install -Dm755 "$root/bin/$name" "$pkgdir/usr/bin/$name"
  done
  install -Dm644 "$root/branding/screensaver.txt" "$pkgdir/usr/share/cachysaver/branding/screensaver.txt"
  install -Dm644 "$root/cachysaver.toml.example" "$pkgdir/usr/share/cachysaver/cachysaver.toml.example"
  install -Dm644 "$root/config/swayidle.conf.example" "$pkgdir/usr/share/cachysaver/swayidle.conf.example"
  install -Dm644 "$root/config/niri-window-rule.kdl.example" "$pkgdir/usr/share/cachysaver/niri-window-rule.kdl.example"
  install -Dm644 "$root/LICENSE" "$pkgdir/usr/share/licenses/cachysaver/LICENSE"
}
