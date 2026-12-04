# SEGA NAOMI and Pinedra final ownership cleanup

<!-- documentation: historical -->
> Historical report. Original inspection: November 29, 2026. Scope: PND-R02 cleanup after PRs 35–40. Since then, the formerly empty compatibility database now delivers the non-overwriting root subscription drop-in; official Pinedra payload ownership remains exclusive. Counts, revisions and conclusions below remain evidence from that inspection, not current installation instructions. See [current guidance](pinedra-subscription-registration.md).

Historical report: subscription enrollment now uses the root drop-in. See the [current enrollment guide](pinedra-subscription-registration.md). Earlier zero-file and manual-enrollment findings below describe the inspected baseline.

## Current installation

DownloaderPLUS manages the MVC2/CVS2 game distributions. The official Pinedra database manages the entire Pinedra installation.

1. Enable the official database, preserving an existing section and its user settings:

   ```ini
   [pinedra_gpu]
   db_url = https://pinedra.ai/install/pinedra_gpu.json.zip
   ```

2. Enable Arcade Systems Complete. Individual MVC2/CVS2 subscriptions remain supported for selective installation.
3. Run Update All. Pinedra's official database supplies its scripts, GPU cores, drivers, libraries and Collection.
4. Run the original `pinedra_setup` from Scripts.
5. Run `mvc2_setup`, `cvs2_setup`, or the optional `downloaderplus_mvc2_setup_unlock_all`.
6. Launch from `_SEGA NAOMI` or the original `_Other` entries.

No custom Pinedra registration or initialization script is supplied. Nothing executes automatically during Update All. User-managed INI files, game configuration, ROMs, saves, VMU data, controller mappings and disc images remain untouched.

## Ownership handoff and legacy database

The stable DownloaderPLUS `pinedra-gpu` ID and URL remain temporarily as a zero-file compatibility database. This allows existing stores to retire old file claims instead of failing with a missing database URL. It is not a fresh-install dependency and does not enable the official subscription. Existing subscribers can update it once to reconcile tracked records before removing that legacy configuration entry.

`Scripts/pinedra_setup.sh` is absent from both DownloaderPLUS inventories. The pinned Downloader reconciliation logic treats its former DownloaderPLUS record as obsolete, then checks every other stored database owner before physical deletion. Tests name the official owner `pinedra_gpu` and confirm its claim keeps the script in place, including the case-insensitive shared-path check. This protection also covers dormant stored owners. Current-run file delivery protects a newly enabled official subscription even when it had no prior stored claim; that case is tested separately. Without another owner, normal deletion preferences apply; no custom remover or ownership bypass is introduced. Enable the official database and run Update All before relying on its script. Physical handoff still needs MiSTer UAT.

The recorded PR #40 cohort is replayed in upgrade tests: Complete drops from 2,267 to 2,266 file destinations, exactly the duplicated Pinedra setup path. Every other historical file and folder record is preserved. Fresh and repeated builds match published outputs and preserve unrelated distribution/data files. The historical fixture is not a freeze on future approved game updates.

## PR #35–40 audit

| Historical change | Final treatment |
|---|---|
| #35 native game packaging and original launchers | Retain verified original runtime payloads, manifests, licenses and source URLs. |
| #35 custom Pinedra/CVS2 setup helpers | Already removed; regression checks prevent their return. |
| #35 hidden `package.tar.gz` and checksum cache | Already absent from current databases. Normal tracked-file retirement applies; no wildcard device cleanup. |
| #36 Complete integration and two direct Arcade launchers | Retain unchanged game records and both `_Other` routes. |
| #37 versioned installer archives/checksums in Scripts | Retain original upstream filenames/bytes and original argument-free installers. |
| #38 registration helper | Implementation remains deleted. Keep only source excerpts still used to test normal official configuration discovery. |
| #39 optional MVC2 Setup + Unlock All | Retain current script and byte-preserving unlock behavior. |
| #40 duplicate official setup ownership | Remove DownloaderPLUS's record and script payload cache from provenance. Official database supplies the entire Pinedra installation. |

Removed unused artifacts: three unreferenced generated native `readme.txt` files; four unused native Downloader source copies; one duplicate registration-era Downloader source copy and its fingerprint entry. Active source excerpts, source-hash checks, registry baseline, original package fixtures and meaningful ownership tests remain.

Retained intentionally: the old content-addressed CVS2 0.3.1 runtime ZIP supports real upgrade tests and older published database URLs; it is not installed by current databases. The initial protected-file digest snapshot remains historical provenance, clearly labeled in its fixture README. Existing source/lifecycle reports remain useful technical evidence, with historical inspections distinguished from current installation instructions.

Physical MiSTer installation, startup, Scripts-menu execution, gameplay, launchers and MVC2 fighters/colors/stages remain hardware acceptance checks. No gameplay or production acceptance is claimed.
