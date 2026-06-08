# space-ready

[![CI](https://github.com/Edemckb/space-ready/actions/workflows/ci.yml/badge.svg)](https://github.com/Edemckb/space-ready/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

`space-ready` is an offline preflight CLI for Hugging Face Spaces repositories.

It catches common configuration and repository problems before a push triggers a remote build.

This is an independent community project and is not affiliated with or endorsed by Hugging Face.

## Why this exists

Many Space failures are visible locally: incomplete README metadata, a missing `app_file`, an absent Dockerfile, unpinned dependencies, accidentally committed secret files, or oversized assets. This project turns those checks into one repeatable command.

## Install

```bash
python -m pip install .
```

## Usage

```bash
space-ready .
space-ready --strict examples/gradio-space
space-ready --json /path/to/space
```

## Checks

- README Space metadata exists and is closed
- SDK is one of `gradio`, `streamlit`, `docker`, or `static`
- configured app file or Dockerfile exists
- title, emoji, and colors are declared
- dependencies are pinned and not duplicated
- `.env` is ignored
- likely secret files are not committed
- large files are highlighted before publication

The tool reports secret file paths only. It never reads or prints secret values.

## Example output

```text
READY examples/gradio-space (0 errors, 0 warnings, sdk=gradio)
```

## Development

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
space-ready --strict examples/gradio-space
```

## Roadmap

- checks for hardware configuration and startup duration
- Dockerfile best-practice rules
- GitHub annotation and SARIF output

## License

MIT
