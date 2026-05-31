"""Plotly chart builders for the developer analytics dashboard."""

from __future__ import annotations

import plotly.graph_objects as go

from leetcode_api import LeetCodeProfile


BACKGROUND = "rgba(0,0,0,0)"
PAPER = "rgba(0,0,0,0)"
GRID = "rgba(107, 114, 128, 0.20)"
TEXT = "#f7f2ea"
MUTED = "#a8b3aa"
COLORS = {
    "Easy": "#2dd4bf",
    "Medium": "#f97316",
    "Hard": "#fb7185",
    "Remaining": "#2b3640",
}


def _base_layout(fig: go.Figure, height: int = 360) -> go.Figure:
    fig.update_layout(
        height=height,
        paper_bgcolor=PAPER,
        plot_bgcolor=BACKGROUND,
        font={"family": "Manrope, Segoe UI, sans-serif", "color": TEXT},
        margin={"l": 24, "r": 24, "t": 48, "b": 28},
        legend={
            "orientation": "h",
            "yanchor": "bottom",
            "y": 1.02,
            "xanchor": "right",
            "x": 1,
            "font": {"color": MUTED},
        },
    )
    return fig


def difficulty_distribution_chart(profile: LeetCodeProfile) -> go.Figure:
    """Donut chart showing solved questions by difficulty."""

    labels = ["Easy", "Medium", "Hard"]
    values = [profile.easy.solved, profile.medium.solved, profile.hard.solved]

    fig = go.Figure(
        data=[
            go.Pie(
                labels=labels,
                values=values,
                hole=0.62,
                marker={"colors": [COLORS[label] for label in labels]},
                textinfo="label+percent",
                textfont={"color": TEXT, "size": 13},
                hovertemplate="<b>%{label}</b><br>Solved: %{value}<extra></extra>",
            )
        ]
    )
    fig.update_layout(
        title={"text": "Skill Mix", "font": {"size": 18}},
        annotations=[
            {
                "text": f"<b>{profile.total_solved}</b><br><span style='color:{MUTED}'>shipped</span>",
                "showarrow": False,
                "font": {"size": 18, "color": TEXT},
            }
        ],
    )
    return _base_layout(fig)


def difficulty_completion_chart(profile: LeetCodeProfile) -> go.Figure:
    """Stacked bar chart comparing solved and remaining problems."""

    difficulties = [profile.easy, profile.medium, profile.hard]
    labels = [item.difficulty for item in difficulties]

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            name="Solved",
            x=labels,
            y=[item.solved for item in difficulties],
            marker_color=[COLORS[label] for label in labels],
            hovertemplate="<b>%{x}</b><br>Solved: %{y}<extra></extra>",
        )
    )
    fig.add_trace(
        go.Bar(
            name="Open",
            x=labels,
            y=[item.remaining for item in difficulties],
            marker_color=COLORS["Remaining"],
            hovertemplate="<b>%{x}</b><br>Open: %{y}<extra></extra>",
        )
    )
    fig.update_layout(
        title={"text": "Coverage Pipeline", "font": {"size": 18}},
        barmode="stack",
        yaxis={"title": "", "gridcolor": GRID, "zerolinecolor": GRID},
        xaxis={"title": "", "gridcolor": GRID},
    )
    return _base_layout(fig)


def completion_gauge(profile: LeetCodeProfile) -> go.Figure:
    """Gauge chart for overall catalog completion."""

    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=profile.overall_completion_rate,
            number={"suffix": "%", "font": {"size": 34, "color": TEXT}},
            title={"text": "Catalog Coverage", "font": {"size": 18, "color": TEXT}},
            gauge={
                "axis": {"range": [0, 100], "tickcolor": MUTED},
                "bar": {"color": "#14b8a6"},
                "bgcolor": "#171d22",
                "borderwidth": 0,
                "steps": [
                    {"range": [0, 30], "color": "rgba(251, 113, 133, 0.20)"},
                    {"range": [30, 70], "color": "rgba(249, 115, 22, 0.18)"},
                    {"range": [70, 100], "color": "rgba(45, 212, 191, 0.18)"},
                ],
            },
        )
    )
    return _base_layout(fig, height=300)


def acceptance_indicator(profile: LeetCodeProfile) -> go.Figure:
    """Compact gauge for acceptance rate when available."""

    value = profile.acceptance_rate or 0
    fig = go.Figure(
        go.Indicator(
            mode="number+gauge",
            value=value,
            number={"suffix": "%", "font": {"size": 28, "color": TEXT}},
            title={"text": "Quality Signal", "font": {"size": 16, "color": TEXT}},
            gauge={
                "shape": "bullet",
                "axis": {"range": [0, 100], "tickcolor": MUTED},
                "bar": {"color": "#facc15"},
                "bgcolor": "#171d22",
                "borderwidth": 0,
            },
        )
    )
    return _base_layout(fig, height=190)
