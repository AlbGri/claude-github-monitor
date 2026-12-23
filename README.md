# Claude Code GitHub Tracker

**Tracking Claude Code adoption across public GitHub repositories.**

This project monitors how widely [Claude Code](https://docs.anthropic.com/en/docs/claude-code/overview) is used across public GitHub repositories by analyzing commit metadata via the GitHub Search API. It runs daily, collecting the number of Claude-attributed commits and breaking them down by Claude model.

<!-- Badges placeholder -->

## Latest Data

**[Live Dashboard](https://claude-github-monitor.albgri.com/)** -- Daily commit volume split by model, with 7-day averages and a data table. Also available at [albgri.github.io/claude-github-monitor](https://albgri.github.io/claude-github-monitor/).

## Methodology

Claude Code appends a `Co-Authored-By` trailer with an `@anthropic.com` email to every commit it creates. The tracker counts those commits with the query `"Co-authored-by" "anthropic.com"`, reading the `total_count` field from the [GitHub Commits Search API](https://docs.github.com/en/rest/search/search?apiVersion=2022-11-28#search-commits) -- one request per query, no pagination.

Since early January 2026 the trailer also names the model (`Co-Authored-By: Claude Opus 5 <noreply@anthropic.com>`), so a second pass runs one query per model listed in `data/model_queries.csv` and produces a per-model breakdown. On 2026-09-05 those queries accounted for 99.3% of the day's total.

### Data accuracy

Every run checks **coverage**: the per-model counts divided by the day's total. A value below 95% means a sizeable model is missing from `data/model_queries.csv` and is logged as a warning; smaller ones are caught by a separate check, described under [Automation](#automation). A value above 105% means either a query phrase is matching more than it should or, far more often, the day's total came back short: GitHub answers heavy queries with `incomplete_results: true` and a partial count, and 2026-08-31 read twice a minute apart gave 706,315 and 652,488. A partial count is a lower bound, so the tracker reads the total again, up to twice, and keeps the highest value. If coverage is still above 105% the day is not written, and the next run reads it again.

Model phrases must always carry the full version number including the decimal. GitHub's search tokenizes `4.8`, so the phrase `Co-Authored-By: Claude Opus 4` also matches 4.6, 4.7 and 4.8 -- measured on 2026-09-05, 40,010 against the 39,774 of the three variants summed.

A name with no decimal cannot be separated that way: `Opus 5` also matches `Opus 5.5`. The `exclude` column of `data/model_queries.csv` lists the phrases to subtract with `NOT`, separated by `|`. Measured on 2026-10-11, the bare `Claude Opus 5` phrase counted 1,063,865 commits, of which 1,029,381 were Opus 5.5. The column also lists versions that are not out yet, up to the five that GitHub allows in a query, so a new release is left out of the old row instead of inflating it.

`Sonnet 4` predates that column and instead carries the full trailer including `<noreply@anthropic.com>`. That form is exact but **not** a general fix: the trailer address is not always `noreply@anthropic.com`, and appending it drops Opus 5 by 29% and Fable 5 by 87%. Use it only to break a collision.

A single failed query invalidates the whole day rather than dropping one model. Skipping just the failed model looked safer until 2026-09-03 was written without Opus 5 -- 432,000 commits missing -- and `--skip-existing` then treated the day as complete.

A day read again later usually counts more, because GitHub's commit index is still catching up at capture time. Totals have risen by 1% to 20%, and 2026-09-05 went from 736,312 to 829,757 in six days. This is why the daily run reads each day again a week later. Structural undercounting (private repos, trailer opt-out) is far larger, so the real figure is in any case **higher** than reported.

### Why there is no adoption rate

Earlier versions divided Claude commits by the total number of public commits per day, obtained with a bare `committer-date:` query. That query has no search term, and for that degenerate case the Search API returns an estimate of the index size rather than a count: re-reading 2026-08-01 gave 7,718,879 against the 36,811,124 captured live, and two dates read in the same minute gave 8.8M for 4 August and 50.8M for 16 August. The metric was removed rather than published with a caveat. The historical column is still in git history.

## Setup

### Prerequisites

- Python 3.10+
- A [GitHub Personal Access Token](https://github.com/settings/tokens) (free, no special scopes needed)

### Installation

```bash
git clone https://github.com/AlbGri/claude-github-monitor.git
cd claude-github-monitor
pip install -r requirements.txt
```

### Usage

Set your GitHub token:

```bash
# Linux/macOS
export GITHUB_TOKEN="ghp_yourtoken"

# Windows (cmd)
set GITHUB_TOKEN=ghp_yourtoken

# Windows (PowerShell)
$env:GITHUB_TOKEN = "ghp_yourtoken"
```

Run the tracker:

```bash
# Single day
python claude_github_tracker.py --date 2026-09-05

# Date range
python claude_github_tracker.py --from 2026-01-01 --to 2026-09-10

# Last 30 days, skipping what is already collected (default)
python claude_github_tracker.py --skip-existing

# Same, and read again the day collected a week earlier
python claude_github_tracker.py --skip-existing --reread 7

# Look for models that are not tracked yet
python check_new_models.py

# Backfill only the per-model series, faster
python claude_github_tracker.py --from 2025-12-06 --to 2026-09-10 --models-only --rate 25

# Backfill a single model, leaving the other counts for those days untouched
python claude_github_tracker.py --from 2026-01-01 --to 2026-09-10 --models-only --only-model "Opus 5" --rate 25
```

Two CSVs are produced:

| File | Columns |
|---|---|
| `data/claude_commits_daily.csv` | `date`, `co_authored` |
| `data/claude_commits_by_model.csv` | `date`, `model`, `commits` (long format; zero rows omitted) |

The trailer began naming the model on **2025-12-06**, and the change rolled out over about a week: the unnamed form covered 95% of the day's commits on 5 December, 61% on the 6th and 21% by the 12th. Both series therefore run from 2025-02-01, but before December 2025 the breakdown holds a single row, `Unnamed`, which is all the commits recorded at the time.

`data/model_queries.csv` holds the search phrase for each model and is the one file to update when a new model ships.

## Automation

A GitHub Action (`.github/workflows/daily-track.yml`) runs the tracker automatically once a day. It asks for 06:00 UTC, but GitHub queues scheduled jobs and the start time varies. Most runs begin between 11:00 and 16:00 UTC, some as late as 02:00 the next day. A late run still counts for the day it was scheduled on, so no day is read less than six hours after it ends. It:

1. Checks out the repository
2. Installs Python and dependencies
3. Runs the tracker with `--skip-existing` over a 30-day window, so a missed day is picked up on the next run instead of leaving a permanent hole
4. Reads again the day collected a week earlier, when GitHub's index has settled, and keeps the higher total
5. Commits and pushes both updated CSVs back to the repository
6. Reads the trailers of a few hundred commits and fails if they name a model that `data/model_queries.csv` does not list

The tracker exits non-zero when no day could be written, so a dead token or a pattern that stopped matching fails the workflow visibly instead of leaving it green and empty.

The action uses a repository secret `GH_PAT` for API authentication. To set it up:

1. Go to your GitHub repo > **Settings** > **Secrets and variables** > **Actions**
2. Click **New repository secret**
3. Name: `GH_PAT`, Value: your GitHub Personal Access Token

Manual runs are also supported via the "Run workflow" button in the Actions tab. With a first and a last day, a manual run reads those days again instead of doing the daily job.

## Limitations

- **Lower bound by design**: only **public** repositories are indexed. Private, internal, and enterprise usage is invisible.
- **Trailer opt-out**: users can disable or modify the `Co-Authored-By` trailer, making those commits undetectable.
- **Model coverage depends on config**: a model absent from `data/model_queries.csv` lands nowhere until someone adds it. The daily run turns red when it finds one. Models are never added automatically, because trailers are public text that anyone can write.
- **No denominator**: the tracker reports absolute volume, not a share of all GitHub activity. See *Why there is no adoption rate* above.
- **API rate limits**: the script defaults to 10 req/min (the limit is 30 for authenticated users) and issues one query per model per day. What bites in practice is GitHub's secondary rate limit, which depends on the cost of the queries rather than their number and triggers well below 30 req/min; the tracker then waits 60, 120 and 240 seconds before giving up on the day. In December 2026 a full day of 20 queries took 8 to 9 minutes, which makes about 40 hours for 270 days.

## Related

- [GitHub Archive](https://www.gharchive.org/) -- Public dataset of all GitHub events (alternative data source for deeper analysis)
- [Anthropic](https://www.anthropic.com/) -- Maker of Claude Code

## Changelog

Notable changes are recorded in [CHANGELOG.md](CHANGELOG.md). Version 1.0.0 removed the adoption-rate metric and added the per-model breakdown.

## License

[AGPL-3.0](LICENSE)
