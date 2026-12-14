# DerivedData lineage

Living map of every CSV under `DerivedData/`: which `notebooks/cursor_dev/` notebook builds it, and which source CSVs it reads.

**Keep this current.** When you add, rename, move, or change inputs/outputs of a DerivedData writer notebook, update this table in the same change.

Builder paths are the agent scratch copies under `notebooks/cursor_dev/`. Runnable copies may live under `notebooks/cursor_user_run/`. Do not paste competition or DerivedData CSV contents into AI chats.

Last updated: 2026-12-11 (America/New_York)

## Lineage table

| CSV + path (from repo root) | Notebook that built it | Source CSVs |
|---|---|---|
| `DerivedData/Aggregate/combine_players_dl.csv` | `notebooks/cursor_dev/aggregate/combine_players_dl_export.ipynb` | `Data/players.csv`; `Data/combine_results.csv` |
| `DerivedData/Aggregate/player_play_passrush_by_season_player.csv` | `notebooks/cursor_dev/aggregate/player_play_passrush_aggs.ipynb` | `Data/player_play.csv`; `Data/games.csv`; `Data/players.csv` |
| `DerivedData/CombineTrackingAggregate/combine_front_start_wave_dl_break_accels.csv` | `notebooks/cursor_dev/combine_tracking_aggregate/combine_front_start_wave_dl_metrics.ipynb` | `Data/combine_tracking.csv` |
| `DerivedData/CombineTrackingAggregate/combine_pass_rush_dl_first1s_metrics.csv` | `notebooks/cursor_dev/combine_tracking_aggregate/combine_pass_rush_dl_metrics.ipynb` | `Data/combine_tracking.csv` |
| `DerivedData/CombineTrackingAggregate/combine_short_shuttle_break_accels.csv` | `notebooks/cursor_dev/combine_tracking_aggregate/combine_short_shuttle_break_accels.ipynb` | `Data/combine_tracking.csv` |
| `DerivedData/CombineTrackingAggregate/combine_three_cone_break_accels.csv` | `notebooks/cursor_dev/combine_tracking_aggregate/combine_three_cone_break_accels.ipynb` | `Data/combine_tracking.csv` |
| `DerivedData/CombineTrackingAggregate/combine_tracking_player_break_stats.csv` | `notebooks/cursor_dev/combine_tracking_aggregate/combine_tracking_player_stats_aggregate.ipynb` | `Data/players.csv`; `DerivedData/CombineTrackingAggregate/combine_short_shuttle_break_accels.csv`; `DerivedData/CombineTrackingAggregate/combine_three_cone_break_accels.csv`; `DerivedData/CombineTrackingAggregate/combine_pass_rush_dl_first1s_metrics.csv`; `DerivedData/CombineTrackingAggregate/combine_front_start_wave_dl_break_accels.csv` |

| `DerivedData/Getoff_Modeling/getoff_training_examples.csv` | `notebooks/cursor_dev/getoff_modeling/build_getoff_training_examples.ipynb` | `Data/player_play.csv`; `Data/players.csv`; `Data/games.csv`; `Data/game_tracking_2023.csv`; `Data/game_tracking_2024.csv`; `Data/game_tracking_2025.csv` |

## Notes

- Analysis-only notebooks under `notebooks/cursor_dev/analysis/` read DerivedData but do not write it (`forty_histogram.ipynb`, `pressures_sacks_linreg.ipynb`).
- `notebooks/cursor_dev/outputs_viz/combine_tracking_gif.ipynb` writes GIFs under `outputs/`, not DerivedData.
- On-disk inventory for this update: Aggregate + CombineTrackingAggregate CSVs, plus Getoff_Modeling training CSV (written when the getoff notebook is run).
