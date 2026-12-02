# Tvijor landing page prototype

1. [Structure and landing copy](COPY.md)
2. [Design system](DESIGN.md)
3. [One-page prototype](index.html)

Open `index.html` directly or run `python3 -m http.server 8769 --directory landing` from the repository root and visit `http://127.0.0.1:8769/`. The page loads local files only. The copy button can select the command when clipboard permissions are unavailable.

## Assets

| File | Use |
| --- | --- |
| [Index bracket](assets/logo-index.svg) | Primary logo |
| [Split log](assets/logo-split.svg) | Alternate logo |
| [Review corner](assets/logo-review.svg) | Alternate logo |
| [Favicon](assets/favicon.svg) | Browser icon |
| [GitHub social image](assets/github-social.png) | 1280 × 640 social preview |
| [README hero](assets/readme-hero.png) | 1280 × 480 banner |

[Thirty-second demo](DEMO.md) includes the command sequence, recorded fixture output and hold points. [The VHS tape](demo.tape) uses the fixture runner and never reads the operator’s own transcripts.

## Release boundary

The prototype uses the shipped session inventory and single-transcript export. Transcript search, commit review, the run ledger and package installation are marked Planned. The `tvijor` package returned HTTP 404 from PyPI on 2026-12-02. Run the existing CLI from the source checkout until an official package is available.
