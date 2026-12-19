# Font redistribution review

Reviewed on 19 December 2026.

## Delta Corps Priest 1

The bundled font credits CoSMiC cHiLD and the FIGFont editor. Both inspected upstream font headers contain attribution but no explicit redistribution permission.

- https://github.com/xero/figlet-fonts/blob/master/Delta%20Corps%20Priest%201.flf
- https://github.com/patorjk/figlet.js/blob/main/fonts/Delta%20Corps%20Priest%201.flf

The xero collection has no repository-wide license file in the inspected tree. figlet.js has an MIT license naming Patrick Gillespie and contributors, but that alone does not establish that the original font author licensed this third-party font under MIT. A permissively licensed derivative or another project's use also does not establish permission for this exact font.

The AUR binary package therefore installs FIGlet Standard banners and selects Standard for new configuration and defaults. It installs no Delta font, Delta banners, or Delta credits presented as a license. Existing user configuration is preserved during upgrade.

The package references the existing upstream v0.12.11 source archive by checksum. Delta remains in that downloaded upstream archive but is excluded from the installed package and the AUR submission source bundle. Broader upstream release licensing remains a separate matter for the source installer.

## Standard and FIGlet

Standard ships with the declared figlet dependency. The font credits Glenn Chappell and Ian Chai and contains modification permission. FIGlet's upstream license permits source and binary redistribution under BSD-3-Clause terms.

- https://github.com/cmatsuoka/figlet/blob/master/fonts/standard.flf
- https://github.com/cmatsuoka/figlet/blob/master/LICENSE

The package generates its default wordmark and installer banner using this dependency. It declares BSD-3-Clause alongside the application's MIT license and installs the dependency's FIGlet license text under /usr/share/licenses/cachysaver/FIGlet-LICENSE.
