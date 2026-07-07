# Ginga Lifecycle & Versioning

Ginga is not a static dataset; it is an **open-source data engine** that produces versioned international football datasets. 

## The Philosophy

- **The dataset is an output, not the source of truth.** You should never manually edit `ginga_v1.parquet`.
- **Every release is reproducible.** Releases are generated deterministically from the raw sources through a documented pipeline.
- **Data is immutable.** When new matches happen (e.g., the 2026 World Cup), we do not overwrite the existing release. We issue a new release.

## Updating Ginga

Updating Ginga for a new tournament or new data does not require writing new transformation scripts. The process is:

1. **Replace or append raw sources** in `data/raw/` (e.g., updating `matches_curated.csv` with 2026 data).
2. **Run the pipeline** (`python src/pipeline/build.py`).
3. **Publish a new release.**

### Future Config-Driven Architecture

Post-v1.0, the pipeline will become config-driven. The build script will read a configuration file to resolve specific versions of source data:

```yaml
sources:
  worldcups:
    version: 2026
  elo:
    version: 2026-07
  fifa_rankings:
    version: 2026-07
```

Running `python build.py` against a new config will pull the specified sources, map identities, enrich features, and spit out the versioned release artifact. 

## Versioning Policy

Ginga follows a strict release versioning policy mirroring software releases:

| Version | Meaning | Example |
|---------|---------|---------|
| **v0.x** | Development & stabilization phases | v0.1, v0.2, v0.3 |
| **v1.0** | First stable public release | 1930–2022 dataset |
| **v1.x** | **New tournament data** | v1.1 (1930–2026) |
| **v1.y** | **New features/columns** | v1.2 (+ FIFA Rankings) |
| **v2.0** | **Breaking schema changes** | Removing columns, major structural shifts |

This ensures consumers (data scientists, historians, ML engineers) can safely pin their analysis to a specific version of Ginga without fear of the underlying data silently shifting under them.
