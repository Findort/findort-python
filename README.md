# Findort for Python

[![CI](https://github.com/Findort/findort-python/actions/workflows/ci.yml/badge.svg)](https://github.com/Findort/findort-python/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/findort.svg)](https://pypi.org/project/findort/)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](https://github.com/Findort/findort-python/blob/main/LICENSE)

Geocoding and address search on OpenStreetMap: a tiny Python client for the
[Findort](https://findort.ch) API. Python 3.9 or newer, standard library only.

> **Deutsch:** Offizielle Python-Library für die [Findort](https://findort.ch)-API: Adressen
> und Orte suchen und Koordinaten auflösen. Die Dokumentation auf Deutsch steht auf
> [findort.ch](https://findort.ch).

You need a secret API key (`sk_…`) from [findort.ch](https://findort.ch). Keep it on the server.

## Install

```bash
pip install findort
```

## Use

```python
from findort import Findort, FindortError

findort = Findort("sk_…", lang="de", country="ch")

place = findort.geocode("Bundesplatz 3, Bern")           # best match or None
if place:
    print(place.label, place.location.lat, place.location.lon)

places = findort.search("Bahnhof", limit=5, near=(46.95, 7.44))
here = findort.reverse(46.9465, 7.4443, limit=1)

try:
    findort.search("Zytglogge")
except FindortError as e:
    print(e.status, e.code)  # e.g. 429 rate_limited, 0 timeout
```

### Options

| Option | Default | |
|---|---|---|
| `base_url` | `https://api.findort.ch` | |
| `lang` | none | language of results: `de`, `fr`, `it`, `en` |
| `country` | none | `"ch"` or `["ch", "li"]` |
| `timeout` | `8.0` | seconds |
| `min_length` | `0` (off) | `search` and `geocode` return `[]` without a request for shorter queries, e.g. `3` when you proxy search as you type |
| `transport` | urllib | `(url, headers) -> (status, body_bytes)`, e.g. for tests |

Per call: `limit`, `lang`, `country`, `near` (`(lat, lon)`), `bbox`
(`(minLon, minLat, maxLon, maxLat)`), `types`, `min_length` (search) and `limit`, `lang`, `radius` (km),
`types` (reverse).

For search as you type, debounce in the browser (wait about 200 ms after the last keystroke)
and set `min_length=3`: one or two letters cost a request each and rarely find the right place.

### Results

Each result is a `Place` with `id`, `label`, `name`, `type`, `category`, `address`,
`location` (`lat`, `lon`, `distance_to()` in km) and `bbox`, plus the properties `street`,
`housenumber`, `postcode`, `city` and `country_code`.

### Errors

Everything that goes wrong is a `FindortError` with `status` (HTTP status) and `code`, for
example `invalid_key`, `rate_limited` or `quota_exceeded`. `timeout` and `network_error`
(status 0) come from the client. The client never follows redirects (`redirect_refused`), so
your key cannot travel to another address.

## Development

```bash
python -m unittest discover -s tests
pipx run ruff check .
```

Live against a server: `FINDORT_BASE_URL=https://api.findort.ch FINDORT_KEY=sk_… python -m unittest discover -s tests`.

Issues and pull requests are welcome here. Releases: see
[CHANGELOG.md](https://github.com/Findort/findort-python/blob/main/CHANGELOG.md).

## License

MIT. Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) (ODbL).
