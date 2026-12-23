# Changelog

Notable changes to this project. Dates are the day the change went live.

## 1.5.1 -- 2026-12-23

### Fixed

- **The chart no longer breaks up on some phones.** In the YTD and All ranges, touching the chart could cut some areas short and leave others covering them. The data was always correct. The page now asks the browser to draw the chart with the processor instead of the graphics chip.

## 1.5.0 -- 2026-12-22

### Added

- **Opus 5.6, Sonnet 5.6 and Fable 5.2 are tracked.** Fable 5.2 came out on 2026-11-09, the other two on 2026-12-21. Fable 5.2 and Opus 5.6 have a colour in the chart, while Sonnet 5.6 is grouped in Other for now.
- **The daily run flags models that are not tracked.** It reads the trailers of a few hundred commits and fails when at least three repositories name a model missing from `data/model_queries.csv`. Coverage alone misses a new model with a small share.

### Changed

- **Each day is read again a week later**, when GitHub's index has settled, and the higher total is kept. 15 December rose by 14.5% this way. Totals from 2026-10-13 to 2026-12-13, except 1 December, still come from the first reading and are probably low. Of six of those days checked again, five were 1% to 11% higher.
- **A late run no longer reads a day that has just ended.** GitHub sometimes starts the daily job after midnight UTC. It now collects the day it was scheduled for, at least six hours after that day ended.

### Fixed

- **Fable 5.2 was counted inside Fable 5 for six weeks.** The days from 2026-11-09 to 2026-12-15 have been read again, and about 5 million commits now sit under Fable 5.2. The days from 16 to 21 December still have the old split, which also hides the first day of Opus 5.6 and Sonnet 5.6. The daily run corrects them one at a time, by 2026-12-29.
- **Future versions are excluded in advance** from `Opus 5`, `Sonnet 5` and `Fable 5`, so a new release no longer inflates the old row.

## 1.4.0 -- 2026-11-25

### Added

- **A dark theme.** The page follows the system setting until you choose one with the button in the top bar, and your browser remembers the choice.

### Changed

- **The page uses the common style of AlbGri's sites**, with the same fonts, tinted neutrals and layout, all served from the site itself. The date of the latest data moves to the top bar, and the summary boxes now cover the last 7 days.
- **New chart colours.** The eight model colours are the shared chart series, checked to stay distinguishable between neighbouring bands, also for colour-blind readers. They come round in the same order as before, so every model keeps its place in the cycle. Other is a tinted grey.

### Fixed

- **The chart was squashed on phones.** A minimum height stretched the drawing and distorted its labels. The chart now has a fixed height, and the date labels lie flat.

## 1.3.0 -- 2026-10-13

### Added

- **Opus 5.5, Sonnet 5.5, Fable 5.1 and Haiku 5.5 are tracked.** Fable 5.1 first appears on 2026-09-01, Opus 5.5 and Sonnet 5.5 on 2026-09-22.
- An `exclude` column in `data/model_queries.csv`: a model name with no decimal subtracts its successors, so `Opus 5` no longer counts `Opus 5.5`.

### Changed

- **The eight chart colours come round again**, so every sizeable model has a slot of its own: the ninth model takes the first colour, the tenth the second. A colour returns only after its first owner has all but gone -- once the newer model of a pair appears, the older one never exceeds 0.8% of a day's commits. Opus 4.5 is back in its slot instead of Other.

### Fixed

- **The new models were counted inside the old rows.** The bare phrases "Claude Opus 5", "Claude Sonnet 5" and "Claude Fable 5" also matched the 5.5 and 5.1 releases, so coverage stayed at 100% and nothing flagged it: on 2026-10-11, 97% of the `Opus 5` row was Opus 5.5. The days from 2026-08-25 to 2026-10-12 were re-read with the new models split out.
- **Partial totals are read again.** Coverage above 105% almost always means GitHub returned a partial count for the total: the tracker now reads it up to twice more and keeps the highest value, and a day is written only once total and models validate together. On the re-read, daily totals from 1 September rose by 1-20%.
- **GitHub's secondary rate limit is handled**: the tracker waits 60, 120 and 240 seconds, honours `Retry-After`, logs GitHub's message, and no longer spends the last wait without retrying.

## 1.2.0 -- 2026-09-12

### Added

- **A YTD range**, now the view the page opens on: the current year, which is where the readable detail is.

### Changed

- **The chart timeline follows the total, not the breakdown.** It was built from `data/claude_commits_by_model.csv`, which starts on 2025-12-15 because that is when the trailer began naming the model, so ten months of recorded history -- 2025-02-01 onward, from 76 commits a day in February to 50,340 in December -- never reached the page. `All` now covers the whole series: before 2025-12-15 the average line runs alone, with no stack under it, which is an honest picture of what was measurable then.
- The tooltip total comes from the measured `co_authored` rather than the sum of the stack, which is zero before the breakdown exists and ~0.4% short after it.
- **The breakdown now covers the whole series.** `Unnamed` was measured back to 2025-02-01, so the stack no longer stops where the model names begin and the average line always has its series underneath.

### Fixed

- **The trailer started naming the model on 2025-12-06, not 2025-12-15.** The earlier date was chosen when the backfill was planned, not measured. The rollout took about a week -- the unnamed form covered 95% of commits on 5 December, 61% on the 6th, 21% by the 12th -- and the nine days in between were recorded as unnamed although the names were already there. They now carry a breakdown, 93-97% covered, with Opus 4.5 leading from 8 December.
- **Two days of 2025 held a false zero**, 2025-02-13 and 2025-02-22, written by the old error handling that returned `0` on a failed request. They read 9 and 11 commits. No other zero remains in the series.
- `--models-only` divided by a zero total instead of reporting it.
- **The 2025 series was re-read against one reading of the index.** Its total had been collected in February 2026 and `Unnamed` in September, months apart, which left twelve days counting more model commits than total commits -- 212% on 2025-04-27. Both series now come from the same pass: the revision is -2.9% at the median over 294 days, no day is above 105% coverage any more, and one sits below 90%. The opening days also lost a row of identical `1`s that the first collection had produced: 2025-02-01 reads 5 commits, 2025-02-03 reads 16.

## 1.1.0 -- 2026-09-12

### Added

- **Time range selector.** `30d` / `90d` / `All` above the chart, defaulting to the whole series. Nine months on a single view left no way to read a recent month. The range scopes the chart and the Other panel; the stat cards and the table state their own window in the label and stay on the latest day.
- **A 7-day moving average of the daily total**, drawn over the stack in neutral ink. It sits in its own stack group so a stacked axis leaves it at its own value, and carries a surface-coloured halo so it stays readable where it crosses the fills. The average existed only in the KPI cards until now, and the daily series has a weekend cycle that hides the trend.

### Changed

- **Other moved to the base of the stack.** It holds `Unnamed`, the oldest trailer form, so the stack still reads oldest to newest, and its dark neutral no longer competes with the average line along the top edge. The table columns follow the same order.

## 1.0.0 -- 2026-09-12

The measurement was reworked after a review found the published dashboard was showing a picture that inverted reality.

### Removed

- **Adoption rate and the `total_commits` denominator.** The denominator came from a `committer-date:` query with no search term, and for that degenerate case the Search API returns an estimate of the index size rather than a count. Re-reading 2026-08-01 gave 7,718,879 against the 36,811,124 captured live, and two dates read in the same minute gave 8.8M for 4 August against 50.8M for 16 August. The dashboard had been reporting 34.3M daily commits against a real GitHub volume of 3-9M, and an adoption rate falling from 5.94% in May to 1.08% in August while Claude commits were more than doubling. The metric is gone rather than published with a caveat.
- **The `generated` column.** `"Generated with Claude Code"` stopped being written to commit messages on 2026-01-08: the ratio against `co_authored` fell from 0.996 to 0.474 that day and to 0.005 by September. It was consuming a third of the daily API budget for 0.5% of the signal.
- `data/model_releases.csv` and `verify_overlap.py`, both superseded.

### Added

- **Per-model breakdown.** Since early January 2026 the trailer names the model, so `data/claude_commits_by_model.csv` records one row per model per day, backfilled to 2025-12-15. All 270 days land inside the 95-105% coverage band. Measured share over the window: Opus 4.8 18.2%, Sonnet 4.6 15.4%, Opus 4.6 14.9%, Opus 5 14.6%, Opus 4.7 10.6%, Fable 5 10.4%, Sonnet 5 6.7%, Opus 4.5 3.8%.
- **Coverage check.** Every run divides the per-model sum by the day's total and warns below 95%, which means a model is missing from `data/model_queries.csv`, or above 105%, which means a query phrase is matching more than it should.
- **A data table** on the dashboard, listing the last 14 days per model.

### Changed

- The dashboard is a stacked area per model on a single axis, replacing the dual-axis line and the static release bands. KPI cards now show growth against 30 days ago and the leading model of the last 7 days.
- `data/claude_commits_daily.csv` is `date,co_authored`. The earlier four-column form remains at `git show 8d7c219:data/claude_commits_daily.csv`.
- `co_authored` was re-read for 2025-12-15 to 2026-09-10 so both series come from one reading of the index, a revision of +9.1% at the median. This also corrected old outliers: 2026-06-28 had been recorded at 997,018 between neighbours of 578,806 and 535,581, and reads 498,761 today.

### Fixed

- **Silent failure.** Every API error used to return `0`, indistinguishable from a genuine zero. Errors now return no value, the day is not written, and the script exits non-zero so the workflow fails visibly instead of staying green and empty.
- **Partial days written on a failed query.** On 2026-09-03 the Opus 5 query hit the rate limit and the day was written without it -- 432,000 commits missing -- after which `--skip-existing` treated the date as complete. A failed query now invalidates the whole day.
- **Local time instead of UTC.** The default window used the machine clock, so an evening run in Europe would request a UTC day still in progress and write partial data. This is how the row removed in February got in.
- **Unbounded recursion** in the rate-limit handler, now a three-attempt loop.
- The self-healing window went from 8 to 30 days, so an outage longer than a week no longer leaves a permanent hole.
- The daily workflow was staging only one of the two data files.

## 0.3.0 -- 2026-02-22

- Model release bands loaded from a CSV, with the model shown in the chart tooltip.

## 0.2.0 -- 2026-02-16

- 2025 historical data backfilled; 7-day averages and a full timeline on the chart.
- Fullscreen mode, release bands, Claude commits on the left axis, a fourth KPI card.
- Self-healing in the daily action after an expired token wrote a row of zeroes.

## 0.1.0 -- 2026-02-15

- Daily tracker over the GitHub Commits Search API, GitHub Action, and a GitHub Pages dashboard.
- `co_authored` and `generated` recorded as separate columns.
