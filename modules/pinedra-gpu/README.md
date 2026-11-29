# Pinedra GPU prerequisite

Native ARM/Pinedra integration, included in Arcade Systems Complete with the same managed files. The official Pinedra subscription and explicit initial setup are still required.

See the [installation and ownership guide](../../docs/naomi-pinedra.md) and [source audit](../../docs/naomi-pinedra-audit.md). The original `_Other` launchers remain available. `_SEGA NAOMI` contains only the individual MVC2/CVS2 Arcade MGL launchers.

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/pinedra-gpu]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/pinedra-gpu/pinedra-gpu.json.zip
```

Pinedra remains owned and updated by its original `pinedra_gpu` subscription; this component only installs a duplicate-safe subscription helper. The game modules supply the individual Arcade MGL shortcuts.

After Update All, open Scripts and run `downloaderplus_pinedra_setup` once. Then run Update All again and the original `pinedra_setup`. No configuration editor is needed. Existing subscriptions and options are preserved. See the [registration audit](../../docs/pinedra-subscription-registration.md).
