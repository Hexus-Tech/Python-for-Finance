# Source and dataset verification

The source of record for this edition is the numbered notebook under `book/notebooks/`. The [reading order](website/reading-order.json) stores paths relative to `book/`. The [Colab mapping](website/colab.json) uses these same keys. A private account’s successful access does not establish public access.

The default build uses local data and keeps **View Source Code** disabled. Once a revision is public, set `PFF_SOURCE_REVISION` to its full 40-character commit ID before building. The build checks the bytes of all 60 remote notebooks against this checkout before enabling links to that revision. A mismatch or inaccessible file stops the build. Keep the variable unset during offline work.

Each project embeds its filename, byte count, digest and the [data commit](https://github.com/Hexus-Tech/Python-for-Finance/commit/591e741104831bf384e97c765f1dbac55fd2b8dd). The default reader build checks the local catalog and these pins without fetching files. Set `PFF_DATA_REVISION` to this same commit to repeat the remote check at build time. Case Study 2 needs the entire local engine.

## Recover a dataset

Use `python book/fetch_data.py` to check the bundled files. It makes no network request without an explicit revision. To restore missing files, supply `--revision` followed by a verified public commit ID. Use `--file` with a catalog filename to select a single dataset, and `--destination` to select a different directory. Existing files are checked and never overwritten. Recovery requires public access, refuses redirects and verifies byte counts and SHA-256 before writing. It does not read an API key or use a GitHub access token.

The five projects use only Python’s standard library to locate their input. The notebook checks the byte count and SHA-256 of every matching local copy. A mismatch stops the analysis without writing to the file. A missing input can be fetched into a fresh temporary directory only when the notebook carries a verified public commit. Each session can discard that copy safely. The dictionary for each file explains how to interpret the raw fields.
