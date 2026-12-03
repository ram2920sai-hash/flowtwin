# FlowTwin — Campus Mess Planning & Simulation

FlowTwin explores queues, seating and food planning in a university mess. A
procedural 3D dining hall uses the visual identity of the supplied campus
photos and video frames: dark tables, colourful chairs, square columns,
wood-front counters, communal handwash sinks, bottled-water dispensers and
exposed building services. Positions and capacity remain approximate until
a measured layout is supplied.

## What works

- Responsive landing page and a real WebGL 3D scene: orbit, pan, zoom, top
  view, spatial labels and object selection. This is geometry, not a background image.
- Seeded Python discrete-event simulation, finite serving stations and seats,
  two FIFO queues, food-portion limits, playback, graphs and bottleneck suggestions.
- Tested what-if controls: extra station, extra seats, staggered arrivals,
  faster service and higher attendance.
- Registration, login, logout, profile editing and password changes.
- Student/manager roles enforced by the API. Public registration cannot grant
  manager privileges.
- Private saved scenarios: create, list/search/sort, rename, delete, compare
  up to three and download a CSV including assumptions and queue series.
- Manager meal plans and operational records; student attending/skipping
  choices; staff-observed crowd counts; separate prepared food, unserved food
  and plate-waste weights; validation and exports.
- Private student feedback, manager resolution and student-owned deletion.
- A meal page that refreshes staff-entered data every 30 seconds.

## Local start — Windows

Install Python 3.12+ if necessary. Open PowerShell in this directory and run:

```powershell
.\start.ps1
```

The script creates a virtual environment and installs the two local dependencies.
Open **http://127.0.0.1:5055**. SQLite creates `flowtwin.db` in this folder.
An untracked `instance/session.key` retains local sessions across restarts.
The server is bound to localhost and is for development, not public hosting.

If your PowerShell policy prevents running scripts, use commands directly:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install Flask==3.1.3 SQLAlchemy==2.0.45
.\.venv\Scripts\python.exe -m flask --app app init-db
.\.venv\Scripts\python.exe app.py
```

## Local start — Linux/macOS

```sh
sh start.sh
```

### Create your manager account

Create student accounts in the UI. In a second terminal, run the following and
enter the name, email and a password of at least 10 characters when prompted:

```powershell
.\.venv\Scripts\python.exe -m flask --app app create-manager
```

On Linux/macOS use `.venv/bin/python -m flask --app app create-manager`.
Passwords are not stored in the source or shown on the command line. The
command does not promote an existing student account; choose a separate manager
email. No default public manager password is included.

## Stack and architecture

| Layer | Choice | Reason |
|---|---|---|
| Frontend | HTML, CSS, JavaScript ES modules | Inspectable, small toolchain and no required build step to run the delivered app |
| 3D | Three.js + OrbitControls | Real camera controls, procedural furniture, selectable zones and playback geometry |
| API | Python Flask | A clear beginner-friendly route layer that also serves frontend assets |
| Data | SQLAlchemy, SQLite locally, PostgreSQL in production | Persist accounts and records; one model layer supports both environments |
| Simulation | Python heap-based discrete-event model | Deterministic, auditable queue calculations without an external AI API |
| Fonts | Self-hosted Manrope and Inter | The approved visual direction without external browser font requests |

The browser and API use the same origin, so no CORS allowance or public API
secret is needed. Static assets are committed under `static/vendor` and
`static/fonts`; Node is needed only to refresh those assets.

```sh
npm ci
npm run vendor
npm run check
```

### Data model

| Table | Purpose |
|---|---|
| users | Student/manager accounts and password hashes |
| scenarios | User-owned settings and server-calculated results |
| meals | One meal period per date with observed and planned quantities |
| attendance | One current attendance choice per user and meal |
| feedback | Student observations with manager resolution status |
| rate_limits | Atomic, database-backed request counters across server workers |

`init-db` creates the initial schema without deleting existing data. For later
schema changes, introduce versioned migrations (for example Alembic) before
updating a deployed database. `create_all` is not an upgrade migration system.

## Simulation specification

Time is in minutes; service input is seconds/person. Attendance and prepared
portions are counts. Actual food/waste weights are kilograms and are never
silently converted to portions.

1. A seeded random generator creates uniformly spread or triangular lunch-rush
   arrivals. An all-at-once mode supplies a simple validation example.
2. A min-heap stores station availability. An attendee waits for the earliest
   station, receives service, and releases it.
3. A second min-heap stores seat availability. An attendee waits for a seat,
   remains for the fixed dining time, and releases it.
4. Prepared portions limit the number entering service. Remaining attendees
   are counted as unserved demand.
5. An event sweep calculates exact peak serving queues and peak seat occupancy.
   Charts sample that event history for display. Playback renders up to 120
   attendees to keep the scene usable; metrics include all modeled attendees.

Fixed service times, pooled interchangeable seats, and one portion per person
are assumptions. The model excludes walking time, varying food choices,
refills, equipment failures and water/handwash queues. It does not use CCTV,
sensors, historical forecasting, a trained AI model, or photogrammetry.
In particular, spare simulated portions are **not measured food waste**.

### A viva-friendly validation example

20 students arrive together, service is 120 seconds/person, seats are 24,
20 portions are prepared and dining takes 3 minutes. With 2 stations the
average wait is 9 minutes and the last diner finishes at minute 23. With 4
stations the average wait is 4 minutes and the last finishes at minute 13.
These are known-model checks, not measured campus performance.

## Testing

```sh
python -m unittest tests -v
npm run check
```

Tests cover analytically known queues, resource invariants, reproducibility,
food accounting, CSRF, authentication/roles, user isolation, scenario CRUD/CSV,
meal and attendance workflows, food validation, feedback permissions, logout,
database persistence and security headers. Tests use temporary SQLite databases.
PostgreSQL and a production host require their own deployment smoke checks.

## Online deployment — Render + Neon PostgreSQL

The delivered source is configured for this route. A live URL is only valid
after an actual host deployment succeeds; localhost is not a deployed site.

1. Create a private GitHub repository and push this folder. Keep `.env`,
   `instance`, `*.db`, `.venv` and `node_modules` excluded. Vendored assets must
   be included so Render does not need Node to build the frontend.
2. Create a Neon PostgreSQL project. Copy the pooled connection string from
   its Connect panel. Retain its TLS query parameters, such as `sslmode=require`.
3. Open Render, choose **New → Blueprint**, connect the GitHub repository and
   select `render.yaml`. Alternatively create a Python Web Service manually.
4. Set `DATABASE_URL` to the Neon URL. Either `postgresql://...` or
   `postgresql+psycopg://...` is accepted. Render's blueprint generates
   `SECRET_KEY`; `APP_ENV` must be `production`.
5. Build command: `pip install -r requirements.txt`.
6. Start command: `python -m flask --app app init-db && gunicorn app:app --bind 0.0.0.0:$PORT --workers 2 --timeout 60`.
7. Wait for the host to report a healthy deployment, then visit its actual
   assigned HTTPS URL. Check `/api/health`, registration, simulation, and saving
   a scenario. Restart the service and confirm the saved scenario remains.
8. Create a manager using a trusted host shell or run the CLI locally against
   that production database with the same production environment. Never place
   a manager password in Git, JavaScript, a Docker build argument or screenshots.
9. Test manager meal creation, student attendance, closing a meal, report
   export and logout on the live URL before submitting it.

Free hosting has quotas and cold starts. Render's free PostgreSQL service is
time-limited; use a separate durable PostgreSQL provider and check current
Render/Neon plans before committing to a host. Never deploy SQLite on an
ephemeral web-service filesystem.

Official setup documentation:
- https://render.com/docs/deploy-flask
- https://render.com/docs/free
- https://neon.com/docs/connect/connect-from-any-app

An alternative host can run the included Dockerfile with the same three
environment variables. The container runs as a non-root user. HTTPS must be
terminated at the host; production session cookies require HTTPS.

## Security and operational notes

- Salted Werkzeug scrypt password hashes, HttpOnly/SameSite cookies, CSRF on
  every mutation, role/ownership checks on the server, parameterized SQL,
  security headers, payload limits and persistent rate counters.
- Production refuses to start without a long secret and a persistent database URL.
- The current app is one campus workspace. Registration does not verify a
  university domain/email. Add verified enrollment or an allowlist before
  opening a real institution's portal broadly.
- Rate limits use the actual peer address, not arbitrary forwarding headers.
  Configure trusted proxy handling for your specific production host before a
  larger rollout, or users behind a proxy may share a limit.
- For a production rollout add mail-based recovery/verification, backup and
  restore procedures, session revocation, an audit log and data-retention rules.
  These are not presented as implemented features.
- No source photographs, identifiable people, access tokens, passwords or
  live database files are included in the downloadable source package.

## Mentor walkthrough

Open the studio → run a baseline → save it → add one serving point → save
again → compare → export CSV. As manager, publish a meal. As student, confirm
attendance. As manager, record observed counts and weights and close the meal.
Open Reports to show the separation between modeled outcomes and observed data.

## Streamlit Community Cloud + Supabase

Use `streamlit_app.py` as the app entry point. The embedded interface uses the
existing FlowTwin frontend and Flask API. Include the entire `static/` folder
in the repository.

In Supabase, copy the **Session pooler** PostgreSQL connection string from
**Connect**. Use a dedicated FlowTwin project with the Data API disabled because the backend connects directly to PostgreSQL. Set these
values in **Advanced settings → Secrets** on Streamlit Community Cloud:

```toml
APP_ENV = "production"
DATABASE_URL = "postgresql://USER:PASSWORD@HOST:5432/postgres?sslmode=require"
SECRET_KEY = "replace-with-a-fresh-random-value-of-at-least-32-characters"
```

The first launch creates the tables. Local development can use the existing
SQLite defaults with `python -m streamlit run streamlit_app.py`.
