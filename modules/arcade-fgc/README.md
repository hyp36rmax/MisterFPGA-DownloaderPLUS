# Arcade FGC

Built for the FGC. Focused on arcade accuracy.

An independent 33-title collection at `_@rcade FGC/`. Coin-Op MRAs use original cores in `_@rcade FGC/cores/`; existing `_Arcade/cores/` files remain untouched. NAOMI reuses the existing game distributions and official Pinedra installation.

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/arcade-fgc]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/arcade-fgc/arcade-fgc.json.zip
```

Run Update All normally. Initial NAOMI setup remains manual. Original filters and authorization requirements remain in effect. User settings, saves and game data stay user-owned.

- [Installation, source rules and MiSTer acceptance](../../docs/arcade-fgc.md)
- [Approved master](../../docs/arcade-fgc-master.md)
- [Generated inventory and revision report](../../dist/arcade-fgc/coverage.md)
- [Source provenance and checksums](../../dist/arcade-fgc/manifest.json)

Build with `python tools/build.py --module arcade-fgc`. The collection stays separate from Arcade Systems Complete, Coin-Op Collection and all STG collections.

Source integrity is validated. Physical gameplay, PCB parity and tournament acceptance remain pending.
