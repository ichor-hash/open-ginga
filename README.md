# Ginga

**An open, reproducible, versioned international football dataset.**

Ginga unifies over 150 years of match history, team ratings, squad metadata, and analytics-ready features into a machine learning-ready resource.

---

## Quick Start

```python
import pandas as pd

df = pd.read_parquet("ginga_v0.2.parquet")
```

## What's Included

| Release | Rows | Columns | Contents |
|---------|------|---------|----------|
| v0.1 | 1,312 | 30 | Canonical match table with team identity resolution |
| v0.2 | 1,312 | 33 | + Historical pre-match Elo ratings, Elo difference |

## Reproduce It

```bash
pip install -r requirements.txt
python src/pipeline/build.py
```

The pipeline reads raw sources, applies canonical mappings, enriches with historical ratings, validates, and exports both Parquet and CSV.

## Repository Structure

```
ginga/
|-- data/
|   |-- raw/              # Untouched source data
|   |-- interim/          # Intermediate artifacts
|   |-- processed/        # Pipeline outputs
|   +-- releases/         # Versioned release artifacts
|
|-- docs/                 # Architecture, schema, methodology
|-- src/
|   |-- mapping/          # Team identity resolution
|   |-- enrichment/       # Elo, rankings, market value
|   |-- validation/       # Quality and schema checks
|   +-- pipeline/         # Orchestration
|
|-- notebooks/            # EDA and tutorials
+-- tests/                # Automated tests
```

## Sources & Attribution

| Source | License | Used For |
|--------|---------|----------|
| [WorldCups.ai](https://github.com/jfjelstul/worldcupsai-database) | CC BY-SA 4.0 | Match history, teams, tournaments |
| [Elo Ratings](https://eloratings.net) | CC0 | Historical team strength ratings |
| FIFA Player Performance & Market Value | CC0 | Player attributes (planned v0.4+) |

This dataset is a derivative work. Original data has been cleaned, canonicalized, and enriched. All transformations are documented in `docs/methodology.md`.

## License

CC BY-SA 4.0 -- see [LICENSE](LICENSE)

## Citation

See [CITATION.cff](CITATION.cff)

## Roadmap

See [docs/ROADMAP.md](docs/ROADMAP.md)
