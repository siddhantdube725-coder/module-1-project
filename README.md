# Public API Data Exporter

A small command-line Python tool that fetches user data from the public [JSONPlaceholder](https://jsonplaceholder.typicode.com/) API, cleans the nested response, and exports consistent JSON and CSV files.

## Requirements

- Python 3.9 or newer
- Internet access for the API request

## Usage

Run the default export from the project directory:

```bash
python main.py
```

This creates `output/users.json` and `output/users.csv`. The cleaned records contain only `id`, `name`, `username`, `email`, `phone`, `website`, `company`, and `city`.

Useful options:

```bash
python main.py --format json --output-dir data
python main.py --format csv --city Gwenborough
python main.py --limit 5
python main.py --url https://example.com/users.json
```

Use `--help` to see all options. The endpoint supplied with `--url` must return a JSON list of user objects with the same general shape as JSONPlaceholder.

## Project Files

| File | Purpose |
| --- | --- |
| `main.py` | CLI, API request, cleaning, filtering, and export logic |
| `users.json` | Example JSON data |
| `users.csv` | Example CSV data |
| `output/` | Generated files, created when the tool runs |

## Error Handling

The tool reports network, invalid-response, and file errors on the command line and exits with a non-zero status. Generated output is UTF-8 encoded and CSV values are written with Python's standard CSV writer.
