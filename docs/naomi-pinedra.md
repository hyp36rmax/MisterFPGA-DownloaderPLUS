# SEGA NAOMI on ARM and Pinedra

## Scope and status

MVC2, CVS2, Capcom vs. SNK / Pro and DOA2 Millennium run as native ARM programs on the DE10-Nano and use the shared Pinedra FPGA GPU. They are not conventional arcade hardware cores. Arcade Systems Complete includes the same approved runtime files and original installers as the individual game modules. They remain excluded from STG collections.

`_Arcade/_Arcade Systems/_SEGA NAOMI/` contains `Marvel vs. Capcom 2 Arcade (Pinedra).mgl`, `Capcom vs. SNK 2 Arcade (Pinedra).mgl`, `Capcom vs. SNK Arcade (Pinedra).mgl`, `Capcom vs. SNK Pro Arcade (Pinedra).mgl` and `Dead or Alive 2 Millennium (Pinedra).mgl`. CVS and Pro are two games sharing one runtime. These are individual game shortcuts, not a Pinedra Collection menu entry. The two existing MVC2/CVS2 organized aliases now use full names; the original `_Other` filenames and MGL bytes remain unchanged. FGC uses those same full-name NAOMI references and full names for its own primary and alternative shortcuts, retaining its existing game selection and original payloads. Their bytes match the original Arcade launchers under `_Other/`, which remain available along with their Dreamcast/regional variants. No readme files or duplicated cores are installed in this folder. Physical launch validation remains outstanding.

## Subscriptions

Choose Arcade Systems Complete or `sega-naomi`, or add the individual components below to your normal Downloader configuration. Complete includes these four runtimes; overlapping individual subscriptions are unnecessary. Complete delivers the official subscription drop-in; the new individual CVS / Pro, DOA2 and System 246 modules also include the same non-overwriting enrollment record. Existing MVC2/CVS2 subscribers can retain `pinedra-gpu` below. Neither path executes setup.

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/pinedra-gpu]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/pinedra-gpu/pinedra-gpu.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/naomi-mvc2]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/naomi-mvc2/naomi-mvc2.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/naomi-cvs2]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/naomi-cvs2/naomi-cvs2.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/naomi-cvspro]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/naomi-cvspro/naomi-cvspro.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/naomi-doa2]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/naomi-doa2/naomi-doa2.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/namco-system246]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/namco-system246/namco-system246.json.zip
```

The drop-in enables the official database on the next Update All. Existing subscription options retain Downloader's normal precedence. Manual configuration remains supported:

```ini
[pinedra_gpu]
db_url = https://pinedra.ai/install/pinedra_gpu.json.zip
filter = pinedra vr2core
```

DownloaderPLUS delivers only `downloader_pinedra_gpu.ini`, using `overwrite: false` to preserve an existing file during normal updates. Pinedra owns its GPU core, driver, libraries, Collection and setup scripts. The [official subscription guide](pinedra-subscription-registration.md) explains the supported configuration locations and legacy cleanup artifact.

## First installation

1. Enable Complete, or the individual game modules plus `pinedra-gpu`. Keep existing official subscription options.
2. Run Update All to install the drop-in and game files, then run Update All again so the official Pinedra database supplies its installation files. Original game runtime files, versioned release archives, published checksums and original setup scripts are retained.
3. Run the original `pinedra_setup` from Scripts to initialize Pinedra startup and its menu.
4. Run the original game installers you need from Scripts: `mvc2_setup`, `cvs2_setup`, `cvspro_setup`, `doa2_setup` or `cfj_setup`. Each finds its release archive without arguments and follows gibletto's original procedure, including initial MiSTer.ini registration.
5. Optionally run `downloaderplus_mvc2_setup_unlock_all` for MVC2's unlock default. It verifies the original package/checksum and Pinedra dependency, runs the unchanged MVC2 installer, then adds `unlock = all` only when no active option exists. Existing settings, comments and explicit unlock choices are preserved. The original MVC2 installer remains independently usable. CVS2 has no separate DownloaderPLUS setup.
6. Supply your own game data and launch from `_SEGA NAOMI` or the original `_Other` entries.

Normal automatic runtime updates are supported on MiSTer's executable FAT/exFAT `/media/fat` mount. Standard Downloader does not restore Unix execute bits. On a permission-aware filesystem, automatic native updates are not supported: use the original installers and restore permissions through their setup process. The companion setup refuses this profile on `/media/fat`; hardware mount and permission checks remain part of UAT.

## Unified NAOMI subscription

Use `sega-naomi` for all four approved NAOMI runtimes and the existing Pinedra registration drop-in. It selects approved native-runtime contributors from the Arcade Systems registry, so future supported games can join this subscription without another user configuration entry. Individual game subscriptions remain available. CVS and CVS Pro share `naomi-cvspro`; DOA2 uses `naomi-doa2`. System 246 is separate from unified NAOMI and is included in Complete. Complete already includes their original records; the unified view is not added as a duplicate Complete contributor.

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/sega-naomi]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/sega-naomi/sega-naomi.json.zip
```

This integration was verified with MVC2 0.9.7 and CVS2 0.9.6. Published module manifests record the current release versions. Normal future updates resolve official stable MiSTer packages automatically. The unified database references the original standalone payload URLs and archives; it stores no duplicate runtime binaries. All configurations share identical file destinations, hashes, sizes, installer ownership and activation. Standard Update All updates managed files directly and does not execute setup or update scripts. Initial setup, official Pinedra ownership, game data and user configuration remain unchanged.

Physical MiSTer Update All, first-run installation, permissions, launch and gameplay validation are still outstanding. Published metadata checks and isolated installer tests do not constitute hardware acceptance.

## MVC2 unlock default

The original MVC2 installer alone does not establish this DownloaderPLUS default. The optional `downloaderplus_mvc2_setup_unlock_all` creates `games/mvc2/mvc2.cfg` with:

```ini
unlock = all
```

If the file already exists, setup appends the option only when no active `unlock` option exists. It preserves explicit values, every existing setting and comment, and never normalizes or rewrites the file. Commented examples do not count as active settings. A symbolic-link or nonregular configuration requires manual review and is not modified.

The configuration is not a Downloader record, archive member or upstream MANIFEST member. Update All does not manage or reset it. Run the optional MVC2 helper once on an existing installation to add the default when absent. User changes made afterwards remain user-owned. Character-select availability of all fighters is still a physical MiSTer UAT check. A MiSTer run reported that the optional helper stopped at its filesystem check before applying the setting. The filesystem diagnosis and runtime correction remain a separate development issue; this documentation update does not resolve that report or claim Unlock All hardware acceptance.

## Installed setup files

DownloaderPLUS installs game setup files; users execute them. Official Pinedra installs its own setup script after subscription discovery. The table is checked against the published records. `<version>` is the current official stable MiSTer release, resolved automatically.

| Installer owner | Installed file | Activation |
|---|---|---|
| `pinedra-gpu` | `downloader_pinedra_gpu.ini` | Next Update All |
| `naomi-mvc2` | `Scripts/mvc2_setup.sh` | Manual |
| `naomi-mvc2` | `Scripts/mvc2-mister-<version>.tar.gz` | Package |
| `naomi-cvs2` | `Scripts/cvs2_setup.sh` | Manual |
| `naomi-cvs2` | `Scripts/cvs2-mister-<version>.tar.gz` | Package |
| `naomi-cvspro` | `Scripts/cvspro_setup.sh` | Manual |
| `naomi-cvspro` | `Scripts/cvspro-mister-<version>.tar.gz` | Package |
| `naomi-doa2` | `Scripts/doa2_setup.sh` | Manual |
| `naomi-doa2` | `Scripts/doa2-mister-<version>.tar.gz` | Package |
| `namco-system246` | `Scripts/cfj_setup.sh` | Manual |
| `namco-system246` | `Scripts/cfj-mister-<version>.tar.gz` | Package |
| `naomi-mvc2` | `Scripts/downloaderplus_mvc2_setup_unlock_all.sh` | Manual |
| `pinedra_gpu` | `Scripts/pinedra_setup.sh` | Manual |

## Native paths and user data

- `/media/fat/MiSTer_MVC2` and `/media/fat/MiSTer_CVS2`: original custom main programs.
- `Scripts/mvc2_setup.sh` and `Scripts/cvs2_setup.sh`: unchanged upstream installers.
- `games/mvc2/` and `games/cvs2/`: original runtime launch scripts, ARM executables, VERSION, MANIFEST, README and licenses.
- `_Other/`: original Arcade and Dreamcast MGL launchers; CVS2 also has its USA arcade variant.
- `pinedra/`: maintained exclusively through the original Pinedra subscription.

MVC2 arcade data: MAME's `mvsc2.zip` or its files in `games/mvc2/roms/mvsc2/`. MVC2 Dreamcast data: your USA disc or supported image in `games/mvc2/disc/`. CVS2 arcade data: the required user-supplied GDL/CHD files in `games/cvs2/roms/cvs2/`; Dreamcast data goes in `games/cvs2/disc/`. Follow each original game README for supported parent sets, image formats and regional variants. USB/network searches and `env.txt` overrides remain upstream-controlled.

ROMs, CHDs, discs, saves, VMU data, game configuration, environment overrides, input mappings and Pinedra settings are not managed records. No commercial game data, BIOS, keys or SDK files are distributed.

## Updates and recovery

After explicit initial setup, Update All updates approved runtime files through ordinary Downloader selective ZIP extraction. It does not execute scripts or modify MiSTer.ini or user configurations. The game files remain byte-identical to the upstream release and keep the original manifest. Original tar packages and published checksum files download directly from their GitHub release URLs into `Scripts`, with their original versioned names. Packages are `mvc2-mister-<version>.tar.gz` and `cvs2-mister-<version>.tar.gz`, beside their unchanged `mvc2_setup.sh` and `cvs2_setup.sh` scripts.

No manual archive copying or archive-path argument is required. The original scripts search beside themselves, the SD-card root and upstream-supported USB locations, choosing the most recently modified matching archive. If extra user-provided versions are present, check which package the installer reports. DownloaderPLUS does not remove untracked archives.

Close games before updating. An interrupted or invalid transfer must be repaired by rerunning Update All; do not run setup when the staged package checksum fails. Per-file Downloader extraction validates hashes before replacing an existing target. This is recoverable per-file installation, not an atomic whole-game transaction. Repeated builds and unchanged updates preserve file contents.

Use DownloaderPLUS as the updater for these runtime files after enrollment. Do not simultaneously use Pinedra Collection's game installer to maintain the same game: its inspected source descriptors pin different versions. Pinedra Collection may still be used for shared GPU/display settings. Manually running another version's native installer can change DownloaderPLUS-owned runtime files; the next DownloaderPLUS update restores its approved version. No coordination with a second active game updater is claimed.

Removing a subscription alone does not uninstall tracked files. Standard Downloader `--uninstall` for the corresponding derived database removes its owned runtime files and launchers, subject to normal ownership/deletion rules; user game data and configuration remain. It leaves the user-controlled MiSTer.ini section for manual review. Native installer uninstall is a separate explicit user operation with its own upstream behavior; DownloaderPLUS does not invoke it. Removing a game does not remove the shared Pinedra subscription. Follow Pinedra's own `pinedra_setup.sh --off` and original uninstall procedure when removing the GPU dependency, after its consumers are removed.

## Source and licensing

See the [source and lifecycle audit](naomi-pinedra-audit.md). Runtime ZIPs are deterministic repackages of gibletto's verified stable release packages. Original bytes, licenses, notices, source patches and manifest hashes are preserved. Original tar URLs remain in the provenance and staged-package records. Only the ZIP container is hosted by DownloaderPLUS because standard Downloader cannot extract `.tar.gz` assets. Pinedra GPU binaries are not repackaged or mirrored.

Full physical installation, upgrades, launcher behavior, permissions, controls, audio/video, dependency failures and all-fighters character selection remain unvalidated on MiSTer. Existing conventional Managed modules, STG collections and G-NET remain unchanged. Complete adds these same approved files; it does not change setup or Pinedra ownership.

Previously tracked `_READ ME - <module>.txt` files in `_SEGA NAOMI` retire through normal Downloader reconciliation, subject to deletion preferences and shared ownership protection. No directory is recursively deleted. If deletion is disabled, remove only those obsolete guidance files manually after checking their contents; untracked user files are left alone.

Versioned installer archives and checksums from older DownloaderPLUS releases, including the former hidden cache records, retire through normal Downloader reconciliation. Shared ownership and deletion preferences still apply. With deletion disabled, obsolete tracked packages can remain and require manual review; no broad archive or directory deletion is used.

Pinedra is enabled through its official Downloader subscription; there is no DownloaderPLUS registration helper. The existing `pinedra-gpu` ID and URL now supply only the root subscription drop-in. Complete supplies the identical record. Legacy helper records still retire through normal reconciliation.

The removed Pinedra/CVS2 helpers and the old MVC2 helper filename retire through normal tracked-file reconciliation, subject to deletion preferences and other database owners. The renamed MVC2 helper is installed by standalone MVC2 and Complete with the same source identity. No recursive cleanup or removal of untracked scripts is performed. If deletion is disabled, review obsolete tracked scripts manually. Existing user-managed Pinedra INI files are never removed or rewritten by this cleanup.

## Pinedra ownership handoff

Enable the official `[pinedra_gpu]` subscription and run Update All before launching `pinedra_setup` from Scripts. The official database provides that script and every Pinedra core, driver and library. DownloaderPLUS no longer publishes any of those file records.

The previously tracked `Scripts/pinedra_setup.sh` record retires from both DownloaderPLUS stores through normal reconciliation. Downloader checks other database stores before deleting a retired file: an existing official owner keeps the file in place. Without another owner, normal deletion preferences apply; the official subscription downloads its copy when enabled. Enable and update that subscription before relying on the script. User-managed Pinedra INI files and untracked files are unchanged. No custom deletion or automatic script execution is added.

See the [PND-R02 cleanup inventory and ownership evidence](pinedra-final-cleanup.md) for retained compatibility artifacts and historical findings.

## CVS / Pro, DOA2 and System 246

CVS Pro 1.2.0 supplies both Capcom vs. SNK and Capcom vs. SNK Pro. Their original version-specific arcade shortcuts go into `_SEGA NAOMI`; the six upstream shortcuts remain in `games/cvspro/shortcuts/`, and the original last-used-version launcher stays under `_Other/`. No runtime is duplicated to make the two arcade entries.

DOA2 0.1.1 uses `pinedra/vr2core/Pinedra SPEC VR2.rbf`. Enable `vr2core` alongside `pinedra` in the existing official subscription filter. New DownloaderPLUS enrollment includes both; existing configurations are preserved and need this one-time addition. Run Update All before retrying `doa2_setup`. The inspected official database provides Pinedra 20261228c and SPEC VR2 0.3.0, newer than the referenced 20261221c / 0.2.0 test baseline. The original DOA2 setup checks for that core. DownloaderPLUS does not own or mirror it. Physical compatibility and performance on the newer GPU remain UAT work.

Capcom Fighting Jam 0.6.3 is a native System 246 game port, not a general-purpose FPGA core. `namco-system246` includes the original CFJ Arcade launcher at `_Arcade/_Arcade Systems/_NAMCO SYSTEM 246/`. Its PS2 EU, JP and US launchers stay under `_Other/`, and its runtime stays in `games/cfj/`. The individual subscription includes the existing official Pinedra enrollment record. It is included in Complete, not in `sega-naomi`.

Original setup scripts find their versioned packages in Scripts without an archive argument. DOA2 supplies no separate update script in this release; Update All still updates its approved managed runtime files after initial setup. CVS Pro and CFJ retain their original update scripts and detached MiSTer package signatures. Those scripts are never executed by DownloaderPLUS. ROMs, disc images, BIOS, keys, saves, configuration and input mappings remain user-owned.

See the [release and verification report](native-runtime-expansion.md). STG, Coin-Op reserves, CV1000 and SKNS are unchanged. FGC receives only the two approved shared NAOMI alias references; its curated inventory and primary shortcuts are unchanged.
