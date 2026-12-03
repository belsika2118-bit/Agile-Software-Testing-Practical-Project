# AgileSprint – Agile Software Testing System

A practical Week 9 training project built with Python, Flask, SQLite, HTML, CSS and Bootstrap 5.

## Features
- Create sprints lasting 14 calendar days and define sprint goals.
- Manage user stories using the As a / I want / So that format.
- Add and verify acceptance criteria.
- Record Sprint Planning, Daily Scrum, Sprint Review and Sprint Retrospective.
- Maintain a Definition of Done checklist.
- Create test cases, execute them and record Pass, Fail, Blocked or Not Run.
- Track story statuses and view a sprint closure report.
- Sample Sprint 1, User Login story, acceptance criteria, DoD items and a starter test are seeded automatically.

## Run in VS Code on Windows
```powershell
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```
If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in that terminal, then activate. Open http://127.0.0.1:5000. Stop with Ctrl+C.

## Suggested two-week sprint practice
- Day 1: Sprint Planning – agree on sprint goal, select and estimate stories.
- Days 2–4: refine stories and write measurable acceptance criteria.
- Days 2–10: attend Daily Scrum, prepare test cases, test continuously and report defects.
- Days 11–12: retest fixes, run regression and check the DoD.
- Day 13: Sprint Review – demonstrate accepted work and collect feedback.
- Day 14: Retrospective and sprint closure.

## Scrum roles
- Product Owner: orders the Product Backlog and clarifies value and acceptance expectations.
- Scrum Master: helps the team understand Scrum and addresses impediments.
- Developers: create a usable Increment; testers are part of the Developers group in Scrum.
- QA practice: collaborate early, clarify criteria, design and execute tests, report defects and give quality feedback throughout the sprint.

## Project structure
`app.py`, `requirements.txt`, `README.md`, `templates/` (dashboard, sprint, story, ceremony, DoD and report pages), `static/style.css`; SQLite database is created automatically.

## Limitations
Educational demo only. No login, permissions, audit trail, notifications, automatic sprint scheduling or strict workflow enforcement. Users can manually mark a story Done even if criteria or tests are incomplete. Sprint length is 14 calendar days, including weekends.
