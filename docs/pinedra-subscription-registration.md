# Official Pinedra subscription

Enable Pinedra through MiSTer's normal Downloader configuration. Keep an existing subscription and its custom options. Do not add the section twice:

```ini
[pinedra_gpu]
db_url = https://pinedra.ai/install/pinedra_gpu.json.zip
```

The standard Downloader reads `downloader.ini`, `downloader/*.ini` and root `downloader_*.ini` files on its next run. Existing user-managed `downloader_pinedra_gpu.ini` files remain valid. DownloaderPLUS does not create, distribute, overwrite or remove this configuration.

## Install

1. Enable the official Pinedra subscription and Complete or the individual game modules.
2. Run Update All.
3. Run Pinedra's original `pinedra_setup` from Scripts once for startup and menu initialization.
4. Run the original `cvs2_setup` and/or `mvc2_setup` from Scripts.
5. Optionally run `downloaderplus_mvc2_setup_unlock_all` for MVC2's unlock default.
6. Launch through `_SEGA NAOMI` or the original `_Other` entries.

Pinedra maintains its own FPGA core, drivers, libraries, Collection and updates. DownloaderPLUS distributes approved gibletto files; users execute the original installers. No setup script executes during Update All.

## Existing DownloaderPLUS subscriptions

The old `pinedra-gpu` database ID and artifact URL are retained as an empty cleanup compatibility database. It installs no scripts or GPU binaries and does not enable the official subscription. Existing legacy subscribers can run Update All once to retire their tracked helper through normal reconciliation before removing that legacy subscription. Complete retires its previously owned helper through the same mechanism. User-owned Pinedra configuration remains untouched; deletion preferences, shared ownership and untracked-file protection remain effective.

The earlier [Downloader source inspection](https://github.com/MiSTer-devel/Downloader_MiSTer/blob/5d0771359ae396aaea64453e6791ac87781d78f4/src/downloader/config_reader.py) and pinned regression evidence remain available for standard configuration discovery. Physical MiSTer startup and gameplay UAT are separate acceptance checks.

## Pinedra ownership handoff

Enable the official `[pinedra_gpu]` subscription and run Update All before launching `pinedra_setup` from Scripts. The official database provides that script and every Pinedra core, driver and library. DownloaderPLUS no longer publishes any of those file records.

The previously tracked `Scripts/pinedra_setup.sh` record retires from both DownloaderPLUS stores through normal reconciliation. Downloader checks other database stores before deleting a retired file: an existing official owner keeps the file in place. Without another owner, normal deletion preferences apply; the official subscription downloads its copy when enabled. Enable and update that subscription before relying on the script. User-managed Pinedra INI files and untracked files are unchanged. No custom deletion or automatic script execution is added.

See the [PND-R02 cleanup inventory and ownership evidence](pinedra-final-cleanup.md) for retained compatibility artifacts and historical findings.
