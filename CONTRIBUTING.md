# Contributing to Hydro-Glance

This is a concept-stage environmental-data project. No runnable water-monitoring application or hydrological dataset is committed yet; begin with Stage 0 in [`FEATURE_UPGRADE_PLAN.md`](FEATURE_UPGRADE_PLAN.md) by selecting one documented, lawful historical dataset.

## Quick start & local verification

Before opening a pull request, verify repository documentation, links, and governance invariants from the repository root (Python 3.12+ standard library only; no third-party dependencies required):

```bash
python3 -m unittest discover -s tests -v
```

## Contribution workflow

1. Read [`README.md`](README.md), [`FEATURE_UPGRADE_PLAN.md`](FEATURE_UPGRADE_PLAN.md), [`AGENTS.md`](AGENTS.md), and [`MODEL_AUDIT_ROUTER.md`](MODEL_AUDIT_ROUTER.md).
2. Choose one bounded ingestion, schema, visualization, or evaluation task from the roadmap.
3. Work on a feature branch (never push directly to `main`).
4. Preserve dataset licence, attribution, units, timezone, and source metadata.
5. Test missing data, sensor outages, duplicated timestamps, and implausible readings.
6. Update [`FILE_INDEX.md`](FILE_INDEX.md) when adding, renaming, or removing tracked files, and append your verification record to [`ACTIVITY_LOG.md`](ACTIVITY_LOG.md).
7. Include exact source period, commands, results, and limitations in the PR.

Do not publish public-safety warnings or real-time prediction claims without authoritative sources and validation. Human review is required.
