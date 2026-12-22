# Repository instructions

## GitHub connection

Use the existing local GitHub authentication for all pull requests and repository updates. Use Git, an authenticated local CLI, or a direct API request through the configured local Git credential manager.

Do not use connected GitHub application tools to create or update pull requests or other repository records. Those writes can add an application attribution label. Preserve the normal maintainer-account attribution.

If local authentication is unavailable, stop and report the problem. Do not fall back to an application-connected write or change authentication without the user's approval. Keep credentials out of command output, repository files and URLs.

This rule specifies the connection method only. It does not authorize merges, publication, messages or other changes beyond the user's request, and it does not change existing protected automation workflows.
