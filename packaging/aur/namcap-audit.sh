#!/usr/bin/env bash
set -euo pipefail
# Canonical paths avoid namcap's /usr/sbin versus /usr/bin ownership mismatch.
export PATH=/usr/bin
[[ $# == 1 ]] || { echo "usage: $0 PACKAGE" >&2; exit 2; }
report=$(mktemp)
trap 'unlink "$report"' EXIT
namcap "$1" > "$report"
cat "$report"
while IFS= read -r line; do
  case $line in
    "cachysaver W: Dependency included, but may not be needed ('coreutils')"|    "cachysaver W: Dependency included, but may not be needed ('util-linux')"|    "cachysaver W: Dependency included, but may not be needed ('figlet')"|    "cachysaver W: Dependency included, but may not be needed ('python-terminaltexteffects')")
      # Namcap cannot infer commands invoked from shell/Python subprocesses.
      ;;
    "") ;;
    *) echo "Unreviewed namcap diagnostic: $line" >&2; exit 1 ;;
  esac
done < "$report"
for mapping in readlink:coreutils flock:util-linux figlet:figlet tte:python-terminaltexteffects; do
  command_name=${mapping%%:*}
  package_name=${mapping#*:}
  executable=$(command -v "$command_name")
  owner=$(pacman -Qqo "$executable")
  [[ $owner == "$package_name" ]] || { echo "Unexpected owner for $executable: $owner" >&2; exit 1; }
done
echo 'Namcap audit: no errors or unreviewed warnings; four subprocess dependencies verified by pacman ownership.'
