# Changelog

All notable changes to this package. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), versions follow
[Semantic Versioning](https://semver.org/).

## [Unreleased]

## [1.0.1] - 2026-12-01

### Changed
- Timeouts are reported as `FindortError` with code `timeout`, network failures as `network_error`.
- The client never follows redirects (`redirect_refused`), so the key cannot travel to another address.

## [1.0.0] - 2026-11-30

### Added
- `Findort` client with `search`, `geocode` and `reverse`, results as `Place` and `Location`.

[Unreleased]: https://github.com/Findort/findort-python/compare/v1.0.1...HEAD
[1.0.1]: https://github.com/Findort/findort-python/releases/tag/v1.0.1
[1.0.0]: https://github.com/Findort/findort-python/releases/tag/v1.0.0
