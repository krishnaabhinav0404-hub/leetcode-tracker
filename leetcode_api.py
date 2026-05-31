"""LeetCode GraphQL client and response normalization helpers."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import requests


LEETCODE_GRAPHQL_URL = "https://leetcode.com/graphql/"


class LeetCodeAPIError(Exception):
    """Raised when LeetCode cannot return a usable profile payload."""


@dataclass(frozen=True)
class DifficultyStat:
    """Solved and total problem counts for one difficulty level."""

    difficulty: str
    solved: int
    total: int

    @property
    def remaining(self) -> int:
        return max(self.total - self.solved, 0)

    @property
    def completion_rate(self) -> float:
        if self.total == 0:
            return 0.0
        return round((self.solved / self.total) * 100, 1)


@dataclass(frozen=True)
class LeetCodeProfile:
    """Normalized data used by the Streamlit dashboard."""

    username: str
    real_name: str
    ranking: int | None
    total_solved: int
    total_questions: int
    easy: DifficultyStat
    medium: DifficultyStat
    hard: DifficultyStat
    acceptance_rate: float | None
    contribution_points: int
    reputation: int

    @property
    def overall_completion_rate(self) -> float:
        if self.total_questions == 0:
            return 0.0
        return round((self.total_solved / self.total_questions) * 100, 1)


PROFILE_QUERY = """
query getUserProfile($username: String!) {
  matchedUser(username: $username) {
    username
    profile {
      realName
      ranking
      reputation
    }
    submitStatsGlobal {
      acSubmissionNum {
        difficulty
        count
        submissions
      }
    }
    contributions {
      points
    }
  }
  allQuestionsCount {
    difficulty
    count
  }
}
"""


def _post_graphql(username: str, timeout: int = 12) -> dict[str, Any]:
    """Send the GraphQL request with browser-like headers."""

    headers = {
        "Content-Type": "application/json",
        "Referer": f"https://leetcode.com/{username}/",
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125 Safari/537.36"
        ),
    }
    payload = {"query": PROFILE_QUERY, "variables": {"username": username}}

    try:
        response = requests.post(
            LEETCODE_GRAPHQL_URL,
            json=payload,
            headers=headers,
            timeout=timeout,
        )
        response.raise_for_status()
    except requests.exceptions.Timeout as exc:
        raise LeetCodeAPIError("LeetCode took too long to respond. Please try again.") from exc
    except requests.exceptions.RequestException as exc:
        raise LeetCodeAPIError("Could not connect to LeetCode right now.") from exc

    try:
        body = response.json()
    except ValueError as exc:
        raise LeetCodeAPIError("LeetCode returned an unreadable response.") from exc

    if body.get("errors"):
        message = body["errors"][0].get("message", "LeetCode returned an API error.")
        raise LeetCodeAPIError(message)

    return body.get("data", {})


def _count_by_difficulty(items: list[dict[str, Any]]) -> dict[str, int]:
    return {item.get("difficulty", ""): int(item.get("count") or 0) for item in items}


def _submission_count(items: list[dict[str, Any]]) -> int:
    return sum(int(item.get("submissions") or 0) for item in items)


def _build_difficulty(
    label: str,
    solved_counts: dict[str, int],
    question_counts: dict[str, int],
) -> DifficultyStat:
    return DifficultyStat(
        difficulty=label,
        solved=solved_counts.get(label, 0),
        total=question_counts.get(label, 0),
    )


def fetch_user_profile(username: str) -> LeetCodeProfile:
    """Fetch and normalize public LeetCode stats for a username."""

    clean_username = username.strip()
    if not clean_username:
        raise LeetCodeAPIError("Enter a LeetCode username to load the dashboard.")

    data = _post_graphql(clean_username)
    matched_user = data.get("matchedUser")
    if not matched_user:
        raise LeetCodeAPIError(f"No LeetCode profile found for '{clean_username}'.")

    submit_stats = matched_user.get("submitStatsGlobal", {}).get("acSubmissionNum", [])
    all_questions = data.get("allQuestionsCount", [])
    solved_counts = _count_by_difficulty(submit_stats)
    question_counts = _count_by_difficulty(all_questions)

    total_solved = solved_counts.get("All", 0)
    total_submissions = _submission_count(submit_stats)
    acceptance_rate = None
    if total_submissions:
        acceptance_rate = round((total_solved / total_submissions) * 100, 1)

    profile = matched_user.get("profile") or {}
    contributions = matched_user.get("contributions") or {}

    return LeetCodeProfile(
        username=matched_user.get("username") or clean_username,
        real_name=profile.get("realName") or "",
        ranking=profile.get("ranking"),
        total_solved=total_solved,
        total_questions=question_counts.get("All", 0),
        easy=_build_difficulty("Easy", solved_counts, question_counts),
        medium=_build_difficulty("Medium", solved_counts, question_counts),
        hard=_build_difficulty("Hard", solved_counts, question_counts),
        acceptance_rate=acceptance_rate,
        contribution_points=int(contributions.get("points") or 0),
        reputation=int(profile.get("reputation") or 0),
    )
