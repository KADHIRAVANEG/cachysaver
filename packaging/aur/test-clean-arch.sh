#!/usr/bin/env bash
# shellcheck disable=SC2016
set -euo pipefail
# Run as root only inside a disposable Arch container with this directory at /work.
[[ -f /.dockerenv && $EUID == 0 ]] || { echo 'Run this only inside the disposable Arch test container.' >&2; exit 2; }
# Official Arch container images exclude man pages by default.
sed -i '/^NoExtract/d' /etc/pacman.conf
export PATH=/usr/bin
pacman -Syu --noconfirm --needed base-devel python python-build python-installer python-wheel python-setuptools python-poetry-core python-hatchling git figlet niri jq kitty namcap man-db
useradd -m builder
echo 'builder ALL=(ALL) NOPASSWD: /usr/bin/pacman' > /etc/sudoers.d/cachysaver-builder
cp -a /work /home/builder/package
mkdir /home/builder/tte
cp /work/tte-PKGBUILD /home/builder/tte/PKGBUILD
chown -R builder:builder /home/builder
runuser -u builder -- bash -euo pipefail -c 'cd ~/tte && makepkg --noconfirm -s'
pacman -U --noconfirm /home/builder/tte/*.pkg.tar.zst
runuser -u builder -- bash -euo pipefail -c 'cd ~/package && sed -i "s/^pkgrel=4$/pkgrel=3/" PKGBUILD && makepkg --noconfirm -s'
pacman -U --noconfirm /home/builder/package/cachysaver-0.12.11-3-any.pkg.tar.zst
runuser -u builder -- cachysaver --setup
runuser -u builder -- cachysaver --timeout 300
runuser -u builder -- bash -euo pipefail -c 'sed -i "s/display_name = \"CACHYOS\"/display_name = \"KADHIR\"/" ~/.config/cachysaver/config.toml; cachysaver-brand KADHIR standard > ~/.config/cachysaver/branding/screensaver.txt; cp ~/.config/cachysaver/config.toml ~/config-before; cp ~/.config/cachysaver/branding/screensaver.txt ~/art-before'
runuser -u builder -- bash -euo pipefail -c 'cd ~/package && sed -i "s/^pkgrel=3$/pkgrel=4/" PKGBUILD && makepkg --noconfirm -f'
pacman -U --noconfirm /home/builder/package/cachysaver-0.12.11-4-any.pkg.tar.zst
runuser -u builder -- cachysaver --setup
runuser -u builder -- bash -euo pipefail -c '
  test "$(cachysaver --timeout)" = 300
  test "$(cachysaver --enabled)" = disabled
  cmp ~/config-before ~/.config/cachysaver/config.toml
  cmp ~/art-before ~/.config/cachysaver/branding/screensaver.txt
  test "$(grep -c "BEGIN CACHYSAVER FULLSCREEN" ~/.config/niri/config.kdl)" = 1
  cachysaver --help
  cachysaver --list-effects > ~/effects
  test "$(wc -l < ~/effects)" -ge 40
  cachysaver --idle
  MANPAGER=cat man cachysaver >/dev/null
  if cachysaver --update >~/update-output 2>&1; then exit 1; fi
  grep -q "package manager" ~/update-output
'
bash /work/namcap-audit.sh /home/builder/package/cachysaver-0.12.11-4-any.pkg.tar.zst
pacman -Qql cachysaver | sed '/\/$/d' > /tmp/cachysaver-package-files
pacman -R --noconfirm cachysaver
while IFS= read -r file; do test ! -e "$file"; done < /tmp/cachysaver-package-files
runuser -u builder -- bash -euo pipefail -c 'cmp ~/config-before ~/.config/cachysaver/config.toml; cmp ~/art-before ~/.config/cachysaver/branding/screensaver.txt'
cp /home/builder/package/cachysaver-0.12.11-4-any.pkg.tar.zst /work/
echo 'CLEAN ARCH install, upgrade, per-user setup, manual, effects discovery, package-manager update guard and removal: PASS'
