# Dedicated Coin-Op Collection December refresh

## Verified source

This dated inspection covers the December 2, 2026 Coin-Op CP System release. The official database branch was rechecked before this build:

- Database revision: `c6f7befde98ef18ce3b6a465b42c793260830964`.
- Payload release revision: `e10bc9a87b818bcc36424287827dd79f3c008808`.
- Previous standalone payload revision: `73e3b36d755797c41bae7bc1b75026168eefbcfb`.
- Source: [official Coin-Op database](https://raw.githubusercontent.com/Coin-OpCollection/Distribution-MiSTerFPGA/db/db.json.zip).

All 526 source payloads passed upstream hash and size verification. The retained paths also preserve semantic tag meanings and tangles. No MRA XML or executable bytes are edited. Source evidence, SHA-256 results and exact path comparisons are in the [refresh fixture](../tests/fixtures/coinop-collection-refresh-2026-12-02/). Current inventory remains in the [module catalog](available-modules.md).

## Dated inventory comparison

The standalone database changes from 503 to 526 file records: 50 added paths, 27 retired paths and 476 retained paths. All 476 retained payload hashes and sizes are unchanged. Their record representations change through upstream tag-ID reassignment and/or the newer effective source pin; semantic tags remain equal. None of the retained records is byte-identical as JSON.

The 50 additions are 18 CPS Dash MRAs and 32 December 2 cores. The 27 retirements are October 31 CPS1 cores. Total primary MRAs change from 109 to 114, alternatives from 311 to 324, and cores from 83 to 88. These figures describe this refresh only.

The new primary families are Cadillacs and Dinosaurs, Muscle Bomber Duo, Saturday Night Slam Masters, The Punisher and Warriors of Fate. Their 13 alternatives retain the original recursive `_alternatives/` folders. Every selected MRA references its corresponding December 2 `dino_mister`, `mbombrd_mister`, `slammast_mister`, `punisher_mister` or `wof_mister` core. Original authorization references remain intact.

MRAs stay beneath `_Arcade/_Coin-Op Collection/`, with their original suffixes. There is no dedicated `_CAPCOM CPS1.5` subfolder in this view. All 88 executable records remain at `_Arcade/cores/`. External ROM locations, folder storage markers and permanent subscription identity are unchanged.

## Filters and authorized access

The generated database retains the exact upstream default:

```ini
[MiSTer] !coinop-collection-beta !coinop-collection-alpha
```

With an otherwise empty global filter, the refreshed index contains 114 primaries and 324 alternatives, but its default permits only 76 primaries and 188 alternatives. All five new CPS Dash families, their alternatives and five associated cores are excluded by that default. Presence in the database does not mean a user's filter permits installation.

For a user already authorized by Coin-Op to access this release, the supported per-subscription override is:

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/coinop-collection]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/coinop-collection/coinop-collection.json.zip
filter = !coinop-collection-alpha
```

This explicit section filter replaces the database default and does not inherit a global exclusion through `[MiSTer]`. Keep any other desired restrictions in the section filter yourself. Using `[MiSTer]` would also inherit the global filter, which may still exclude this release. This example changes metadata eligibility only. It does not supply authorization, generate keys or bypass account/device checks. The original `coinopkey.zip` / `coinop.key` requirement remains user-supplied and unchanged.

The precedence is verified by executing `build_db_config` from [Downloader's pinned source](https://github.com/MiSTer-devel/Downloader_MiSTer/blob/5d0771359ae396aaea64453e6791ac87781d78f4/src/downloader/db_utils.py). Default exclusions remain in the published artifact.

## Shared cores and normal retirement

CPS1 and CPS1.5 share respectively 27 and five exact December core records with this standalone database. Complete shares all 88 core destinations. For 56 of those cores, Complete and older hardware snapshots retain older immutable commit URLs. Both source pins were downloaded and independently verified: filenames, upstream hashes, sizes and SHA-256 payloads match. These modules and all 191 unrelated distribution files remain byte-identical.

The cross-module collision check accepts this narrow case: the same standard Coin-Op core path, equal hash and size, and exact original-repository URLs pinned to 40-character lowercase commit IDs. It does not rewrite either source URL. Different payloads, mutable references, other repositories, differing source paths, queries and fragments still fail. Other core URL comparisons remain strict. Normal Downloader duplicate processing is path-based; the pinned original implementation is exercised by regression tests.

Obsolete tracked October cores retire through normal Downloader reconciliation, subject to the user's deletion setting and other databases' tracked ownership. Another subscription still claiming an old core protects it from deletion. Failed required-file transfers retain the existing safeguards. With deletion disabled, obsolete tracked cores can remain until the owner chooses to remove them. No recursive cleanup, custom remover or changes to independent subscriptions are introduced. Untracked ROMs, saves, NVRAM, settings and user files are untouched.

## Validation and hardware gate

Focused regressions cover exact source transformation, all five game families and 13 alternatives, current core references, original metadata and authorization XML, real Downloader filter precedence, original duplicate suppression, pinned-URL collision rejection, tracked retirement, other-owner protection, schema rejection, deterministic builds and unrelated artifact fingerprints.

Software validation is not physical acceptance. MiSTer UAT must still confirm authorized installation, dedicated navigation, regional alternatives, game loading against current cores, coexistence with existing subscriptions and an upgrade with normal deletion preferences. No gameplay compatibility or production acceptance is claimed.
