# SEGA NAOMI

One subscription for the approved MVC2 and CVS2 native MiSTer distributions and the existing Pinedra subscription registration drop-in. The direct Arcade launchers stay under `_Arcade/_Arcade Systems/_SEGA NAOMI/`; original `_Other` launchers remain available.

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/sega-naomi]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/sega-naomi/sega-naomi.json.zip
```

This module reuses the existing Arcade Systems aggregate engine. It discovers approved native-runtime contributors at the NAOMI destination through the registry and references their original managed records and archive URLs. It introduces no new runtime updater, duplicate binary resources or installer. Individual `naomi-mvc2`, `naomi-cvs2` and `pinedra-gpu` subscriptions remain available. Complete retains the original contributor subscriptions rather than including this aggregate again.

Pinedra's official database owns its FPGA binaries, driver, libraries and `pinedra_setup.sh`. This subscription supplies only the existing non-overwriting root registration drop-in for Pinedra, along with the approved native game distributions. Run Update All, then perform the existing one-time initial setup from Scripts. No script runs automatically. Future managed game updates use normal Downloader extraction, preserving user data and configurations.

See the [NAOMI installation and update guide](../../docs/naomi-pinedra.md) for initial setup, MVC2's optional Unlock All helper and cleanup rules. Physical MiSTer Update All and gameplay UAT remain outstanding.
