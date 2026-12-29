# Native NAOMI and System 246 release verification

This extends the existing MVC2/CVS2 ARM/Pinedra framework. No new updater or Assets runtime mirror is introduced. Standard Downloader selective extraction updates approved runtime files; first-run setup is manual and keeps the original upstream scripts.

| Module | Official source revision | Stable release | Runtime files | Expanded module records |
|---|---|---|---:|---:|
| `naomi-cvspro` | `16b69490d377f0f709f446f84ae1b152c1eac6d2` | 1.2.0 | 30 | 36 |
| `naomi-doa2` | `3e5099068391888256a3a60c31dbaa8eca7aa714` | 0.1.1 | 31 | 35 |
| `namco-system246` | `24ed72a2035d39b6c23efaca4e321c7bb82567d9` | 0.6.3 | 35 | 40 |

Sources: [CVS / Pro](https://github.com/gibletto/cvs-naomi-dc/releases/tag/1.2.0), [DOA2](https://github.com/gibletto/doa2-naomi/releases/tag/0.1.1), [CFJ](https://github.com/gibletto/capcom-fighting-jam-decomp/releases/tag/0.6.3). Releases are resolved dynamically; drafts and prereleases are excluded. API counters are not release identity. The inspected snapshots retain original URLs, sizes, SHA-256, MD5, filenames, MANIFEST hashes, modes, licenses and custom Main programs.

## Signatures and source integrity

CVS Pro and CFJ publish detached MiSTer package signatures. They use upstream Monocypher EdDSA with BLAKE2b, including a release-specific context, original archive filename and archive digest. The verifier uses the hash-pinned [Monocypher binding](https://github.com/jetperch/pymonocypher) and approved upstream public keys. It does not generate keys or signatures. Key changes, missing signatures, altered bytes, wrong names and invalid signatures stop publication.

CVS Pro key: `ad23c9f559a3ff35a5ca7238aaefa83ebe9955c236ec686f730b99d6442e9566`, from the pinned `ports/port/dist/update_key.pub`. CFJ key: `e0940dfc3cf47d0d6888c1eab1a14acbbb411ba63f772c2282376675afed56ad`, from `ports/tools/mister/update_key.pub`. DOA2 0.1.1 publishes no detached MiSTer signature; its official SHA-256 file and GitHub asset digests are verified without claiming a signature check.

Original setup assets must match the archived scripts, published checksums and GitHub digests. Every package member is allowlisted, safe, regular and MANIFEST-covered. Unknown members, links/devices, collisions, user-data paths, missing ARM dependencies or incompatible launchers stop the build. No ROMs, BIOS or game data are included.

## Navigation and ownership

CVS and CVS Pro are two games using one runtime. Their original version-specific shortcuts are copied unchanged into `_SEGA NAOMI`; Dreamcast shortcuts stay in `games/cvspro/shortcuts/`, and the original last-used-version launcher stays in `_Other`.

DOA2 retains its original SPEC VR2 MGL. CFJ's Arcade launcher goes to `_NAMCO SYSTEM 246`; PS2 regional launchers remain under `_Other`. System 246 is classified as a native game port, not a general-purpose FPGA core.

The SPEC VR2 follow-up also expands the organized labels to Capcom vs. SNK, Capcom vs. SNK Pro, Dead or Alive 2 Millennium and Capcom Fighting Jam. Original launcher bytes and source filenames are preserved.

The initial integration gave MVC2 and CVS2 full-title NAOMI aliases and matching shared FGC references. The follow-up also gives FGC's own native primary and alternative shortcuts full names. Original MGL bytes, `_Other` filenames, runtime files, subscription IDs and the 33-title FGC master remain unchanged. Old tracked aliases retire using normal Downloader reconciliation, respecting other owners and deletion preferences. No untracked file or directory cleanup is introduced.

All new individual modules reference the existing non-overwriting Pinedra enrollment record with identical source identity. Complete deduplicates it. Official Pinedra exclusively owns GPU cores, drivers, libraries, Collection and setup scripts. DownloaderPLUS executes no installers and owns no MiSTer.ini, game configuration, ROM, disc, save or controller-map records.

## GPU dependency

The official database inspected here supplies Pinedra 20261228c, SPEC VR2 0.3.0 and its original `pinedra/vr2core/Pinedra SPEC VR2.rbf`. Its bytes matched the official MD5/size; SHA-256 is `0e56f1c832c429cbbe2d544cac62a1b12bcaee9b262b188ca26b2519bcf9643a`. DOA2's referenced test baseline is 20261221c / 0.2.0. The original setup requires SPEC VR2. CVS Pro declares 20261123 and CFJ 20261207 as their tested Pinedra releases. The current source passes those availability/minimum checks; gameplay compatibility on the newer GPU remains unvalidated. The SPEC VR2 follow-up also checks enrollment filter eligibility: the official `pinedra` default excludes `vr2core`, so new enrollment explicitly selects `pinedra vr2core`. Existing configurations remain user-owned and need that filter addition before retrying DOA2 setup.

Fresh builds verify current required official payloads without claiming ownership. An unchanged game release retains its recorded dependency provenance after the current dependency checks pass, so unrelated official GPU updates do not churn managed game records.

## Inventory and scope

Unified NAOMI grows from 57 to 126 unique file records. Complete grows from 2,423 to 2,531. MRAs remain 735 primary and 1,431 alternative, with 193 RBF records. The two full-name aliases replace their abbreviated records; the three new runtimes add 108 net destinations. System 246 is excluded from unified NAOMI and included in Complete.

STG, Coin-Op reserves, CV1000 and SKNS stay unchanged. The follow-up gives FGC's own native primary and alternative shortcuts full names as well. Its 33-game curation, core records, source filenames and native binaries stay unchanged; its shared enrollment record also enables SPEC VR2. Existing MVC2/CVS2 source snapshots and runtime bytes are preserved. A scoped mode in the existing protected workflow verifies these native additions, unified NAOMI and Complete without refreshing unrelated upstream sources; default scheduled behavior is unchanged.

## Acceptance

Automated checks cover source integrity and signatures, exact layouts and mode selection, original installer discovery, fresh/repeated setup, user-data preservation, normal tracked-file retirement, shared enrollment, aggregate parity, collisions, regression/audit checks and deterministic generation. Release and database publication are verified separately from physical testing.

Physical MiSTer UAT remains outstanding: first-run setup and Update All discovery, upgrades/interruption recovery, executable FAT/exFAT behavior, launch of both CVS versions, DOA2 SPEC VR2 compatibility/performance, CFJ Arcade and retained PS2 regions, controls, video/audio, network behavior and saves. No gameplay or performance acceptance is claimed.
