# SEGA NAOMI / Pinedra source and lifecycle audit

<!-- documentation: historical -->
> Historical report. Original inspection: November 28, 2026, updated November 29. Scope: the original native release, installer and ownership investigations. Since then, Complete and pinedra-gpu now supply only the official subscription drop-in for enrollment; Pinedra supplies its own installation files. Counts, revisions and conclusions below remain evidence from that inspection, not current installation instructions. See [current guidance](pinedra-subscription-registration.md).

Historical report: subscription enrollment now uses the root drop-in. See the [current enrollment guide](pinedra-subscription-registration.md). Earlier zero-file and manual-enrollment findings below describe the inspected baseline.

Current ownership and installation: [PND-R02 final cleanup](pinedra-final-cleanup.md). Earlier inspection dates, source snapshots and inventory deltas below are historical evidence, not alternative installation instructions.

Initial inspection: 2026-11-28, Windows checkout. First-run installer correction and stable releases rechecked 2026-11-29 against main `a946257`. Baseline main: `9ff29628889c9f77df1e8c9436baad207c3589ab`.

## VERIFIED sources

- **naomi-mvc2**: stable release `0.7.4`, source revision `d00c43d0504498748339563ac42b4e72cba611dc`. Original asset: [mvc2-mister-0.7.4.tar.gz](https://github.com/gibletto/mvc2-naomi-dc/releases/download/0.7.4/mvc2-mister-0.7.4.tar.gz). SHA-256: `176f2f11be81817b4dbaa8823d11ea0955e836cdab8ef03184e67ca2635991a5`. The asset size, GitHub asset digest, published checksum asset and every original MANIFEST SHA-256 were verified. Tested Pinedra release declared by its original installer: `20261123`.
- **naomi-cvs2**: stable release `0.3.2`, source revision `8715dee597c552b9858b915c02e828fb03301c70`. Original asset: [cvs2-mister-0.3.2.tar.gz](https://github.com/gibletto/cvs2-naomi-dc/releases/download/0.3.2/cvs2-mister-0.3.2.tar.gz). SHA-256: `cad2e6f07218cd1d098fd499d8661ec4dbabc4eb24f4142f8057eec1b9b6828d`. The asset size, GitHub asset digest, published checksum asset and every original MANIFEST SHA-256 were verified. Tested Pinedra release declared by its original installer: `20261123`.

Pinedra: [official database](https://pinedra.ai/install/pinedra_gpu.json.zip), original database ID `pinedra_gpu`. Inspected ZIP SHA-256: `e74025b286be24b63639ac8f65b89c3f109eff112bb7bc031d51e6fd216b920b`. Its GPU and driver files are not duplicated or re-owned. The legacy `pinedra-gpu` artifact now carries zero files and exists only for safe retirement of its old tracked helper. Users enable the official subscription through normal Downloader configuration.

Historical PR #35-era inspection: the Pinedra version report was release `20261129b`, core `1.4.1`, driver `0.5.66`. Its MVC2/CVS2 external source descriptors still point to `0.7.3` / `0.3`, older than the latest gibletto releases above. Do not run Pinedra Collection's game installer as a second updater for the same runtime files. Shared Pinedra GPU/display settings remain upstream-owned. Automatic coordination between those two game installers is not claimed.

## Standard Downloader compatibility

Pinned Downloader source: `5d0771359ae396aaea64453e6791ac87781d78f4`. Source fingerprints and unmodified GPL source excerpts are retained in the regression fixture.

Standard Downloader accepts ZIP archives, not these upstream tar.gz packages. The adapter verifies the original archive, rejects links/devices, unsafe paths, collisions and unapproved members, checks the complete original SHA-256 manifest, and writes a deterministic ZIP containing the original file bytes. ZIP member mode bits preserve the source values. Original tar URLs and SHA-256 checksums stay in provenance; the original package is staged directly from GitHub for setup compatibility. Only the standard ZIP container is hosted by DownloaderPLUS. Its filename is content-addressed by the original archive SHA-256 so a later release cannot replace the ZIP referenced by an older database. GitHub download counters and API user objects are excluded from source identity; fresh unchanged live builds produce no changes.

The database uses **rootless selective ZIP extraction** with full original FAT-relative member paths. There is no empty target-folder record: the pinned Downloader path calculator indexes the first path character and cannot accept an empty path. Selective extraction always uses the archive and validates individual extracted files before replacing targets; it does not use unhosted per-member fallback URLs. Existing conventional archive validation retains its default requirement for declared target folders.

The updater does not execute post-install scripts or merge configuration files. Native executables do not gain Unix execute bits through Python ZIP extraction. Consequently automatic native runtime updates are supported only on the normal executable FAT/exFAT installation profile. Permission-aware installations require the original installer and are not advertised as automatic. No symlinks occur in the verified current packages; a future link requires review rather than silent conversion.

## Ownership and layout

The two game modules contribute their approved files to Complete. The legacy Pinedra contributor has no files and only retains cleanup compatibility. STG collection authority remains excluded. Conventional Managed outputs, all STG artifacts and G-NET are byte-preserved. The earlier Complete integration added 48 file destinations (2,220 → 2,268). Installer cleanup now reduces Complete to 2,266 file destinations; its 700 primary MRAs, 1,371 alternatives and 141 RBF records are unchanged. Original runtime source ZIPs, setup scripts and native payloads remain byte-identical. Standalone databases replace three old navigation guidance records with two individual Arcade MGL shortcuts, and their manifests record the new Complete approval.

`pinedra-gpu` owns no files or configuration. Its stable ID and URL remain as an empty cleanup database so old users retire their tracked helper without a 404. The official `pinedra_gpu` database exclusively maintains Pinedra files; existing user configuration is untouched.

`naomi-mvc2` and `naomi-cvs2` own the original game programs at the SD-card root, original `_Other` MGL files, upstream setup script, games/<game> runtime, original manifests, documentation and licenses. MVC2 also owns the optional `downloaderplus_mvc2_setup_unlock_all` helper. Both game modules own a staged original package/checksum and a byte-identical copy of each original Arcade MGL under `_SEGA NAOMI`. Exact file inventories, modes and hashes are in each generated provenance manifest. There are no owned ROM, CHD, disc, VMU, save, cfg, env.txt, controller-map, MiSTer.ini or Pinedra-settings records.

Original MGL contents are preserved: shared Pinedra Collection RBF, `same_dir="1"` setname selecting the custom main, and synthetic `arcade`, `arcade-0008` or `dc` arguments. Wrapper source confirms these are mode tokens, not ordinary MRA file paths. Original launchers remain in `_Other`. `_Arcade/_Arcade Systems/_SEGA NAOMI/` contains only MVC2 and CVS2 Arcade MGL copies. They retain the exact original RBF, setname and synthetic `arcade` argument, without opening the Pinedra Collection menu. Physical launch verification from this additional directory remains outstanding. No user-facing folder uses the research label.

## Initial setup and unlock behavior

Initial setup is explicit and follows the original installers. CVS2 has no custom setup; MVC2 retains only its optional Setup + Unlock All helper. The original Pinedra setup owns daemon/startup changes; the original gibletto installer owns its initial MiSTer.ini section/backup behavior. Companion setup verifies the original staged package, checks a sufficiently recent Pinedra dependency, and invokes the unchanged original installer. An existing game section is left untouched. Runtime updates thereafter require no post-install execution on the supported filesystem profile.

MVC2's original config parser reads `unlock = all` and enables its host unlock flag. The companion setup adds this option only when absent, preserving any explicit user choice and all existing bytes. It does not publish mvc2.cfg as a managed file. Repeated setup with an existing preference makes no cfg changes; Update All never claims it. Symbolic-link or nonregular configs require manual review. Test fixtures use synthetic user settings, saves, mappings and game-data sentinels; no commercial files are used.

## Limits and acceptance gates

**BLOCKED profiles:** automatic updates on permission-aware filesystems; simultaneous management of game runtime files by Pinedra Collection and DownloaderPLUS; unvalidated physical launch behavior of the additional Arcade Systems shortcuts. The original `_Other` route remains available. Complete enrollment delivers the approved runtime files and optional MVC2 helper without automatically enabling the official Pinedra subscription or running initial setup.

**NEEDS VALIDATION on physical MiSTer:** official Pinedra first install/startup, both native first installs, upgrades, repeated Update All, permission/mount behavior, original setup after updates, interrupted-update repair, uninstall/reinstall, input mappings, display/audio, missing/outdated dependency messages, and fresh MVC2 all-fighters character selection. No physical gameplay or installation acceptance is claimed.

The [installation guide](naomi-pinedra.md) covers data locations, supported ownership, upgrades, recovery and uninstall behavior. Original game ports and custom MiSTer programs retain their upstream AGPL/GPL notices, source patches and references. No GPU binaries, commercial game data, BIOS, keys or proprietary SDK files are rehosted.

## Direct Scripts-menu first run

Both unchanged gibletto scripts search for `<game>-mister-*.tar.gz` beside themselves, then in their other supported locations, selecting the most recently modified match. DownloaderPLUS now installs the original versioned tar assets and their exact published SHA-256 files into `Scripts/`. The optional MVC2 Setup + Unlock All helper verifies its named archive. Original tar bytes and URLs are preserved; the runtime ZIP remains a separate deterministic repackaging for ordinary Update All runtime maintenance. No setup script is executed by Downloader.

The original installers were exercised without arguments in isolated test roots, including a CVS2 0.3.1 upgrade, repeated setup and user-file preservation. The original MVC2 installer does not add `unlock = all`; the companion alone adds that default when absent. Old tracked versioned assets and former hidden cache records retire through normal Downloader cleanup and deletion preferences. Untracked archives remain untouched. Real Scripts-menu execution on MiSTer still needs UAT.

Installer cleanup removes Pinedra/CVS2 custom setup records, renames the optional MVC2 record, and preserves the exact original release archives, SHA-256 files, setup scripts, runtime bytes and launchers. The MVC2 banner identifies its purpose and retains all config-preservation rules. UAT must confirm all fighters, colors and stages as well as direct launcher and original installer behavior.

## Exclusive official Pinedra ownership

The official `[pinedra_gpu]` database exclusively supplies all Pinedra installation files, including `Scripts/pinedra_setup.sh`. The setup record briefly delivered in PR #40 is removed from both DownloaderPLUS databases. Regression tests execute the pinned Downloader retirement/ownership logic and confirm the script is retained when an official or other stored database still owns it. Without another owner, normal deletion preferences apply. Complete returns from 2,267 to 2,266 file destinations; every other record and all MVC2/CVS2 source payloads remain unchanged. Enable the official database and run Update All before manually running `pinedra_setup`.
