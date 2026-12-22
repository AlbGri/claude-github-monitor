#!/usr/bin/env python3
"""Fails when recent commits name a Claude model that is not tracked yet.

Coverage alone misses a new model: on its first day Opus 5.6 was 5.6% of the commits,
and leaving it out would still have given 95.7%, above the 95% threshold. This check
reads the trailers of a few hundred commits and compares the names with
data/model_queries.csv.

It only reports. Trailers are public text that anyone can write, so a model is added
by hand, after checking that it exists.

Usage:
  python check_new_models.py
"""

import collections
import re
import sys
import time

from claude_github_tracker import (
    MODEL_QUERIES_CSV,
    QUERY_CO_AUTHORED,
    last_complete_day,
    load_model_queries,
    log,
    search_commits,
)

# One-minute windows spread over the day: a whole-day search returns its best matches,
# not a sample.
WINDOWS = ["01:10", "04:10", "07:10", "10:10", "13:10", "16:10", "19:10", "22:10"]
COMMITS_PER_WINDOW = 100
DELAY_SECONDS = 6

# A single author can invent a name. Three repositories in a few minutes hardly can.
MIN_REPOS = 3

# Letters, digits and one dot only: the name ends up in the workflow log, where other
# characters could be read as a command.
MODEL_NAME = re.compile(
    r"(?im)^co-authored-by:\s*claude ([a-z]{3,20} \d{1,2}(?:\.\d{1,2})?)\b[^<\n]*<[^>\n]*anthropic\.com>"
)
NOT_MODELS = {"Code"}


def sample_model_names(day: str) -> tuple[dict[str, set[str]], int]:
    """Collects the model names found in the trailers of a sample of commits.

    Args:
        day: Date in YYYY-MM-DD format.

    Returns:
        The repositories each name was found in, and the number of commits read.
    """
    repos_by_name: dict[str, set[str]] = collections.defaultdict(set)
    commits_read = 0

    for i, start in enumerate(WINDOWS):
        window = f"{day}T{start}:00Z..{day}T{start}:59Z"
        data = search_commits(window, QUERY_CO_AUTHORED, COMMITS_PER_WINDOW)
        if data is None:
            break   # search_commits has already waited and retried: judge on what was read
        for item in data["items"]:
            commits_read += 1
            for name in MODEL_NAME.findall(item["commit"]["message"]):
                repos_by_name[name.title()].add(item["repository"]["full_name"])
        if i < len(WINDOWS) - 1:
            time.sleep(DELAY_SECONDS)

    return repos_by_name, commits_read


def find_untracked(repos_by_name: dict[str, set[str]], tracked: set[str]) -> dict[str, int]:
    """Returns the untracked names seen in enough repositories, with the repository count."""
    return {
        name: len(repos)
        for name, repos in repos_by_name.items()
        if name not in tracked
        and name.split()[0] not in NOT_MODELS
        and len(repos) >= MIN_REPOS
    }


def main() -> None:
    day = last_complete_day().strftime("%Y-%m-%d")
    tracked = {model for model, _ in load_model_queries()}
    repos_by_name, commits_read = sample_model_names(day)

    if not commits_read:
        print(f"::error title=New model check not done::No commits could be read for {day}.")
        sys.exit(1)

    log.info("%s: %d commits read", day, commits_read)
    for name, repos in sorted(repos_by_name.items(), key=lambda pair: -len(pair[1])):
        log.info("  %-14s %4d repos%s", name, len(repos), "" if name in tracked else "  (not tracked)")

    untracked = find_untracked(repos_by_name, tracked)
    for name, repos in untracked.items():
        print(
            f"::error title=Model not tracked::{name} is in the trailers of {repos} repositories "
            f"on {day} but not in {MODEL_QUERIES_CSV.as_posix()}. If the model exists, add it "
            "and collect again the days since its release."
        )
    if untracked:
        sys.exit(1)


if __name__ == "__main__":
    main()
