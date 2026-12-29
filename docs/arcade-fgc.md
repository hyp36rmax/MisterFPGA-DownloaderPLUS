# Arcade FGC

**Arcade FGC — Built for the FGC. Focused on arcade accuracy.**

A curated fighting game collection for tournaments, casual FGC events, arcade locations and home setups. Original gameplay, timing and reliable operation matter more than a longer game list.

## Install

Add this independent subscription to your existing Downloader configuration:

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/arcade-fgc]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/arcade-fgc/arcade-fgc.json.zip
```

Run Update All normally. Arcade FGC is separate from Arcade Systems Complete, Coin-Op Collection and every STG subscription.

```text
/media/fat/
├── _@rcade FGC/
│   ├── cores/
│   ├── _alternatives/
│   ├── Capcom vs. SNK 2 Arcade (Pinedra).mgl
│   ├── Marvel vs. Capcom 2 Arcade (Pinedra).mgl
│   └── original Coin-Op game MRAs
└── _Arcade/
    └── cores/
```

The root folder name is intentional. The maintainer approved collection-local copies of the required Coin-Op cores because MiSTer's MRA loader searches the first underscore folder's own `cores/` directory. Existing `_Arcade/cores/` files remain untouched. These are original upstream downloads, not changed binaries.

NAOMI uses the existing game runtimes and official Pinedra installation. This subscription reuses their managed destinations and installers; it does not create another native runtime. Follow the existing [NAOMI setup instructions](naomi-pinedra.md). Initial setup is manual. Update All does not run setup scripts. User configurations, game data and saves remain user-owned.

## Games and alternatives

The version 1 [FGC master](arcade-fgc-master.md) contains 33 approved titles: three CPS1, two CPS1.5, twenty CPS2, six CPS3 and two NAOMI games.

Each title has one flat primary entry. Coin-Op filenames remain unchanged. Native primary and alternative shortcuts use full game names; MiSTer sorts visible filenames alphabetically. Regional versions and revisions retain their original recursive `_alternatives/` hierarchy. NAOMI alternatives are grouped by full game name and include Dreamcast launchers and the original Capcom vs. SNK 2 USA arcade launcher. Original source bytes and filenames remain unchanged; only organized destination labels change.

The [generated inventory](../dist/arcade-fgc/coverage.md) records current MRA/MGL, alternative, folder and dependency counts, and every primary filename and revision. This is a file inventory, not a tournament compatibility claim.

## Filters

DownloaderPLUS preserves Coin-Op's filter configuration, tags and authorization requirements. Use supported filters in your normal MiSTer Downloader configuration. Original account/device requirements still apply; this subscription provides no keys or entitlement service.

A separate subscription does not automatically inherit another database's scoped preferences. Global `[MiSTer]` preferences remain supported. No configuration is edited and no exclusions are silently removed. Source defaults currently exclude the indexed Coin-Op selection; NAOMI launchers and native installation records remain eligible under those defaults. User-defined positive global filters can also affect untagged native files, as they do in the existing NAOMI subscriptions.

## Primary revision review

Upstream primaries are retained exactly. The builder stops if a primary filename changes, so a revision preference cannot silently replace the reviewed selection.

**UNDER EVALUATION:** upstream's 3rd Strike primary is Europe 990608, NO CD. Its original 990512 regional alternatives remain available. Community reports describe gameplay differences between these revisions; see the [SuperCombo revision discussion](https://archive.supercombo.gg/t/sfiii3nr1-vs-sfiii3ur1-mame-rom-clarification/174924). A 990512 primary is a review candidate, not an applied change or an independently verified event standard.

Super Turbo's upstream World 940223 primary is retained alongside its official regional alternatives. All 33 primary choices require the event operator's approval before competitive use. The current selection is a reproducible upstream baseline.

## Validation status

- **VALIDATED:** source hashes/sizes, MRA/core associations, original filters, native package integrity, installer ownership, destination collisions and repeat-build determinism.
- **UNDER EVALUATION:** competitive revision selection and event settings.
- **PENDING VALIDATION:** physical MiSTer launching, measured timing/latency, PCB comparisons and gameplay acceptance.

Statuses belong in reports, not filenames. Upstream results and independent DownloaderPLUS measurements must be recorded separately. No independent numerical accuracy, PCB parity or tournament-readiness result is claimed.

## MiSTer and event acceptance plan

Record the MiSTer build, FPGA/SDRAM configuration, core/runtime checksums, display, controller, revision and operator settings for every station.

| Check | Evidence to record | Current status |
|---|---|---|
| Root navigation | Folder visibility, @/spaces and placement before Arcade | PENDING VALIDATION |
| MRA launch | Primary and nested alternatives resolve collection-local cores | PENDING VALIDATION |
| MGL launch | Arcade and alternative launchers resolve the existing Pinedra runtime | PENDING VALIDATION |
| ROM and authorization lookup | Original ROM definitions, external paths and authorized keys resolve | PENDING VALIDATION |
| Persistence | DIP/service settings, saves and native configuration survive restart and Update All | PENDING VALIDATION |
| PCB comparisons | Board/revision identity, matched settings and attribution for upstream results | PENDING VALIDATION |
| Timing and inputs | Native refresh/speed, measurement method, latency and stick/controller compatibility | PENDING VALIDATION |
| Gameplay, audio and video | Mechanics, known discrepancies and matched display/audio settings | PENDING VALIDATION |
| Station consistency | Identical fingerprints, revisions, settings and measured behavior | PENDING VALIDATION |
| Operator functions | Coin, credit, start, service and free play where supported | PENDING VALIDATION |
| Reliability | Cold boot, restart, interrupted updates and extended gameplay duration/results | PENDING VALIDATION |
| MVC2 configuration | Existing explicit unlock choice preserved; optional Unlock All tested in character select | PENDING VALIDATION |

Commercial deployment remains subject to upstream licenses and applicable permissions.

## Source and update architecture

`data/arcade-fgc-master.json` is versioned, with stable row IDs and approved primary filenames and source/core identities. It is the authority for matching and future approved expansion. A changed primary or expanded title list requires review and a versioned master change. The initial game list does not grow automatically.

The builder reuses Coin-Op verification, Downloader packaging, native release integrity and aggregation helpers. Alternatives are matched by verified core family; original MRA bytes and current authoritative cores are checked. New official alternatives can enter approved families. Suspected modified versions and large alternative-inventory losses stop publication for review.

The source manifest records the database, verified MRA evidence, core checksums and native release snapshots. Offline replay reconstructs the output and verifies resources. Native archives are referenced from the existing standalone distributions; FGC publishes no second native package.

The existing scheduled updater discovers `arcade-fgc`. Its classification holds also hold FGC. Native changes refresh FGC before whole-distribution validation. The existing protected publication workflow remains responsible for release approval.

Core retirement follows normal Downloader tracking and deletion preferences. Only obsolete tracked paths are candidates. Untracked files, ROMs, keys, BIOS files, saves and settings are not removed. When deletion is disabled, old tracked cores may remain and need manual review because MiSTer selects matching dated cores by filename.

## Root compatibility evidence

Inspection is pinned to [MiSTer main 461d253](https://github.com/MiSTer-devel/Main_MiSTer/blob/461d253f0064898754e9c5ee3ce30521f7c69838/support/arcade/mra_loader.cpp). `set_arcade_root`, `get_arcade_root` and `get_rbf` establish collection-local core lookup. Original ROM lookup uses the normal games directory; persistence identities and upstream XML remain unchanged.

The [file scanner](https://github.com/MiSTer-devel/Main_MiSTer/blob/461d253f0064898754e9c5ee3ce30521f7c69838/file_io.cpp) recognizes MRA/MGL extensions and compares displayed names without case sensitivity. With original labels, @ sorts before A. Customized labels and the installed build still need physical confirmation. Native MGLs retain their root-relative `pinedra/config/Pinedra Collection` dependency and original settings identity.

Pinned sources, checksums and path tests are in `tests/fixtures/arcade-fgc-2026-12-14/`. Source inspection is not physical acceptance.

## Build and verify

```sh
python tools/build.py --module arcade-fgc
python tools/verify_dist.py
python tools/validate.py --module arcade-fgc --manifest dist/arcade-fgc/manifest.json --generated dist/arcade-fgc/arcade-fgc.json.zip
python -m unittest discover -s tests -p test_arcade_fgc.py -v
```

Original implementations and distributions remain credited to [Coin-Op Collection](https://github.com/Coin-OpCollection/Distribution-MiSTerFPGA), [gibletto](https://github.com/gibletto) and [Pinedra](https://pinedra.ai/). DownloaderPLUS preserves their restrictions and distributes no game ROMs, BIOS files or keys.
