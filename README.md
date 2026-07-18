# diskrep-cli

A small learning project that walks the immediate folders under a path and
reports how much space each one uses. It is useful when you want a quick
overview before deleting build output or old downloads.

## What it does

- Reads one root directory and looks at its direct child directories.
- Adds up regular file sizes, skipping unreadable files and symlinked folders.
- Filters out directories below `--min-mb`.
- Sorts the rest by size, largest first, and keeps `--top` entries.
- Prints a stable JSON document so the result can be piped into other tools.
- Can print the JSON schema with `--schema` before writing a parser.

## Usage

```sh
python -m diskrep.cli /var --top 15 --min-mb 100
```

Example output:

```json
{
  "root": "/var",
  "min_bytes": 104857600,
  "entries": [
    {"path": "/var/lib", "bytes": 412345678, "files": 1204}
  ]
}
```

## Edge cases and limits

- The scan does not follow symlinked directories.
- Files directly inside the root are not counted in a child entry.
- Permission errors are ignored so one protected folder does not stop the run.
- `--top 0` is rejected; use a positive number or omit the flag.
- Sizes are raw bytes in JSON; the CLI only converts megabytes on input.

## Tests

```sh
python -m unittest discover -s tests -v
```

The tests use temporary directories and do not touch real system paths.
