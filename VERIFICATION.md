# Source and dataset verification

The source of record for this edition is the numbered notebook under `book/notebooks/`. The [reading order](website/reading-order.json) stores paths relative to `book/`. The [Colab mapping](website/colab.json) uses these same keys. A private account’s successful access does not establish public access.

The reader links each lesson to its [verified notebook revision](https://github.com/Hexus-Tech/Python-for-Finance/tree/2cbf66c0cab410d3f4d9cab9e6fdbf66a8306236/book/notebooks). A local build checks all 60 notebook digests in the reading order without contacting GitHub. To repeat the remote verification, set `PFF_SOURCE_REVISION` to that commit before building. The build stops on a mismatch. After changing a notebook, verify its replacement commit and update the source revision and corresponding digest together.

Each project embeds its filename, byte count, digest and the [data commit](https://github.com/Hexus-Tech/Python-for-Finance/commit/591e741104831bf384e97c765f1dbac55fd2b8dd). The default reader build checks the local catalog and these pins without fetching files. Set `PFF_DATA_REVISION` to this same commit to repeat the remote check at build time. Case Study 2 needs the entire local engine.

## Recover a dataset

Use `python book/fetch_data.py` to check the bundled files. It makes no network request without an explicit revision. To restore missing files, supply `--revision` followed by a verified public commit ID. Use `--file` with a catalog filename to select a single dataset, and `--destination` to select a different directory. Existing files are checked and never overwritten. Recovery requires public access, refuses redirects and verifies byte counts and SHA-256 before writing. It does not read an API key or use a GitHub access token.

The five projects use only Python’s standard library to locate their input. The notebook checks the byte count and SHA-256 of every matching local copy. A mismatch stops the analysis without writing to the file. A missing input can be fetched into a fresh temporary directory only when the notebook carries a verified public commit. Each session can discard that copy safely. The dictionary for each file explains how to interpret the raw fields.
