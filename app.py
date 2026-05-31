"""Streamlit application for a modern developer analytics dashboard."""

from __future__ import annotations

from pathlib import Path

import streamlit as st

from charts import (
    acceptance_indicator,
    completion_gauge,
    difficulty_completion_chart,
    difficulty_distribution_chart,
)
from leetcode_api import DifficultyStat, LeetCodeAPIError, LeetCodeProfile, fetch_user_profile


APP_DIR = Path(__file__).parent
DEFAULT_USERNAME = "leetcode"


st.set_page_config(
    page_title="CodePulse Developer Analytics",
    page_icon="CP",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_data(ttl=900, show_spinner=False)
def get_profile(username: str) -> LeetCodeProfile:
    """Cache profile lookups briefly to keep the dashboard responsive."""

    return fetch_user_profile(username)


def load_css() -> None:
    css_path = APP_DIR / "styles.css"
    if css_path.exists():
        st.markdown(f"<style>{css_path.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)


def format_number(value: int | None) -> str:
    if value is None:
        return "N/A"
    return f"{value:,}"


def metric_card(label: str, value: str, detail: str, accent: str = "teal") -> None:
    st.markdown(
        f"""
        <div class="metric-card metric-{accent}">
            <p>{label}</p>
            <h3>{value}</h3>
            <span>{detail}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def insight_card(title: str, value: str, detail: str, accent: str) -> None:
    st.markdown(
        f"""
        <div class="insight-card insight-{accent}">
            <div class="insight-dot"></div>
            <p>{title}</p>
            <strong>{value}</strong>
            <span>{detail}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def progress_row(stat: DifficultyStat, accent: str) -> None:
    st.markdown(
        f"""
        <div class="progress-row">
            <div class="progress-copy">
                <strong>{stat.difficulty}</strong>
                <span>{stat.solved:,} of {stat.total:,} solved</span>
            </div>
            <div class="progress-track">
                <div class="progress-fill fill-{accent}" style="width: {stat.completion_rate}%;"></div>
            </div>
            <b>{stat.completion_rate:.1f}%</b>
        </div>
        """,
        unsafe_allow_html=True,
    )


def empty_state() -> None:
    st.markdown(
        """
        <div class="empty-state">
            <p class="eyebrow">CodePulse Studio</p>
            <h2>Build a developer analytics brief from any public coding profile</h2>
            <p>Enter a username in the sidebar to load solved counts, ranking, acceptance quality, visual progress, and portfolio-ready productivity insights.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def productivity_score(profile: LeetCodeProfile) -> int:
    """Blend completion, acceptance, and breadth into a readable portfolio KPI."""

    acceptance = profile.acceptance_rate or 0
    breadth_bonus = min(profile.total_solved / 500, 1) * 20
    return round((profile.overall_completion_rate * 0.45) + (acceptance * 0.35) + breadth_bonus)


def next_milestone(total_solved: int) -> int:
    milestone = ((total_solved // 50) + 1) * 50
    return max(milestone, 50)


def render_dashboard(profile: LeetCodeProfile) -> None:
    display_name = profile.real_name or profile.username
    milestone = next_milestone(profile.total_solved)
    milestone_progress = min((profile.total_solved / milestone) * 100, 100)
    strongest = max(
        [profile.easy, profile.medium, profile.hard],
        key=lambda item: item.completion_rate,
    )

    st.markdown(
        f"""
        <section class="command-center">
            <div class="hero-copy">
                <p class="eyebrow">CodePulse Studio</p>
                <h1>Developer Performance Dashboard</h1>
                <span>Portfolio-ready analytics for <b>{display_name}</b> / @{profile.username}</span>
            </div>
            <div class="profile-chip">
                <small>Public rank</small>
                <strong>{format_number(profile.ranking)}</strong>
                <span>Live coding profile</span>
            </div>
        </section>
        """,
        unsafe_allow_html=True,
    )

    card_cols = st.columns(4)
    with card_cols[0]:
        metric_card(
            "Solved Inventory",
            format_number(profile.total_solved),
            f"{profile.overall_completion_rate:.1f}% of public catalog",
            "teal",
        )
    with card_cols[1]:
        metric_card("Productivity Score", f"{productivity_score(profile)}/100", "Balanced by quality and breadth", "yellow")
    with card_cols[2]:
        metric_card(
            "Acceptance Quality",
            f"{profile.acceptance_rate:.1f}%" if profile.acceptance_rate else "N/A",
            "Accepted attempts signal",
            "coral",
        )
    with card_cols[3]:
        metric_card("Next Milestone", format_number(milestone), f"{milestone - profile.total_solved:,} more to target", "green")

    st.markdown(
        f"""
        <div class="milestone-widget">
            <div>
                <p>Milestone runway</p>
                <strong>{profile.total_solved:,} / {milestone:,}</strong>
            </div>
            <div class="milestone-track">
                <div style="width: {milestone_progress:.1f}%;"></div>
            </div>
            <span>{milestone_progress:.1f}%</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    insight_cols = st.columns(3)
    with insight_cols[0]:
        insight_card("Strongest Lane", strongest.difficulty, f"{strongest.completion_rate:.1f}% completion depth", "teal")
    with insight_cols[1]:
        insight_card("Focus Mix", f"{profile.medium.solved + profile.hard.solved:,}", "Medium plus hard problems solved", "coral")
    with insight_cols[2]:
        insight_card("Portfolio Signal", format_number(profile.contribution_points), "Community contribution points", "yellow")

    top_left, top_right = st.columns([0.82, 1.18])
    with top_left:
        st.markdown('<div class="panel compact-panel"><h2>Progress Lanes</h2>', unsafe_allow_html=True)
        progress_row(profile.easy, "teal")
        progress_row(profile.medium, "orange")
        progress_row(profile.hard, "rose")
        st.markdown("</div>", unsafe_allow_html=True)
    with top_right:
        st.plotly_chart(difficulty_distribution_chart(profile), use_container_width=True)

    chart_left, chart_right = st.columns([1.25, 0.75])
    with chart_left:
        st.plotly_chart(difficulty_completion_chart(profile), use_container_width=True)
    with chart_right:
        st.plotly_chart(completion_gauge(profile), use_container_width=True)
        st.plotly_chart(acceptance_indicator(profile), use_container_width=True)

    bottom_cols = st.columns(3)
    with bottom_cols[0]:
        metric_card("Easy Track", format_number(profile.easy.solved), f"{profile.easy.remaining:,} remaining", "teal")
    with bottom_cols[1]:
        metric_card("Medium Track", format_number(profile.medium.solved), f"{profile.medium.remaining:,} remaining", "orange")
    with bottom_cols[2]:
        metric_card("Hard Track", format_number(profile.hard.solved), f"{profile.hard.remaining:,} remaining", "rose")


def sidebar() -> tuple[str, bool]:
    with st.sidebar:
        st.markdown('<div class="sidebar-brand"><h2>CodePulse</h2><p>Developer analytics studio</p></div>', unsafe_allow_html=True)
        st.markdown("### Workspace")
        st.radio("Section", ["Overview", "Progress", "Signals"], label_visibility="collapsed")
        st.divider()

        st.markdown("### Data Source")
        username = st.text_input(
            "Coding profile username",
            value=DEFAULT_USERNAME,
            placeholder="e.g. neetcode",
            help="Use a public LeetCode username as the data source.",
        )
        submitted = st.button("Generate Brief", type="primary", use_container_width=True)
        st.caption("Live stats are fetched from the public GraphQL endpoint and cached for 15 minutes.")

    return username, submitted


def main() -> None:
    load_css()
    username, submitted = sidebar()

    if "active_username" not in st.session_state:
        st.session_state.active_username = DEFAULT_USERNAME

    if submitted:
        st.session_state.active_username = username.strip()

    if not st.session_state.active_username:
        empty_state()
        return

    try:
        with st.spinner("Loading developer analytics..."):
            profile = get_profile(st.session_state.active_username)
    except LeetCodeAPIError as exc:
        st.error(str(exc))
        empty_state()
        return
    except Exception:
        st.error("Something unexpected happened while loading this profile.")
        empty_state()
        return

    render_dashboard(profile)


if __name__ == "__main__":
    main()
