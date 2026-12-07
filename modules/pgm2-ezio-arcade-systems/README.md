# PGM2 (Ezio)

Installs the preserved PGM2 release by Eizo Chiu from [PGM & PGM2 MiSTer FPGA Community Preservation Project](https://github.com/hyp36rmax/PGM-Mister-EZIOCHIU).

The five games are DoDonPachi Dai-Ou-Jou Tamashii, Knights of Valour 2 New Legend, Knights of Valour 3, Oriental Legend 2 and The King of Fighters '98 Ultimate Match HERO. Seven alternatives retain their original folders and filenames.

MRAs install in `_Arcade/_Arcade Systems/_PGM2 (EZIO)/`. The original required `PGM2.rbf` installs in `_Arcade/cores/`. This subscription works alone and is also included in Arcade Systems Complete. Existing PGM1 subscriptions and their three core families stay unchanged.

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/pgm2-ezio-arcade-systems]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/pgm2-ezio-arcade-systems/pgm2-ezio-arcade-systems.json.zip
```

Run Update All normally. Supply the game files listed in each original MRA; DownloaderPLUS does not include ROMs or BIOS files. MRA contents, controls, DIP switches, NVRAM and video settings are unchanged. Use the matching preserved core and MRAs together. Physical MiSTer installation and gameplay still need validation; PGM1-specific hardware advice is not a PGM2 compatibility claim.

The former Reserve `_READ ME.txt` retires through normal Downloader cleanup, subject to deletion settings and other subscriptions' ownership. If deletion is disabled, the old guidance may remain. User-created files are not removed.

Tamashii is a separately reviewed STG candidate. This module does not change the STG collections or master. Original attribution and the source notice are retained in [UPSTREAM-NOTICE.txt](UPSTREAM-NOTICE.txt).
