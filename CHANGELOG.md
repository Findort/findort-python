# Changelog

All notable changes to this package. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), versions follow
[Semantic Versioning](https://semver.org/).

## [Unreleased]

## [1.1.0] - 2026-12-02

### Added
- `min_length` option (constructor or per call): `search` and `geocode` return `[]` without a
  request for queries shorter than that. Off by default.

## [1.0.0] - 2026-12-02

First release.

### Added
- `Findort` client with `search`, `geocode` and `reverse`, results as `Place` and `Location`.
- Default address of the API: `https://api.findort.ch`.
- Timeouts are reported as `FindortError` with code `timeout`, network failures as `network_error`.
- The client never follows redirects (`redirect_refused`), so the key cannot travel to another address.

[Unreleased]: https://github.com/Findort/findort-python/compare/v1.1.0...HEAD
[1.1.0]: https://github.com/Findort/findort-python/releases/tag/v1.1.0
[1.0.0]: https://github.com/Findort/findort-python/releases/tag/v1.0.0
