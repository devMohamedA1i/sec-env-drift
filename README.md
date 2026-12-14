# sec-env-drift

Compares `.env.example` against code references and runtime configs to flag missing, unused, and undocumented keys.
A Python package for application security and software supply-chain safety that runs locally, with a test suite designed to pass completely offline.

## Problem

Example env files drift from code and from deployed runtime config. This tool reports undocumented references, unused documented keys, and runtime gaps.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Check drift:

```bash
sec-env-drift --example .env.example --source-dir src --fail-on-drift
```

3. Compare against a runtime snapshot:

```bash
sec-env-drift --runtime-file runtime.json --runtime-prefix APP_ --format json
```

## Architecture

The scanner finds Python/JS env references and Pydantic env prefixes. Comparison separates documented, referenced, and runtime key sets, with prefix normalization for prefixed settings.

## Usage

```python
from sec_env_drift import compare

report = compare(".env.example", "src", runtime={"HOST": "x"})
print(report.missing_at_runtime)
```

CLI flags: `--example`, `--source-dir`, `--runtime-file`, `--runtime-prefix`, `--use-process-env`, `--format {text,json}`, and `--fail-on-drift`.

## License

Apache-2.0. See [LICENSE](LICENSE).
