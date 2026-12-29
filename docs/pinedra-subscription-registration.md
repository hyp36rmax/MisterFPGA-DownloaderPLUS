# Official Pinedra subscription

Arcade Systems Complete and the standalone DownloaderPLUS `pinedra-gpu` module deliver `/media/fat/downloader_pinedra_gpu.ini` with these exact contents:

```ini
[pinedra_gpu]
db_url = https://pinedra.ai/install/pinedra_gpu.json.zip
filter = pinedra vr2core
```

The ordinary file record uses `overwrite: false`. Existing destination files remain unchanged during normal updates. No registration helper, conditional subscription logic or automatic setup execution is used. DownloaderPLUS supplies only enrollment metadata. The official `pinedra_gpu` database owns every Pinedra installation file and future update.

## Install

1. Enable Arcade Systems Complete, or the individual game modules plus DownloaderPLUS `pinedra-gpu`.
2. Run Update All to receive the drop-in and game files.
3. Run Update All again. Downloader reads the root drop-in and downloads Pinedra from its official database.
4. Run the original `pinedra_setup` from Scripts once.
5. Run `cvs2_setup`, `mvc2_setup`, or the optional `downloaderplus_mvc2_setup_unlock_all`.
6. Launch through `_SEGA NAOMI` or the original `_Other` entries.

Configuration is read before downloads begin, so a file delivered during one run becomes active on the next run. An existing official subscription can download Pinedra on the first run. Nothing executes automatically.

## Existing subscriptions and settings

DOA2 needs SPEC VR2. The official database's default `pinedra` filter excludes the `vr2core` files. New enrollment includes `filter = pinedra vr2core` so the official database supplies both the base installation and SPEC VR2. DownloaderPLUS does not distribute those files.

An existing subscription is preserved. Add `vr2core` to its active filter once, retaining any other filter choices. If there is no explicit filter, use `filter = pinedra vr2core`. Edit the existing `[pinedra_gpu]` section rather than adding a duplicate. A section in `downloader.ini` takes precedence over the root drop-in. Run Update All, confirm `/media/fat/pinedra/vr2core/Pinedra SPEC VR2.rbf` exists, then rerun `doa2_setup`. Your Arcade Systems Complete section does not change.

Downloader reads `downloader.ini`, `downloader/*.ini` and root `downloader_*.ini` files. It keeps the first database section according to its normal precedence rules. A main-file subscription takes precedence over a duplicate drop-in; earlier discovered drop-ins retain their options. The distributed section retains the official ID and URL.

An existing `downloader_pinedra_gpu.ini` is not repaired or replaced. Custom filters, alternate URLs and incomplete files remain unchanged. If that file is invalid, correct it yourself before the next run. This avoids overwriting user choices. MVC2/CVS2 game configuration and MiSTer.ini are not managed by this enrollment record.

## Ownership and cleanup

Complete and the standalone enrollment module use the same drop-in destination, hash, size, URL and overwrite flag. Overlapping subscriptions do not supply competing contents. No official Pinedra payload is present in either database.

Old DownloaderPLUS helper and `Scripts/pinedra_setup.sh` claims continue to retire through normal reconciliation. An existing official owner or official delivery in the same run protects the original setup script. Deletion preferences and untracked-file protection remain effective.

The newly installed drop-in is a tracked file. If it is later retired or explicitly uninstalled, normal Downloader deletion preferences and other database claims apply. Removing a subscription alone does not uninstall it. `overwrite: false` prevents normal replacement; it is not a promise that an explicitly uninstalled tracked file will be retained. Preserve a separate user-managed subscription before uninstalling enrollment if Pinedra should remain enabled. Integrity-repair modes may restore an edited tracked file; keep custom subscription options in your main Downloader configuration or another user-managed drop-in.

## Verification

The current inspected Downloader revision is `5d0771359ae396aaea64453e6791ac87781d78f4`. Tests execute its existing configuration discovery, duplicate handling, file validation and retirement branches. Fresh delivery, next-run discovery, repeated updates, existing custom and incomplete files, main-file precedence, shared ownership and deletion-disabled cleanup are covered. No source behavior is replaced with custom registration logic.

See the [historical cleanup audit](pinedra-final-cleanup.md) and [game installation guide](naomi-pinedra.md). Physical MiSTer Update All discovery, startup and gameplay remain UAT requirements.
