# Pinedra GPU subscription

This compatibility module keeps its existing database ID and URL and delivers one file: `/media/fat/downloader_pinedra_gpu.ini`. Arcade Systems Complete includes the identical record.

```ini
[pinedra_gpu]
db_url = https://pinedra.ai/install/pinedra_gpu.json.zip
filter = pinedra vr2core
```

For individual enrollment, add this DownloaderPLUS section. Complete already includes it:

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/pinedra-gpu]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/pinedra-gpu/pinedra-gpu.json.zip
```

The record uses `overwrite: false`. An existing file is preserved during normal updates, including custom options or an alternate URL. Downloader handles duplicate database sections using its normal precedence rules. No registration scripts or conditional subscription logic are added.

Run Update All once to receive the drop-in, then again to download Pinedra through its official database. Run the original `pinedra_setup` from Scripts yourself. DownloaderPLUS distributes no Pinedra binaries, drivers, libraries or setup scripts.

See the [enrollment and cleanup guide](../../docs/pinedra-subscription-registration.md) for existing subscriptions and tracked-file behavior, and the [game installation guide](../../docs/naomi-pinedra.md).
