# Changelog

All notable changes to this project are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## Unreleased

### Added

- Historical trip downloaders can return the ZIP bytes with `download()`.
  Pass a custom `read_csv` callable to a downloader or `read_historical_trips()`
  to control how each month's CSV is parsed.

### Changed

- Require Python 3.11 or newer; 3.10 reached end of life in October 2026.
- Refreshed `poetry.lock` so every Dependabot security alert is resolved:
  pillow 13.0.0, urllib3 2.8.1, requests 2.34.2, jinja2 3.1.6,
  black 26.12.0, pytest 9.2.0, and the rest of the dev and docs groups.
