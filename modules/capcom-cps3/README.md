# CAPCOM CPS3

This module installs Coin-Op Collection's CP System III release under `_Arcade/_Arcade Systems/_CAPCOM CPS3/`. It includes six primary MRAs, 78 regional/revision alternatives and six original cores under `_Arcade/cores/`. Filenames, MRA content, metadata, source URLs, hashes, sizes and tangles are preserved. Coin-Op and the original developers retain credit and ownership.

The six games are Red Earth / Warzard, Street Fighter III: New Generation, Street Fighter III 2nd Impact, Street Fighter III 3rd Strike, JoJo's Venture and JoJo's Bizarre Adventure.

This is an upstream beta release. The individual subscription preserves Coin-Op's original filters; its default excludes this inventory. Use the supported upstream configuration with your existing account/device registration and `coinopkey.zip` / `coinop.key`. Downloading records does not provide keys or bypass authorization. Complete retains its existing user-controlled filter.

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/capcom-cps3]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/capcom-cps3/capcom-cps3.json.zip
```

The module ID, artifact name and folder are unchanged. The dedicated `_Arcade/_Coin-Op Collection/` view also contains the same Coin-Op MRAs. Keep the official Coin-Op subscription enabled in Update All for the regular `_Arcade/` copy. Executable cores use their original standard paths in every subscription.

Normal Downloader reconciliation retires only obsolete tracked records according to the user's deletion preferences and cross-database ownership. Independent JTCORES subscriptions and untracked user files remain protected. With deletion disabled, obsolete tracked copies can remain; inspect them before manual cleanup. No cleanup script runs.

See the [integration report](../../docs/cps3-integration.md) for source evidence, inventory and migration details. Physical MiSTer installation, entitlement and gameplay UAT remain outstanding.
