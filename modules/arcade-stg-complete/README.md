# Arcade STG (Complete)

Independent MRA navigation at `_Arcade/_Arcade STG (Complete)/`, selecting qualifying TATE and YOKO rows from the maintained [canonical master](../../data/arcade-stg-master.json).

Uses the existing approved source inventories, authority holds, default-filter eligibility, matching and alternative ownership rules. No cores, ROMs, BIOS files or authorization keys are distributed. Keep normal upstream core installations enabled at `_Arcade/cores/` and follow their licensing requirements.

- [Coverage and availability](../../dist/arcade-stg-complete/coverage.md)
- [Matching results](../../dist/arcade-stg-complete/matches.json)
- [Pinned source provenance](../../dist/arcade-stg-complete/manifest.json)
- [Collection rules and verification](../../docs/arcade-stg-collections.md)

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/arcade-stg-complete]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/arcade-stg-complete/arcade-stg-complete.json.zip
```

Build with `python tools/build.py --module arcade-stg-complete`. Audit with `python tools/audit_stg_collection.py --module arcade-stg-complete`.

This subscription is independent of Arcade Systems Complete and of the other STG views. Primaries remain flat, recursive alternatives retain their hierarchy, and conflicting filenames fail publication. Choose STG Complete or individual orientations to avoid duplicate copies.

Taito F3 alternatives use `_alternatives/` at the destination. Original source paths and URLs remain unchanged. See [F3 path correction and cleanup](../../docs/taito-f3-alternatives.md).

The [approved CV1000, SKNS and ST-V refresh](../../docs/stg-cv1000-skns-stv.md) includes only the listed shooter families. CV1000 remains experimental Managed / Hybrid; SKNS remains Reserve / Assets. Install their required cores through the corresponding system modules or Arcade Systems Complete. This collection owns no RBFs.
