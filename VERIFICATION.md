# Source and dataset verification

The source of record for this edition is the numbered notebook under `book/notebooks/`. The [reading order](website/reading-order.json) stores paths relative to `book/`. The [Colab mapping](website/colab.json) uses these same keys. A private account’s successful access does not establish public access.

The default build uses local data and keeps **View Source Code** disabled. Once a revision is public, set `PFF_SOURCE_REVISION` to its full 40-character commit ID before building. The build checks the bytes of all 60 remote notebooks against this checkout before enabling links to that revision. A mismatch or inaccessible file stops the build. Keep the variable unset during offline work.

Each project embeds its filename, byte count and digest from the catalog. The offline edition leaves `DATA_REVISION` unset. For a hosted edition, verify all eleven files against the catalog at one immutable public commit before pinning that commit in both notebook variants and updating their setup notes. Build with the same commit in `PFF_DATA_REVISION`. The reader rejects conflicting revisions and checks the five project inputs again. Case Study 2 still requires the complete local engine.

## Recover a dataset

Use `python book/fetch_data.py` to check the bundled files. It makes no network request without an explicit revision. To restore missing files, supply `--revision` followed by a verified public commit ID. Use `--file` with a catalog filename to select a single dataset, and `--destination` to select a different directory. Existing files are checked and never overwritten. Recovery requires public access, refuses redirects and verifies byte counts and SHA-256 before writing. It does not read an API key or use a GitHub access token.

The five projects use only Python’s standard library to locate their input. The notebook checks the byte count and SHA-256 of every matching local copy. A mismatch stops the analysis without writing to the file. A missing input can be fetched into a fresh temporary directory only when the notebook carries a verified public commit. Each session can discard that copy safely. The dictionary for each file explains how to interpret the raw fields.
