# Pinedra GPU setup

Installs only the official `Scripts/pinedra_setup.sh` from the original Pinedra database URL, with its unchanged filename, payload, size and verified checksum. Arcade Systems Complete includes the same record. Run `pinedra_setup` yourself from MiSTer's Scripts menu after Update All; it is never executed automatically.

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/pinedra-gpu]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/pinedra-gpu/pinedra-gpu.json.zip
```

Pinedra's GPU binaries, driver, libraries and updates remain under its official subscription, which users enable through normal Downloader configuration:

```ini
[pinedra_gpu]
db_url = https://pinedra.ai/install/pinedra_gpu.json.zip
```

Keep existing settings and avoid duplicate sections. DownloaderPLUS does not create or modify the root INI, provide a custom registration helper or mirror GPU binaries. Previously tracked custom helper records still retire through normal reconciliation. See the [official subscription guide](../../docs/pinedra-subscription-registration.md) and [game installation guide](../../docs/naomi-pinedra.md).
