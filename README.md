# Big Data Bowl 2027 — Combine to Edge & Defensive Line Performance

This repository supports analysis for the **NFL Big Data Bowl 2027**, whose theme is linking **NFL Scouting Combine** movement and testing data to **regular-season NFL performance**.

The working focus of this project is **edge rushers and defensive linemen**: how Combine testing and high-frequency drill tracking relate to early-career athleticism and pass-rush outcomes. The competition provides Combine results, Combine player tracking, and in-game tracking for a rookie-prospect cohort; this codebase explores that link for trench / pass-rush roles rather than attempting every position and every drill.

This is research and analysis scaffolding for a competition submission. It does **not** claim finished predictive results or validated scouting products.

## Competition context

Big Data Bowl 2027 asks participants to analyze prospect movement at the Combine in ways that are actionable for coaches, scouts, and front offices, and to connect those signals to on-field play. Official rules, schema, and evaluation criteria live under `CompetitionDescription/`.

High-level timeline (from the competition overview): analysis window runs from the competition start through a **January 6, 2027** submission deadline (all deadlines as stated by the organizers).

## Analytical direction

Work in this repo is organized around three pillars (see also `GAME_PLAN.md`):

1. **Combine** — traditional Combine measures (for example forty, shuttle, three-cone) plus custom metrics derived from D-line / edge Combine tracking drills.
2. **In-game athleticism** — movement traits such as get-off / first-step behavior from regular-season tracking.
3. **Pass-rush impact** — outcome measures built from in-game data (for example pressure-related signals), with room to go beyond simple counts.

Modeling ideas under consideration include direct Combine → impact pathways and mediated Combine → athleticism → impact pathways. Cohort and evaluation-window choices are documented in `GAME_PLAN.md` and should be treated as working assumptions, not competition requirements.

## Repository layout

| Path | Purpose |
|------|---------|
| `CompetitionDescription/` | Official overview, data dictionary, rules, and related competition materials |
| `Data/` | Local competition CSVs (not committed) |
| `DerivedData/` | Local notebook-built tables (not committed) |
| `DerivedData/Aggregate/` | Player / season-level aggregate tables |
| `DerivedData/CombineTrackingAggregate/` | Per-rep and player-level Combine tracking metrics |
| `DerivedData/Getoff_Modeling/` | Getoff training examples and play-level model scores |
| `DERIVED_DATA_LINEAGE.md` | Map of derived CSVs → builder notebooks → source files |
| `notebooks/` | Analysis notebooks (exploration, derived-table builders, visualizations) |
| `src/` | Shared package code |
| `outputs/` | Non-CSV artifacts (for example figures or tracking GIFs) |
| `GAME_PLAN.md` | Working research plan and task outline |
| `requirements.txt` | Python dependencies |

Competition and derived CSVs under `Data/` and `DerivedData/` are intentionally kept out of version control. Do not paste raw competition CSV contents into chats or public writeups beyond what the competition rules allow.

## Getting started

1. Clone the repository and create a Python environment from `requirements.txt`.
2. Place the official competition CSVs under `Data/` (paths are relative to the repo root; see `CompetitionDescription/DataDescription.md` for file names and schema).
3. Build derived tables with the Aggregate / Combine-tracking notebooks under `notebooks/`, following the lineage in `DERIVED_DATA_LINEAGE.md` where applicable.
4. Run downstream analysis notebooks against those derived outputs.

Notebook paths and folder conventions may evolve; treat `DERIVED_DATA_LINEAGE.md` as the living index for what each derived file means and how it was produced.

## Notes

- Schema in this project is **snake_case**, consistent with the competition data description.
- Position filters used in several DL / edge notebooks typically include `DE`, `OLB`, `DT`, and `NT`; confirm in each notebook before relying on a table.
- Submissions for the competition itself must follow official word, figure, and tracking-data requirements in `CompetitionDescription/`.
