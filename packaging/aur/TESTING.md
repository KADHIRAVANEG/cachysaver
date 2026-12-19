# Clean Arch package test

Tested on 19 December 2026 in a disposable container originating from the official `archlinux:base-devel` image, digest `sha256:77c25013573c376b92eb96021aa0e2920d7430c0cb81c44dcfe98838d4b05b4a`. Dependencies were installed with pacman and the real AUR `python-terminaltexteffects` 0.15.0-1 package was built with makepkg.

## Passed

- Source archive and setup-helper SHA-256 checks.
- Non-root makepkg builds for CachySaver 0.12.11-1 and 0.12.11-2.
- Pacman installation and upgrade from package release 1 to release 2.
- Per-user setup with real niri configuration validation.
- Repeated setup adds one managed fullscreen rule.
- Custom KADHIR name and ASCII wordmark preserved across upgrade.
- Saved 300-second delay and disabled toggle preserved.
- Effects discovery, command help, disabled idle invocation and man page rendering.
- System self-update refuses and directs the user to the package manager.
- Pacman removal deletes all package-owned files.
- User configuration and branding survive removal.

The first run found an incorrect setup-helper path, which was fixed before the passing run. A subsequent test correction enabled strict nested-shell error handling and removed the official container's man-page exclusion. The final passing run started with CachySaver removed and an empty user config. It reused build dependencies from the earlier clean container.

The upgrade test covers a package-release change (0.12.11-1 to 0.12.11-2), not an upstream application-version change.

## Limitations and diagnostics

Namcap produced interpreter/dependency-detection warnings for bash, python3 and shell-invoked dependencies. Pacman installed the declared dependencies and the exercised commands ran successfully. These warnings are retained in the log for review.

The container has no desktop session. Noctalia GUI behavior, fullscreen window appearance, GPU effects and keyboard dismissal were not exercised here. Noctalia is optional and must be tested on a desktop with `cachysaver-setup --widget` before a broader support claim.

The Delta font has attribution but no explicit redistribution license in the release archive. Confirm its redistribution terms before AUR publication. Set the maintainer contact before submission.

See `test-results/clean-arch.txt` for the final lifecycle log. The host desktop was not modified by these container tests.
