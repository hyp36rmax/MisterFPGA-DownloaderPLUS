# SEGA NAOMI — Marvel vs. Capcom 2

Native ARM/Pinedra integration, included in Arcade Systems Complete with the same managed files. The official Pinedra subscription and explicit initial setup are still required.

See the [installation and ownership guide](../../docs/naomi-pinedra.md) and [source audit](../../docs/naomi-pinedra-audit.md). The original `_Other` launchers remain available. `_SEGA NAOMI` contains the approved individual game shortcuts. MVC2 and CVS2 use their full titles in this organized folder; the original `_Other` launchers and runtime paths remain unchanged.

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/naomi-mvc2]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/naomi-mvc2/naomi-mvc2.json.zip
```

Original gibletto runtime files, licenses and manifests are preserved. User-supplied game data, settings and mappings are outside DownloaderPLUS ownership. Automatic runtime updates require the normal executable FAT/exFAT installation profile.

Run the original `mvc2_setup` from Scripts; its original versioned archive and published checksum are installed beside it. Optionally run `downloaderplus_mvc2_setup_unlock_all` to run the original MVC2 installer and add its unlock default without replacing existing settings.

The optional Unlock All helper has a reported filesystem-check rejection on MiSTer. See the [open hardware/runtime limitation](../../docs/naomi-pinedra.md#mvc2-unlock-default); this is not yet verified as working on that installation.
