# DerivedData lineage

Living map of every CSV under `DerivedData/`: which `notebooks/cursor_dev/` notebook builds it, and which source CSVs it reads.

**Keep this current.** When you add, rename, move, or change inputs/outputs of a DerivedData writer notebook, update this table in the same change.

Builder paths are the agent scratch copies under `notebooks/cursor_dev/`. Runnable copies may live under `notebooks/cursor_user_run/`. Do not paste competition or DerivedData CSV contents into AI chats.

Last updated: 2026-12-14 (America/New_York)

## Lineage table

| CSV + path (from repo root) | Notebook that built it | Source CSVs |
|---|---|---|
| `DerivedData/Aggregate/combine_players_dl.csv` | `notebooks/cursor_dev/aggregate/combine_players_dl_export.ipynb` | `Data/players.csv`; `Data/combine_results.csv` |
| `DerivedData/Aggregate/player_play_passrush_by_season_player.csv` | `notebooks/cursor_dev/aggregate/player_play_passrush_aggs.ipynb` | `Data/player_play.csv`; `Data/games.csv`; `Data/players.csv` |
| `DerivedData/Aggregate/player_play_passrush_by_season_player_with_expected.csv` | `notebooks/cursor_dev/aggregate/player_play_passrush_aggs_with_expected.ipynb` | `Data/player_play.csv`; `Data/games.csv`; `Data/players.csv`; `DerivedData/Getoff_Modeling/getoff_play_scores.csv` |
| `DerivedData/Aggregate/plays.csv` | `notebooks/cursor_dev/aggregate/build_plays.ipynb` | `Data/player_play.csv` |
| `DerivedData/CombineTrackingAggregate/combine_front_start_wave_dl_break_accels.csv` | `notebooks/cursor_dev/combine_tracking_aggregate/combine_front_start_wave_dl_metrics.ipynb` | `Data/combine_tracking.csv` |
| `DerivedData/CombineTrackingAggregate/combine_pass_rush_dl_first1s_metrics.csv` | `notebooks/cursor_dev/combine_tracking_aggregate/combine_pass_rush_dl_metrics.ipynb` | `Data/combine_tracking.csv` |
| `DerivedData/CombineTrackingAggregate/combine_short_shuttle_break_accels.csv` | `notebooks/cursor_dev/combine_tracking_aggregate/combine_short_shuttle_break_accels.ipynb` | `Data/combine_tracking.csv` |
| `DerivedData/CombineTrackingAggregate/combine_three_cone_break_accels.csv` | `notebooks/cursor_dev/combine_tracking_aggregate/combine_three_cone_break_accels.ipynb` | `Data/combine_tracking.csv` |
| `DerivedData/CombineTrackingAggregate/combine_tracking_player_break_stats.csv` | `notebooks/cursor_dev/combine_tracking_aggregate/combine_tracking_player_stats_aggregate.ipynb` | `Data/players.csv`; `DerivedData/CombineTrackingAggregate/combine_short_shuttle_break_accels.csv`; `DerivedData/CombineTrackingAggregate/combine_three_cone_break_accels.csv`; `DerivedData/CombineTrackingAggregate/combine_pass_rush_dl_first1s_metrics.csv`; `DerivedData/CombineTrackingAggregate/combine_front_start_wave_dl_break_accels.csv` |

| `DerivedData/Getoff_Modeling/getoff_training_examples.csv` | `notebooks/cursor_dev/getoff_modeling/build_getoff_training_examples.ipynb` | `Data/player_play.csv`; `Data/players.csv`; `Data/games.csv` |
| `DerivedData/Getoff_Modeling/getoff_play_scores.csv` | `notebooks/cursor_dev/getoff_modeling/export_getoff_scores.ipynb` | `DerivedData/Getoff_Modeling/getoff_training_examples.csv` |

## Notes

- Analysis-only notebooks under `notebooks/cursor_dev/analysis/` read DerivedData but do not write it (`forty_histogram.ipynb`, `pressures_sacks_linreg.ipynb`).
- `notebooks/cursor_dev/outputs_viz/combine_tracking_gif.ipynb` writes GIFs under `outputs/`, not DerivedData.
- On-disk inventory for this update: Aggregate + CombineTrackingAggregate CSVs, plus Getoff_Modeling training CSV (written when the getoff notebook is run). The play-score CSV is written when `export_getoff_scores.ipynb` is run.
- Getoff training features no longer include ball-distance columns. `lined_up_position` is stored as the raw string from `player_play`. Dummy encoding for modeling is applied later in `notebooks/cursor_dev/getoff_modeling/model_assistant.py`. `plays.csv` is one row per (`game_id`, `play_id`) with play-level `player_play` columns only.
- `getoff_play_scores.csv` is one row per training-example row with complete model features. Columns: `game_id`, `play_id`, `player_id`, `lined_up_position`, `getoff`, `xGetoff`, `pressure`, `xPressure`. `xGetoff` is predicted getoff. `xPressure` is predicted pressure probability. Each model is refit on rows valid for that target after the same null drop used in training.
- `player_play_passrush_by_season_player_with_expected.csv` keeps the training-example player-plays: roster `nfl_position` in `{DT, DE, OLB, NT}`, inner join to `games` on `game_id`, `pass_result` in `{C, I, S, IN, R}`, `lined_up_position` in `{EDGE, OLB, INTERIOR_LINE}`, and `blitzing` true. It then keeps only rows with a present `player_get_off`. Output columns: `season`, `nfl_id`, `display_name`, `nfl_position`, `team_abbr`, `n_pass_rush`, `n_sacks`, `n_pressures`, `mean_player_get_off`, `mean_getoff_below_expected`, `mean_pressure_above_expected`. Expected-score means use a left join to `getoff_play_scores.csv` on `game_id`, `play_id`, and `player_id` (`player_id` equals `player_play.nfl_id`), and only rows where both the actual and predicted values are present.
