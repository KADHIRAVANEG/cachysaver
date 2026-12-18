# Maintainer: CachySaver contributors
pkgname=cachysaver
pkgver=0.12.11
pkgrel=1
pkgdesc='Omarchy-inspired terminal screensaver for CachyOS and niri'
arch=('any')
license=('MIT')
depends=('bash' 'python' 'util-linux' 'figlet' 'python-terminaltexteffects')
optdepends=('swayidle: idle launch and resume' 'niri: Wayland compositor integration' 'jq: output placement on niri' 'kitty: terminal emulator' 'foot: terminal emulator' 'alacritty: terminal emulator' 'swaylock: optional lock after exit')
source=()
sha256sums=()

package() {
  local root="$startdir"
  install -Dm644 "$root/man/cachysaver.1" "$pkgdir/usr/share/man/man1/cachysaver.1"
  for name in cachysaver cachysaver-update cachysaver-banner cachysaver-brand cachysaver-config cachysaver-motion cachysaver-effects cachysaver-halo cachysaver-tide cachysaver-noctalia cachysaver-pick-terminal cachysaver-render; do
    install -Dm755 "$root/bin/$name" "$pkgdir/usr/bin/$name"
  done
  install -Dm644 "$root/branding/screensaver.txt" "$pkgdir/usr/share/cachysaver/branding/screensaver.txt"
  install -Dm644 "$root/branding/installer-logo.txt" "$pkgdir/usr/share/cachysaver/branding/installer-logo.txt"
  install -Dm644 "$root/fonts/delta.flf" "$pkgdir/usr/share/cachysaver/fonts/delta.flf"
  install -Dm644 "$root/fonts/README.md" "$pkgdir/usr/share/cachysaver/fonts/README.md"
  install -Dm644 "$root/assets/car-sprite.txt" "$pkgdir/usr/share/cachysaver/assets/car-sprite.txt"
  install -Dm644 "$root/noctalia/plugin.toml" "$pkgdir/usr/share/cachysaver/noctalia/plugin.toml"
  install -Dm644 "$root/noctalia/widget.luau" "$pkgdir/usr/share/cachysaver/noctalia/widget.luau"
  install -Dm644 "$root/cachysaver.toml.example" "$pkgdir/usr/share/cachysaver/cachysaver.toml.example"
  install -Dm644 "$root/config/swayidle.conf.example" "$pkgdir/usr/share/cachysaver/swayidle.conf.example"
  install -Dm644 "$root/config/niri-window-rule.kdl.example" "$pkgdir/usr/share/cachysaver/niri-window-rule.kdl.example"
  install -Dm644 "$root/LICENSE" "$pkgdir/usr/share/licenses/cachysaver/LICENSE"
}
