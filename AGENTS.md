# Agent Instructions — Hydro-Glance

This is a concept-stage repository. Read [`FEATURE_UPGRADE_PLAN.md`](FEATURE_UPGRADE_PLAN.md), [`MODEL_AUDIT_ROUTER.md`](MODEL_AUDIT_ROUTER.md), and [`CONTRIBUTING.md`](CONTRIBUTING.md) before implementation.

- Do not claim real-time monitoring, flood prediction or drought detection exists.
- Use a documented lawful dataset and preserve licence/attribution.
- Validate units, timestamps, timezone, missing data and sensor quality flags.
- Start with an interpretable baseline and evaluate false alarms/missed events.
- Do not issue emergency/public-safety advice or scrape restricted feeds.
- Run `python3 -m unittest discover -s tests -v` before opening a PR, and keep [`FILE_INDEX.md`](FILE_INDEX.md) and [`ACTIVITY_LOG.md`](ACTIVITY_LOG.md) in sync with tracked files and verified work.
- Work on a branch and submit a PR; human review is required before public release.
