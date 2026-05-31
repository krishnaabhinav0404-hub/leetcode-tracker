# CodePulse Developer Analytics

CodePulse is a modern developer analytics dashboard built with Python, Streamlit, Plotly, and the LeetCode GraphQL API. It turns a public coding profile into a portfolio-ready performance brief with KPI cards, progress lanes, productivity signals, and interactive charts.

## Features

- Public username lookup through LeetCode's GraphQL API
- Dashboard-style homepage with personal branding
- KPI cards for solved inventory, productivity score, acceptance quality, and milestone progress
- Progress tracking widgets for Easy, Medium, and Hard coverage
- Productivity insights such as strongest lane, focus mix, and portfolio signal
- Interactive Plotly charts with a custom analytics color system
- Modern dark SaaS appearance with custom `styles.css`
- Responsive Streamlit columns and dashboard spacing
- Graceful handling for invalid usernames and API/network errors

## Project Structure

```text
leetcode-tracker/
|
├── app.py
├── leetcode_api.py
├── charts.py
├── README.md
├── requirements.txt
├── styles.css
├── screenshots/
└── assets/
```

## Setup

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Open the local Streamlit URL shown in the terminal, usually:

```text
http://localhost:8501
```

## Screenshots

Add screenshots to the `screenshots/` folder after running the app.

Suggested files:

- `screenshots/dashboard-overview.png`
- `screenshots/progress-lanes.png`
- `screenshots/invalid-username.png`

Example:

```md
![CodePulse dashboard overview](screenshots/dashboard-overview.png)
```

## Architecture

`leetcode_api.py` handles the GraphQL request, API errors, and response normalization. `charts.py` owns the reusable Plotly figures. `app.py` manages the Streamlit layout, state, KPI cards, progress widgets, and error states. `styles.css` provides the custom SaaS-inspired visual system.

The app caches each lookup for 15 minutes with `st.cache_data` to keep repeated dashboard loads responsive.
