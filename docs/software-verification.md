# Software acceptance

The September 30, 2026 fixture results below are historical evidence. Use [current distribution facts](available-modules.md#complete-inventory) for installed inventories; the Build and verify section describes current commands. Native payload ownership is covered separately in the [NAOMI guide](naomi-pinedra.md).

The current navigation policy (version 4) uses `_Arcade/_Coin-Op Collection/` and publishes `dist/coinop-collection/coinop-collection.json.zip`. The permanent derived database identity and all upstream sources are unchanged. Required original core records are included at their standard locations; see the [core dependency correction](managed-core-dependencies.md). Original source authority and authorization requirements remain unchanged.

The approved September 30, 2026 upstream fixture is preserved unchanged under `tests/fixtures/` with its SHA-256 checked by an acceptance test.

Independent upstream/output comparison produces:

| Measure | Result |
|---|---:|
| Files | 332 → 332 |
| Folders | 76 → 76 |
| File destinations changed | 278 |
| Folder destinations changed | 72 |
| Non-Arcade destinations changed | 0 |
| Effective source URLs changed | 0 |
| URL fields materialized | 278 |
| Original core records included at standard locations | 54 |
| Hashes changed | 0 |
| Sizes changed | 0 |
| Tags changed | 0 |
| Tangles changed | 0 |
| Unexpected metadata differences | 0 |
| Approved database identity changes | 1 |

These counts are historical fixture assertions, not assumptions in the production builder. `dist/coinop-collection/manifest.json` records the current build's dynamically computed comparison and content digests.

The regression suite covers root and nested destinations, alternatives, cores, exact root folder relocation, spaces and URL encoding, non-Arcade entries, external storage markers, filter metadata and tag aliases, tangles, explicit URLs, URL materialization, identity, idempotence, input immutability, path and metadata tampering, duplicate keys, invalid archives, collision detection, malformed input, deterministic packaging, dynamic counts, no-op builds, and preservation of previous output on validation failure.

The Coin-Op regression suite passed locally on Python 3.12, including corrected-prefix enforcement, rejection of the earlier folder name, and neutral synthetic filter-preservation coverage. The generated ZIP was also accepted by the actual Downloader `DbEntity` parser from inspected revision `5d0771359ae396aaea64453e6791ac87781d78f4`; every one of its 332 materialized source URLs matched Downloader's own `calculate_url` result for the original key. A freshly fetched official snapshot matched the inspected fixture and produced an unchanged artifact on repeat build. Case-insensitive destination and file/directory collisions are rejected for MiSTer's filesystem.

Reproduction:

```sh
python -m unittest discover -s tests -v
python tools/build.py --module coinop-collection --upstream-file tests/fixtures/coinop-2026-09-30.db.json.zip --output-dir ../coinop-verification
python tools/validate.py --module coinop-collection --upstream tests/fixtures/coinop-2026-09-30.db.json.zip --generated ../coinop-verification/coinop-collection.json.zip
python tools/verify_dist.py
```

## Remaining hardware acceptance

With the normal Coin-Op installation enabled, verify the dedicated navigation folder, representative root and alternative MRAs, successful core lookup and ROM loading, and the intended filter selections. Confirm both installations remain accessible after a normal Downloader update. Software checks do not claim to establish these on-device results. The module is not considered fully hardware-verified until that acceptance is completed.

## Build and verify

Use Python 3.12 or newer for the complete suite. Install the hash-pinned Monocypher binding used to check signed native releases, then run these commands from the repository root:

```sh
python -m pip install --require-hashes --only-binary=:all: -r tools/requirements.txt
python -m unittest discover -s tests -v
python tools/build.py --module coinop-collection
python tools/verify_dist.py
python tools/audit_alternatives.py --live
```

To reproduce the inspected snapshot without networking and independently compare every field:

```sh
python tools/build.py --module coinop-collection --upstream-file tests/fixtures/coinop-2026-09-30.db.json.zip --output-dir ../coinop-verification
python tools/validate.py --module coinop-collection --upstream tests/fixtures/coinop-2026-09-30.db.json.zip --generated ../coinop-verification/coinop-collection.json.zip
```

Use `--output-dir <directory>` to build elsewhere. Use `python tools/build.py --all` to discover and build all modules from their configured upstream URLs.

Generated artifacts are `dist/<module>/<module>.json.zip` and `dist/<module>/manifest.json`. ZIPs contain exactly one `db.json` and use fixed metadata, sorted JSON keys, and stored compression for deterministic bytes across supported Python platforms. Input object ordering and upstream ZIP timestamps/compression do not produce needless changes. Arcade MRA/RBF bytes are fetched from upstream. Native MVC2/CVS2 runtime ZIP containers, the optional MVC2 setup helper, enrollment metadata and Reserve guidance are published by DownloaderPLUS under their documented policies; original release archives and checksums remain upstream-sourced.

## TAITO F3

The F3 regression verifies exact source selection, primary and regional alternative parity, unchanged payload metadata and original required core inclusion. STG checks prove that only five F3 shooter matches are added, the original master prefix is unchanged, and Complete remains the exact orientation union. The scoped source projection rejects shared default or tag-alias changes. See [F3 verification](taito-f3-inspection.md).

## XelaNotPu Namco

The Namco regression binds original System 12 XML bytes to upstream hashes and sizes, then checks platform/core classification, exact inventory, recursive alternatives, source metadata, original required core inclusion, Reserve retirement and Complete aggregation. All four systems transition to independent Managed modules after their source and payload checks pass. Existing Managed artifacts and STG authority boundaries remain protected. See [Namco verification](xelanotpu-namco-inspection.md).

## Sega Model 1 and CRT alternatives

Focused regressions verify the six original Model 1 pairs, pinned blob/hash evidence, exact core installation name, CRT pairing and hierarchy, Model 2/2A source parity, collisions, Complete integration, normal tracked-file retirement and deterministic builds. The loader selection predicate is checked against a pinned upstream source fixture. Hardware checks remain outstanding. See the [source review](sega-model1-inspection.md).

## Unified ZN database selection

The twelve reviewed ZN-family groups use XelaNotPu database selection with original required core records. Required core fingerprints and reviewed MRA counts fail closed on source changes. STG approvals retain their historical repository scopes; the shared database gains no collection authority. See [source verification and deployment limits](sony-zn-unified-integration.md).

## Required core installation

Complete and individual Managed subscriptions declare the original downloadable cores their MRAs need. Files stay under `_Arcade/cores/` and download directly from the source authority. Identical hash/size/URL records can be shared across subscriptions; conflicting records stop validation. Identical Coin-Op core payloads may also share an exact standard core path across immutable original-repository commit pins; all other source identity checks remain strict. See the [verified shared-core comparison](coinop-collection-december-refresh.md#shared-cores-and-normal-retirement). Core bytes are neither mirrored nor rebuilt. Approved Model 1/2B/2C installation filenames follow their documented upstream naming rules. STG and G-NET policies remain unchanged. See the [current source and core records](available-modules.md#source-and-core-records).

## Model 2B/2C verification

The Managed `sega-model2b` and `sega-model2c` modules use alphanu1’s approved `model2a` release directory through the existing public-distribution selector. Original MRA references isolate each hardware family; CRT pairs install under `_alternatives/`. Their original dated core URLs install as `_Arcade/cores/Model2B.rbf` and `_Arcade/cores/Model2C.rbf`. Complete includes the same required executable records through the registry. Existing Model 1/2/2A artifacts and STG inputs remain unchanged. These hardware approvals do not expand STG collection authority.

See the [source inspection, inventories and requirements](sega-model2bc-inspection.md) and the individual [Model 2B](../modules/sega-model2b/README.md) and [Model 2C](../modules/sega-model2c/README.md) subscription instructions. Fresh installation, game launching, controls and CRT configurations still require physical MiSTer UAT.

## CV1000 and SKNS production verification

Run `python tools/audit_assets.py --public` to verify the approved experimental assets anonymously, including license/source documents and individual/Complete parity. Existing `verify_dist.py` replays approved provenance offline. The protected updater can run an asset-only cycle while retaining all other published sources; its normal schedule and merge protections remain unchanged. Physical MiSTer testing remains separate.
