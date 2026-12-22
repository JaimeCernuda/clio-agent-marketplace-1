CLIO Marketplace 0.11.1 updates the relay-backed Compute plugin and tightens its release checks.

### Relay 2.0.8 in the shipped plugin
The `clio-relay` plugin is re-pinned to relay 2.0.8 (`clio-relay` 1.6.297), including the matching Compute catalog and instructions from relay's tag.

### Compute metadata where CLIO reads it
The relay plugin's `category` now lives under `extensions["ai.iowarp.clio"]`, which is the field clio-agent reads for plugin categorization.

### Catalog drift now fails exactly
The temporary `KNOWN_DRIFT` allowlist is removed from `tests/agent/test_ui.py`. Any catalog/kernel mismatch now fails CI directly, so new hardcoded drift cannot ship unnoticed.

See the [CHANGELOG](CHANGELOG.md).
