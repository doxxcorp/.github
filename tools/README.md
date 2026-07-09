# Website to CSV

Collect structured data from websites and export it as CSV.

## Setup

```bash
pip install -r tools/requirements.txt
```

## Usage

```bash
python tools/website_to_csv.py <URL> -o output.csv
```

### Examples

GitHub organization repositories:

```bash
python tools/website_to_csv.py https://github.com/doxxcorp -o doxxcorp-repos.csv
```

HTML tables (falls back to links if no tables are found):

```bash
python tools/website_to_csv.py https://example.com -o example.csv
```

Links only:

```bash
python tools/website_to_csv.py https://example.com --mode links -o links.csv
```

Headings:

```bash
python tools/website_to_csv.py https://example.com --mode headings -o headings.csv
```

JSON API:

```bash
python tools/website_to_csv.py https://api.github.com/repos/python/cpython -o cpython.json.csv
```

Preview without writing a file:

```bash
python tools/website_to_csv.py https://github.com/doxxcorp --preview
```

## Modes

| Mode | Description |
|------|-------------|
| `auto` | Detect GitHub org pages, JSON APIs, or HTML tables automatically |
| `tables` | Extract HTML `<table>` elements |
| `links` | Extract anchor links |
| `headings` | Extract `h1`–`h6` headings |
| `json` | Parse JSON API responses |
| `github-org` | Fetch repositories for a GitHub organization |
