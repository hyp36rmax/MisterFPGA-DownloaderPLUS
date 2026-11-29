# SEGA NAOMI on ARM and Pinedra

## Scope and status

MVC2 and CVS2 run as native ARM programs on the DE10-Nano and use the shared Pinedra FPGA GPU. They are not conventional arcade hardware cores. Arcade Systems Complete includes the same approved runtime files and helpers as the three individual components. They remain excluded from STG collections.

`_Arcade/_Arcade Systems/_SEGA NAOMI/` contains only `MVC2 Arcade (Pinedra).mgl` and `CVS2 Arcade (Pinedra).mgl`. These are individual game shortcuts, not a Pinedra Collection menu entry. Their bytes match the original Arcade launchers under `_Other/`, which remain available along with their Dreamcast/regional variants. No readme files or duplicated cores are installed in this folder. Physical launch validation remains outstanding.

## Subscriptions

Choose Arcade Systems Complete or add the individual components below to your normal Downloader configuration. Complete includes all three; overlapping individual subscriptions are unnecessary. Neither choice automatically enables the official Pinedra subscription or executes setup.

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/pinedra-gpu]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/pinedra-gpu/pinedra-gpu.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/naomi-mvc2]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/naomi-mvc2/naomi-mvc2.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/naomi-cvs2]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/naomi-cvs2/naomi-cvs2.json.zip
```

The `pinedra-gpu` component installs a subscription-checking helper. It does not install or own Pinedra binaries. The original subscription remains:

```ini
[pinedra_gpu]
db_url = https://pinedra.ai/install/pinedra_gpu.json.zip
```

Do not add that section again if it already exists. The helper scans `downloader.ini`, `downloader/*.ini` and root `downloader_*.ini` files, preserves one existing official subscription and its options, and refuses duplicate or different-authority subscriptions.

## First installation

1. Run Update All with Arcade Systems Complete or the DownloaderPLUS components above. It installs game runtime files, stages the original release packages and adds setup scripts. Do not launch a game yet.
2. Run `downloaderplus_pinedra_setup` from Scripts once. No manual configuration editing is needed. It preserves an existing official Pinedra subscription or creates the official two-line drop-in once. Run Update All again to obtain Pinedra's own files.
3. Run the original `pinedra_setup` from Scripts. This is Pinedra's explicit one-time daemon/startup setup. DownloaderPLUS does not edit its startup or settings.
4. Run `mvc2_setup` and/or `cvs2_setup` directly from MiSTer's Scripts menu. The original scripts find their named release archives in `Scripts` without an argument. They validate the original MANIFEST and perform gibletto's initial MiSTer.ini registration. For MVC2's DownloaderPLUS `unlock = all` default, use `downloaderplus_mvc2_setup` instead, or run it after the original installer. The CVS2 companion remains available too. Companions verify the published archive checksum before invoking the original installer; existing settings and explicit unlock choices remain intact.
5. Supply your own game data and use the individual MGL launchers in `_SEGA NAOMI`. The original `_Other` launchers remain available.

Normal automatic runtime updates are supported on MiSTer's executable FAT/exFAT `/media/fat` mount. Standard Downloader does not restore Unix execute bits. On a permission-aware filesystem, automatic native updates are not supported: use the original installers and restore permissions through their setup process. The companion setup refuses this profile on `/media/fat`; hardware mount and permission checks remain part of UAT.

## MVC2 unlock default

The original MVC2 installer alone does not establish this DownloaderPLUS default. The MVC2 companion setup creates `games/mvc2/mvc2.cfg` with:

```ini
unlock = all
```

If the file already exists, setup appends the option only when no active `unlock` option exists. It preserves explicit values, every existing setting and comment, and never normalizes or rewrites the file. Commented examples do not count as active settings. A symbolic-link or nonregular configuration requires manual review and is not modified.

The configuration is not a Downloader record, archive member or upstream MANIFEST member. Update All does not manage or reset it. Run the companion setup once on an existing installation to add the default when absent. User changes made afterwards remain user-owned. Character-select availability of all fighters is still a physical MiSTer UAT check.

## Native paths and user data

- `/media/fat/MiSTer_MVC2` and `/media/fat/MiSTer_CVS2`: original custom main programs.
- `Scripts/mvc2_setup.sh` and `Scripts/cvs2_setup.sh`: unchanged upstream installers.
- `games/mvc2/` and `games/cvs2/`: original runtime launch scripts, ARM executables, VERSION, MANIFEST, README and licenses.
- `_Other/`: original Arcade and Dreamcast MGL launchers; CVS2 also has its USA arcade variant.
- `pinedra/`: maintained exclusively through the original Pinedra subscription.

MVC2 arcade data: MAME's `mvsc2.zip` or its files in `games/mvc2/roms/mvsc2/`. MVC2 Dreamcast data: your USA disc or supported image in `games/mvc2/disc/`. CVS2 arcade data: the required user-supplied GDL/CHD files in `games/cvs2/roms/cvs2/`; Dreamcast data goes in `games/cvs2/disc/`. Follow each original game README for supported parent sets, image formats and regional variants. USB/network searches and `env.txt` overrides remain upstream-controlled.

ROMs, CHDs, discs, saves, VMU data, game configuration, environment overrides, input mappings and Pinedra settings are not managed records. No commercial game data, BIOS, keys or SDK files are distributed.

## Updates and recovery

After explicit initial setup, Update All updates approved runtime files through ordinary Downloader selective ZIP extraction. It does not execute scripts or modify MiSTer.ini or user configurations. The game files remain byte-identical to the upstream release and keep the original manifest. Original tar packages and published checksum files download directly from their GitHub release URLs into `Scripts`, with their original versioned names. Current packages are `mvc2-mister-0.7.4.tar.gz` and `cvs2-mister-0.3.2.tar.gz`, beside their unchanged `mvc2_setup.sh` and `cvs2_setup.sh` scripts.

No manual archive copying or archive-path argument is required. The original scripts search beside themselves, the SD-card root and upstream-supported USB locations, choosing the most recently modified matching archive. If extra user-provided versions are present, check which package the installer reports. DownloaderPLUS does not remove untracked archives.

Close games before updating. An interrupted or invalid transfer must be repaired by rerunning Update All; do not run setup when the staged package checksum fails. Per-file Downloader extraction validates hashes before replacing an existing target. This is recoverable per-file installation, not an atomic whole-game transaction. Repeated builds and unchanged updates preserve file contents.

Use DownloaderPLUS as the updater for these runtime files after enrollment. Do not simultaneously use Pinedra Collection's game installer to maintain the same game: its inspected source descriptors pin different versions. Pinedra Collection may still be used for shared GPU/display settings. Manually running another version's native installer can change DownloaderPLUS-owned runtime files; the next DownloaderPLUS update restores its approved version. No coordination with a second active game updater is claimed.

Removing a subscription alone does not uninstall tracked files. Standard Downloader `--uninstall` for the corresponding derived database removes its owned runtime files and launchers, subject to normal ownership/deletion rules; user game data and configuration remain. It leaves the user-controlled MiSTer.ini section for manual review. Native installer uninstall is a separate explicit user operation with its own upstream behavior; DownloaderPLUS does not invoke it. Removing a game does not remove the shared Pinedra subscription. Follow Pinedra's own `pinedra_setup.sh --off` and original uninstall procedure when removing the GPU dependency, after its consumers are removed.

## Source and licensing

See the [source and lifecycle audit](naomi-pinedra-audit.md). Runtime ZIPs are deterministic repackages of gibletto's verified stable release packages. Original bytes, licenses, notices, source patches and manifest hashes are preserved. Original tar URLs remain in the provenance and staged-package records. Only the ZIP container is hosted by DownloaderPLUS because standard Downloader cannot extract `.tar.gz` assets. Pinedra GPU binaries are not repackaged or mirrored.

Full physical installation, upgrades, launcher behavior, permissions, controls, audio/video, dependency failures and all-fighters character selection remain unvalidated on MiSTer. Existing conventional Managed modules, STG collections and G-NET remain unchanged. Complete adds these same approved files; it does not change setup or Pinedra ownership.

Previously tracked `_READ ME - <module>.txt` files in `_SEGA NAOMI` retire through normal Downloader reconciliation, subject to deletion preferences and shared ownership protection. No directory is recursively deleted. If deletion is disabled, remove only those obsolete guidance files manually after checking their contents; untracked user files are left alone.

Versioned installer archives and checksums from older DownloaderPLUS releases, including the former hidden cache records, retire through normal Downloader reconciliation. Shared ownership and deletion preferences still apply. With deletion disabled, obsolete tracked packages can remain and require manual review; no broad archive or directory deletion is used.

Pinedra registration is an explicit one-time Scripts step, not an automatically installed root INI. See the [registration audit and exact workflow](pinedra-subscription-registration.md) for discovery rules, duplicate protection and interrupted-registration handling.
