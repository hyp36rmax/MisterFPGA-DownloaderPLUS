# Pinedra GPU (legacy cleanup)

This is a zero-file compatibility database for retiring the former DownloaderPLUS registration helper through normal tracked-file reconciliation. Its existing database ID and artifact URL are retained so old subscriptions keep working during cleanup. It installs no scripts, does not enable a subscription and owns no GPU binaries or user configuration.

For a new installation, enable the official subscription through normal MiSTer Downloader configuration:

```ini
[pinedra_gpu]
db_url = https://pinedra.ai/install/pinedra_gpu.json.zip
```

Keep existing user settings and avoid duplicate sections. Run Update All, then the original `pinedra_setup`. Existing legacy subscribers can retain their old subscription for one Update All to retire its tracked helper before removing the legacy entry. The official Pinedra subscription remains independent and unchanged.

See the [official subscription and cleanup guide](../../docs/pinedra-subscription-registration.md) and [game installation guide](../../docs/naomi-pinedra.md).
