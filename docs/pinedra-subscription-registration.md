# Pinedra subscription registration

## Installation

1. Run Update All with Arcade Systems Complete or the individual `pinedra-gpu` subscription.
2. Open Scripts and run `downloaderplus_pinedra_setup` once. It creates `/media/fat/downloader_pinedra_gpu.ini` only when there is no existing Pinedra subscription or conflicting file. No configuration editor is needed.
3. Run Update All again. The official Pinedra subscription is read at startup and downloads its own GPU, driver, libraries and Collection.
4. Run the original `pinedra_setup` from Scripts once to initialize Pinedra startup and its menu. Continue with the original game installers as described in the [NAOMI guide](naomi-pinedra.md).

A fresh root file contains exactly:

```ini
[pinedra_gpu]
db_url = https://pinedra.ai/install/pinedra_gpu.json.zip
```

If Pinedra is already configured in `downloader.ini`, `downloader/*.ini` or a root `downloader_*.ini`, the helper keeps that subscription and every existing option. It does not create another root file. The helper reports duplicate sections, an unexpected URL, an unreadable/nonregular configuration or an incomplete existing root file without replacing it. Custom launchers/configuration paths and extra drop-in lists require review rather than a guessed root registration.

## Why registration remains a one-time Scripts step

Fully automatic, conditional registration is not supported by the inspected standard Downloader. A database can deliver a root drop-in that is discovered on the next run, but it cannot first inspect all existing subscription locations and preserve their choices. `overwrite = false` protects only the destination file; it cannot prevent a duplicate subscription in another configuration. The root INI therefore remains user configuration, never a DownloaderPLUS database payload. Repeated Update All does not reset or claim it. The helper is delivered identically by Complete and the individual module and is never executed automatically.

The helper uses a no-clobber create. If registration is interrupted, it reports failure. An existing partial file is retained and a retry refuses to replace it; review that file before retrying. There is no automatic removal of user configuration.

## Verified Downloader behavior

Inspection: 2026-11-29, current upstream revision `5d0771359ae396aaea64453e6791ac87781d78f4`.

- [ConfigReader](https://github.com/MiSTer-devel/Downloader_MiSTer/blob/5d0771359ae396aaea64453e6791ac87781d78f4/src/downloader/config_reader.py) reads the base configuration first, then sorted `downloader/*.ini` entries, then sorted root `downloader_*.ini` entries, plus explicitly configured extra drop-ins. Duplicate database IDs across files keep the first definition and report the later one as ignored. The registration helper refuses duplicates rather than add another ignored section.
- [Main](https://github.com/MiSTer-devel/Downloader_MiSTer/blob/5d0771359ae396aaea64453e6791ac87781d78f4/src/downloader/main.py) reads configuration before starting the download run. A newly created root drop-in becomes available on the next normal invocation.
- [File processing](https://github.com/MiSTer-devel/Downloader_MiSTer/blob/5d0771359ae396aaea64453e6791ac87781d78f4/src/downloader/jobs/process_db_index_worker.py) applies `overwrite = false` to an existing destination file. It provides no cross-configuration subscription registration transaction.

Unmodified source excerpts and SHA-256 provenance are retained in `tests/fixtures/pinedra-subscription-2026-11-29/`. Tests execute the original discovery, INI parsing and duplicate handling, and exercise the helper against isolated configuration roots, including interrupted writes and custom settings. Physical Scripts-menu and startup validation remain MiSTer UAT tasks.

Pinedra binaries remain upstream-owned. MVC2/CVS2 versions, original installers, native executables, launchers, unlock behavior, MRA/RBF modules, G-NET and STG are unchanged.
