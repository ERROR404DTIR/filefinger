# filefinger

File signature inspector. Identify file types from binary signatures and flag extension mismatches without opening or executing files.

## Why this tool

Identify file types from binary signatures and flag extension mismatches without opening or executing files. It is designed for local files and CI reports: no account, cloud service, API key, or package installation is required.

## Features

- Standard-library parser and explicit validation errors.
- Human-readable output plus JSON where useful.
- Built-in self-test for the main parsing path.
- Read-only input handling; exports are written only when requested.

## Run

    python3 main.py --help
    python3 main.py --self-test

Pass the report or source files shown by the help output. Use JSON mode when another tool needs to consume the result.

## Implementation

The parser is isolated from argument handling so it can be reused or tested independently. Unsupported or malformed input is reported instead of silently rewritten.

## Project files

- main.py — parser, analysis logic, CLI, and self-test.
- assets/preview.svg — animated magic-byte identification illustration.
- .github/workflows/tests.yml — syntax check and self-test on pushes and pull requests.

## Contributing

Add a small fixture for every new format edge case. Do not commit proprietary reports or files containing private project names.

## License

MIT — see LICENSE.
