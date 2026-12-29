# SEGA NAOMI — Capcom vs. SNK / Pro

Native ARM/Pinedra game integration, included in Arcade Systems Complete. This is a game port, not a general-purpose FPGA hardware core. The official Pinedra database retains GPU, driver, library and setup ownership. No Pinedra payloads are duplicated here.

Destination: `_Arcade/_Arcade Systems/_SEGA NAOMI/`. Organized shortcuts use `Capcom vs. SNK Arcade (Pinedra).mgl` and `Capcom vs. SNK Pro Arcade (Pinedra).mgl`. Original upstream arcade launcher bytes are retained. Other upstream launchers remain at their original locations.

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/naomi-cvspro]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/naomi-cvspro/naomi-cvspro.json.zip
```

This subscription includes the existing non-overwriting official Pinedra enrollment record. Run Update All again to discover that subscription, then run the original Pinedra setup and the game's original setup once from Scripts. DownloaderPLUS does not execute installation scripts. Later Update All runs update managed runtime files directly on the supported executable FAT/exFAT profile.

Original release archives, checksums, applicable signatures, setup scripts, ARM programs, custom MiSTer Main, manifests and notices are preserved. Game data, saves, settings, controller mappings and MiSTer.ini are outside DownloaderPLUS file ownership. Physical launch, performance and Update All acceptance remain outstanding.

See the [native game installation guide](../../docs/naomi-pinedra.md) and [source verification report](../../docs/native-runtime-expansion.md).
