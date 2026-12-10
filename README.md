# FlowTwin — Campus Mess Planning & Simulation

> **FlowTwin** is a campus mess planning and simulation platform. It helps students and mess managers explore how arrival patterns, serving capacity, available seating and prepared food portions can affect queues and dining operations.
>
> The project combines a procedural 3D dining-hall scene, a seeded Python discrete-event simulation, user accounts, saved scenarios, meal operations and reporting. Simulated results and staff-observed operational records are kept separate so that estimates are not presented as real measurements.

---

## Quick Links

| Resource | Link or command |
|---|---|
| Live FlowTwin application | [Open FlowTwin](https://flowtwin-saiu.streamlit.app/) |
| Source code | [GitHub repository](https://github.com/ram2920sai-hash/flowtwin) |
| Windows startup | Double-click `Open FlowTwin.bat` |
| Local application | http://127.0.0.1:5055 |
| Python tests | `python -m unittest tests -v` |

**Suggested first run** — Open the 3D studio, run the lunch-rush baseline, add one serving station, and compare the average wait and longest queue.

## Table of Contents

1. [Project Overview](#project-overview)
2. [Goals and Scope](#goals-and-scope)
3. [Main Features](#main-features)
4. [3D Dining-Hall Experience](#3d-dining-hall-experience)
5. [Queue and Dining Simulation](#queue-and-dining-simulation)
6. [What-If Experiments](#what-if-experiments)
7. [Accounts and Permissions](#accounts-and-permissions)
8. [Scenario Management](#scenario-management)
9. [Meal Operations and Food Records](#meal-operations-and-food-records)
10. [Feedback and Reporting](#feedback-and-reporting)
11. [Technology Stack](#technology-stack)
12. [Application Architecture](#application-architecture)
13. [Database Design](#database-design)
14. [Prerequisites](#prerequisites)
15. [Run Locally on Windows](#run-locally-on-windows)
16. [Run Locally on Linux or macOS](#run-locally-on-linux-or-macos)
17. [Create the First Manager Account](#create-the-first-manager-account)
18. [Run Tests](#run-tests)
19. [Simulation Assumptions and Limitations](#simulation-assumptions-and-limitations)
20. [Known-Model Validation Example](#known-model-validation-example)
21. [Online Deployment: Render and Neon](#online-deployment-render-and-neon)
22. [Alternative Deployment: Streamlit Cloud and Supabase](#alternative-deployment-streamlit-cloud-and-supabase)
23. [Environment and Production Configuration](#environment-and-production-configuration)
24. [Security and Privacy](#security-and-privacy)
25. [Suggested Mentor or Project Demonstration](#suggested-mentor-or-project-demonstration)
26. [Future Improvements](#future-improvements)
27. [Project Status and Important Notes](#project-status-and-important-notes)
28. [Official Documentation](#official-documentation)

---

## Project Overview

University mess facilities may experience busy periods in which students arrive around the same time. During these periods, students may wait for food service or available seating. Managers also need to plan meal quantities and understand how operational changes could affect the dining experience.

FlowTwin provides an interactive environment for exploring these situations. Users can change simulation inputs, run a model, inspect the results and compare different operational scenarios. The application also provides a separate workflow for recording meal plans and staff-observed data.

The project has two complementary sides:

- **Planning and simulation:** a controlled model that estimates queues, service completion and seat occupancy under stated assumptions.
- **Meal operations and records:** manager-entered meal information, student attendance choices, staff observations, food weights and feedback.

These two sides are intentionally distinguished. A simulated result is an estimate produced by the model. A staff-entered observation is an operational record. One must not be treated as the other.

### Project objectives

- Make dining-hall layout and capacity easier to understand through a 3D scene.
- Demonstrate how serving stations and seats influence waiting and completion times.
- Allow users to test operational changes before treating them as real-world decisions.
- Give students a way to view meal information and record whether they plan to attend.
- Give managers a place to maintain meal plans and operational records.
- Keep user-owned scenarios and feedback private through server-side permission checks.
- Export useful data for review and project demonstration.

---

## Goals and Scope

FlowTwin is designed as a planning and learning tool for a university mess environment. The current layout is procedural and approximate. It uses the visual direction of the supplied campus reference photos and video frames, including:

- Dark dining tables and colourful chairs.
- Square structural columns.
- Counters with wood-style front panels.
- Communal handwash sinks.
- Bottled-water dispensers.
- Exposed building services.

The 3D arrangement communicates the type of dining space being modelled. It is not a measured architectural survey. Object positions, room dimensions and capacity remain approximate until a verified layout and measurements are provided.

---

## Main Features

### Interactive 3D studio

- Responsive application layout for desktop and smaller screens.
- Real WebGL-based 3D scene rendered with Three.js.
- Orbit, pan and zoom camera controls.
- Top-view inspection.
- Spatial labels for important areas and resources.
- Selectable scene objects and zones.
- Simulation playback represented in the 3D environment.

### Discrete-event simulation

- Seeded Python random-number generation for repeatable experiments.
- Uniformly spread, triangular lunch-rush and all-at-once arrival patterns.
- Finite serving stations and finite seating capacity.
- Two separate FIFO queues: one for food service and one for seating.
- Prepared-portion limits and unserved-demand accounting.
- Peak serving-queue and seat-occupancy calculations.
- Playback controls and charts for inspecting the model output.
- Bottleneck suggestions based on the simulation results.

### What-if planning

Users can compare a baseline with alternative operating conditions, including:

- Adding a serving station.
- Adding seats.
- Staggering student arrivals.
- Increasing service speed.
- Increasing attendance.

The controls change model inputs and rerun the simulation. They do not directly change or measure the physical campus mess.

### User accounts

- Student registration and login.
- Logout.
- Profile editing.
- Password changes.
- Student and manager roles.
- Server-side role and ownership checks.
- Public registration cannot assign manager privileges.

### Private scenario workspace

- Create and save scenarios.
- List, search and sort saved scenarios.
- Rename or delete owned scenarios.
- Compare up to three scenarios.
- Download scenario data as CSV, including assumptions and queue series.
- Keep scenario access private to the owning user.

### Meal operations

- Manager-created meal plans.
- Student attending or skipping choices.
- Staff-entered crowd counts.
- Separate records for prepared food, unserved food and plate-waste weights.
- Input validation and data exports.
- Meal page refreshes staff-entered data every 30 seconds.

### Feedback and reports

- Students can submit private feedback.
- Managers can review feedback and record a resolution status.
- Students can delete feedback they own.
- Operational records can be reviewed and exported.
- Simulated spare portions remain separate from measured food-waste records.

---

## 3D Dining-Hall Experience

The dining hall is created procedurally from 3D geometry. It is not a flat image used as the scene background.

The scene represents key physical elements such as tables, chairs, columns, counters, wash areas and water dispensers. Users can inspect the space using the camera controls:

| Control | Purpose |
|---|---|
| Orbit | Rotate the camera around the scene |
| Pan | Move the camera view across the scene |
| Zoom | Move closer to or farther from the scene |
| Top view | Inspect the layout from above |
| Object selection | Select supported objects or zones |
| Spatial labels | Identify important scene areas |

The scene can also show simulation playback. For performance, playback renders up to 120 attendee representations. The simulation metrics are still calculated for all attendees in the model.

### Layout accuracy

The current scene is a conceptual representation. It must not be treated as a construction drawing, fire-safety plan, accessibility assessment or verified seating inventory. Accurate real-world capacity requires measured room dimensions, furniture positions and confirmed usable seats.

---

## Queue and Dining Simulation

FlowTwin uses a Python heap-based discrete-event model. Time is represented in minutes, while the service input is entered in seconds per person.

### Simulation resources

The model contains two limited resources:

1. **Serving stations:** a limited number of stations serve arriving students.
2. **Seats:** a limited number of seats are available after food service.

Each resource has its own availability tracking and waiting process.

### High-level process

1. A seeded random generator creates student arrival times using the selected arrival pattern.
2. A min-heap tracks when each serving station becomes available.
3. Each attendee is assigned to the earliest available serving station and waits if that station is busy.
4. After service, the attendee enters the seating process.
5. A second min-heap tracks seat availability.
6. Each attendee waits for an available seat, occupies it for the configured dining time and then releases it.
7. Prepared portions limit how many attendees can enter the service process. Remaining attendees are counted as unserved demand.
8. An event sweep calculates exact peak serving-queue length and peak seat occupancy.

### Inputs and default values

| Input | JSON field | Default | Valid values |
|---|---|---:|---|
| Student demand | `students` | 180 | 1–1,000 students |
| Serving stations | `serving_points` | 3 | 1–8 stations |
| Service time per student | `service_seconds` | 45 | 10–180 seconds |
| Available seats | `seats` | 96 | 6–600 seats |
| Dining duration | `dining_minutes` | 15 | 3–60 minutes |
| Arrival window | `arrival_minutes` | 30 | 1–120 minutes |
| Prepared portions | `prepared_portions` | 200 | 0–1,500 portions |
| Arrival pattern | `pattern` | `lunch_rush` | `uniform`, `lunch_rush`, `all_at_once` |
| Random seed | `seed` | 42 | 0–1,000,000 |

Numeric settings require whole numbers. Omitted fields use the defaults. In all-at-once mode, every arrival occurs at minute 0. In uniform mode, arrival times are distributed across the chosen arrival window. In lunch-rush mode, a triangular distribution concentrates arrivals around an earlier peak at 35% of the window.

### How one attendee moves through the model

```mermaid
flowchart TD
    A["Student arrives"] --> B{"Prepared portion available?"}
    B -->|No| C["Count as unserved demand"]
    B -->|Yes| D["Wait for a serving station"]
    D --> E["Receive meal"]
    E --> F["Wait for a seat"]
    F --> G["Dine for configured duration"]
    G --> H["Release seat"]
```

The model first limits service to the earliest arrivals covered by the prepared portions. For each served attendee, it computes five timestamps:

| Timestamp | Calculation |
|---|---|
| Arrival | Sample and sort arrival times using the selected pattern |
| Serving starts | Maximum of arrival time and the earliest station availability |
| Serving finishes | Serving start plus service seconds divided by 60 |
| Seating starts | Maximum of serving finish and the earliest seat availability |
| Dining finishes | Seating start plus the configured dining duration |

Total waiting time is the time before serving starts plus the time between finishing service and getting a seat. Completion time is when the final served student finishes dining. The implementation falls back to the configured arrival window as the timeline endpoint when no students are served.

### How to read the output

| Output | Meaning |
|---|---|
| `served` and `unserved` | Attendees served and attendees left without a prepared portion |
| `avg_wait` | Mean combined queue time among served attendees, in minutes |
| `p95_wait` | Combined wait at the 95th percentile among served attendees |
| `serving_wait` and `seat_wait` | Mean time spent in the serving and seating queues respectively |
| `max_queue` and `max_seat_queue` | Peak simultaneous waiting counts for each queue |
| `peak_seats` | Highest number of occupied seats at one time |
| `completion_minutes` | Time from simulation start until dining finishes |
| `leftover_portions` | Prepared portions left unused in the simulation |
| `bottleneck` | A rule-based label derived from mean serving and seating waits |
| `people` and `timeline` | Per-attendee events and sampled series used for animation and charts |
| `advice` and `assumptions` | Model-generated planning suggestions and the rules behind the results |

An event sweep tracks serving queues, seat queues, and occupied seats over time. It groups simultaneous events before counting peaks. The charts use samples of that event history, so the peak in the summary can differ from the highest displayed chart point.

### Algorithm complexity

Let *n* be the number of arrivals, *m* the number of students served, *s* the number of stations, and *c* the number of seats. Sorting arrivals costs **O(n log n)**. Initializing the two heaps costs **O(s + c)**. Assigning resources to served attendees takes **O(m × (log s + log c))**. Sorting event times for the queue history and sorting waits for the percentile each take **O(m log m)**. The model uses **O(n + m + s + c + t)** space, where *t* is the number of sampled timeline points returned.

---

## What-If Experiments

1. Run the original lunch-rush setup and save it as **Baseline**.
2. Change one input, such as increasing serving stations from 3 to 4.
3. Keep the same seed and leave unrelated inputs fixed.
4. Save the new run with a name that describes the change.
5. Compare average wait, peak queue, and completion time. Include unserved demand when comparing attendance or meal preparation.

### Reproducible example results

These are outputs from the FlowTwin Python model using seed **42**. Each experiment changes the indicated input while using the baseline defaults for the other inputs.

| Scenario | Change from baseline | Served | Unserved | Average wait (min) | Peak serving queue | Completion (min) |
|---|---|---:|---:|---:|---:|---:|
| Baseline | Defaults | 180 | 0 | 11.04 | 82 | 62.30 |
| Extra station | Serving stations = 4 | 180 | 0 | 6.02 | 59 | 51.72 |
| More seating | Seats = 120 | 180 | 0 | 11.04 | 82 | 62.30 |
| Staggered arrivals | Arrival window = 45 minutes | 180 | 0 | 6.62 | 48 | 64.46 |
| Faster service | Service time = 35 seconds | 180 | 0 | 6.60 | 63 | 52.72 |
| Higher demand | Students = 220 | 200 | 20 | 14.48 | 114 | 67.31 |

In this example, a fourth serving station reduces the average wait by **5.02 minutes**. Adding seats produces the same result as the baseline because available seating already covers its demand. A wider arrival window reduces peak crowding while extending the total meal window. At 220 arrivals, the cap of 200 prepared portions leaves 20 modelled attendees unserved.

### Run experiments directly with Python

From the project root, with Python available:

```python
from simulation import run

baseline = run({"seed": 42})["summary"]
extra_station = run({"seed": 42, "serving_points": 4})["summary"]

print("Baseline average wait:", baseline["avg_wait"])
print("Extra station average wait:", extra_station["avg_wait"])
print("Reduction in minutes:", round(baseline["avg_wait"] - extra_station["avg_wait"], 2))
```

---

## Accounts and Permissions

| Action | Access |
|---|---|
| Start a simulation | Anyone with an initialized FlowTwin session |
| Register | Public registration creates a student account |
| View or change a profile | Signed-in account owner |
| Save, edit, export, or delete a scenario | Signed-in scenario owner |
| View meal records or make an attendance choice | Signed-in user, subject to meal availability rules |
| Create or update meal records | Manager |
| Delete a meal | Manager, for eligible planned meals without attendance records |
| Review feedback across users or mark it resolved | Manager |
| Delete a feedback item | Feedback owner |
| Create a manager account | Operator with access to the server CLI and the intended database |

The server derives identity from the current session. It checks role and ownership on protected endpoints, including when users send requests outside the browser interface.

---

## Scenario Management

A saved scenario contains a user-defined name, validated settings, a server-calculated result, an owner, and a creation timestamp. Saving a scenario runs the server model from those settings, which makes the saved report consistent with the selected configuration.

| Task | What to do |
|---|---|
| Save | Run a case, enter a descriptive name, and save it while signed in |
| Find | Search or sort scenarios in the private scenario list |
| Compare | Select up to three scenarios to compare planning metrics |
| Rename or delete | Open the controls on a scenario you own |
| Export | Download the scenario CSV with settings, summary, assumptions, and queue history |

For a demo, names such as **Baseline lunch rush**, **One extra station**, and **Staggered arrivals** make each change easy to identify.

---

## Meal Operations and Food Records

### Manager workflow

1. Create a meal for a date and period. The supported periods are **Breakfast**, **Lunch**, and **Dinner**.
2. Enter the menu, expected attendance, prepared portions, and prepared food weight.
3. Use the planned stage for attendance collection.
4. During service, update observed queue and seat-occupancy counts when staff have observations.
5. Enter actual meals served and the recorded weights of remaining unserved food and plate waste.
6. Close the meal to preserve its operational history.

### Student workflow

A signed-in student can open the meal list and choose attending or skipping for an eligible planned meal. The current choice can be changed while attendance is open. The database keeps one choice per account and meal. The server uses India Standard Time for the date check.

### Units and validation

| Field group | Unit | Examples |
|---|---|---|
| Planned demand and serving totals | People or portions | Expected attendance, prepared portions, actual meals served |
| Staff crowd observations | People | Recorded queue count, occupied seats |
| Food-weight records | Kilograms | Prepared food, leftover unserved food, plate waste |
| Simulated queue output | Minutes and people | Average wait, peak serving queue |

The server validates the meal period and status and prevents actual meals served from exceeding prepared portions. It checks that leftover food plus plate waste does not exceed recorded prepared weight. Meal date and period together identify a unique scheduled meal.

---

## Feedback and Reporting

Students can record comments under **Queue**, **Seating**, **Food quantity**, **Food quality**, or **Other**. The student view is restricted to the student's own entries. A manager can review feedback and mark an item as resolved. The submitting user can delete their own entries.

For reporting, use saved simulation exports to explain how inputs affect predicted results. Use meal records to explain what staff entered for real operations. For example, a simulated 20 spare portions belongs in a planning comparison, while staff-recorded plate waste in kilograms belongs in the operational report.

---

## Technology Stack

| Layer | Technology | Use in FlowTwin |
|---|---|---|
| Browser interface | HTML, CSS, JavaScript ES modules | Navigation, forms, dashboards, charts, and controls |
| 3D rendering | Three.js and OrbitControls | Procedural dining hall, camera navigation, and playback |
| API | Flask | Input validation, JSON responses, sessions, and role-protected operations |
| Simulation | Python, `heapq`, seeded random generator | Arrival modelling, resource scheduling, and event summaries |
| Database access | SQLAlchemy | ORM models, constraints, transactions, and queries |
| Local persistence | SQLite | Development and isolated tests |
| Hosted persistence | Supabase PostgreSQL | Database for the Streamlit deployment |
| Hosting bridge | Streamlit custom component | Connects the deployed browser UI to the existing Flask routes |
| Alternative hosting | Gunicorn, Render, and Neon PostgreSQL | Flask web-service deployment path |
| Verification | Python `unittest`, Node syntax checks, and Postman | Automated application tests and manual API evidence |

FlowTwin's simulation operates through deterministic Python calculations. Running the application requires database and session configuration in production. The simulation requires no external AI model or AI API key.

---

## Application Architecture

```mermaid
flowchart TD
    UI["Browser interface"] --> API["Flask routes and validation"]
    UI --> Scene["Three.js scene and playback"]
    API --> Model["Python discrete-event model"]
    API --> ORM["SQLAlchemy models"]
    ORM --> DB["SQLite or PostgreSQL"]
```

On the local Flask or Render deployment, the site and the API share an origin. On Streamlit, the custom component loads the existing frontend and relays supported operations to Flask through a bridge. Both paths use the same simulation function and application data model. Use the local Flask server for direct `/api/...` requests from Postman.

### Source layout

```text
flowtwin/
  app.py                   Flask routes, models, and management commands
  simulation.py            Arrival generation, queues, and metrics
  tests.py                 Model and API regression tests
  streamlit_app.py         Streamlit entry point and component integration
  streamlit-bridge.js      Browser-side request bridge for Streamlit
  static/
    index.html             Application shell
    app.js                 UI workflows and API calls
    scene.js               Three.js layout and playback
    style.css              Responsive interface styles
    fonts/                 Self-hosted fonts
    vendor/                Browser-ready assets
  scripts/vendor.mjs       Refresh vendored frontend assets
  start.ps1                Windows startup script
  Open FlowTwin.bat        Windows launcher that also opens the studio
  start.sh                 Linux/macOS startup script
  requirements.txt         Python dependencies
  package.json             Frontend asset and syntax-check commands
  render.yaml              Render blueprint
  Dockerfile               Container build
```

### REST API reference

All public POST, PATCH, and DELETE API requests use `X-CSRF-Token` from the active application session. For Postman, get the token through `GET /api/session` and retain the cookie for the same host. Requests that send JSON use `Content-Type: application/json`.

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Confirm the backend can query its database |
| GET | `/api/session` | Initialize the session and return the CSRF token and model defaults |
| POST | `/api/register` | Register a student account |
| POST | `/api/login` | Sign in and start an authenticated session |
| POST | `/api/logout` | End the current session |
| PATCH | `/api/profile` | Update the signed-in user's profile |
| POST | `/api/password` | Change the password after validating the current one |
| POST | `/api/simulate` | Run a simulation with the supplied settings |
| GET / POST | `/api/scenarios` | List owned scenarios or save a new one |
| PATCH / DELETE | `/api/scenarios/{id}` | Update or delete an owned scenario |
| GET | `/api/scenarios/{id}/export` | Download an owned scenario as CSV |
| GET / POST | `/api/meals` | View meal records or create a meal as manager |
| PATCH / DELETE | `/api/meals/{id}` | Update or delete eligible meals as manager |
| POST | `/api/meals/{id}/attendance` | Set the current user's attendance choice |
| GET / POST | `/api/feedback` | Read permitted feedback or submit a new item |
| PATCH / DELETE | `/api/feedback/{id}` | Resolve an item as manager or delete it as owner |

---

## Database Design

| Table | Key or constraint | Main purpose |
|---|---|---|
| `users` | `id` primary key, unique `email` | Account details, role, and password hash |
| `scenarios` | `id` primary key, `user_id` foreign key | Owner, saved settings, simulation result, and timestamp |
| `meals` | `id` primary key, unique `(day, period)` | Meal plans, observed queues and occupancy, portions, and food weights |
| `attendance` | `id` primary key, unique `(user_id, meal_id)` | One attending or skipping choice per user and meal |
| `feedback` | `id` primary key, `user_id` foreign key | Category, message, resolution flag, and timestamp |
| `rate_limits` | `key` primary key | Request counter and reset timestamp |

```mermaid
erDiagram
    USERS ||--o{ SCENARIOS : owns
    USERS ||--o{ FEEDBACK : submits
    USERS ||--o{ ATTENDANCE : records
    MEALS ||--o{ ATTENDANCE : receives
```

The local initializer creates missing tables. Use versioned migrations for changes to an existing deployed schema. For assignment evidence, capture the schema from the project's actual Supabase dashboard and exclude connection credentials, tokens, and user records.

---

## Prerequisites

- Python 3.12 or later for local development.
- A browser with WebGL support for the Three.js studio.
- Node.js and npm if refreshing frontend vendor files or running the JavaScript syntax check.
- Postman desktop app or Postman web with Desktop Agent for the localhost API walkthrough.
- A PostgreSQL database and server-side deployment secrets for production hosting.

---

## Run Locally on Windows

### Launcher

Double-click **Open FlowTwin.bat** in the project folder. It starts FlowTwin or reuses an existing healthy FlowTwin process, then opens the studio.

### PowerShell

```powershell
git clone https://github.com/ram2920sai-hash/flowtwin.git
Set-Location flowtwin
.\start.ps1
```

Open **http://127.0.0.1:5055** and keep the server process running. To start it manually:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install Flask==3.1.3 SQLAlchemy==2.0.45
.\.venv\Scripts\python.exe -m flask --app app init-db
.\.venv\Scripts\python.exe app.py
```

---

## Run Locally on Linux or macOS

```bash
git clone https://github.com/ram2920sai-hash/flowtwin.git
cd flowtwin
sh start.sh
```

The server binds to localhost. Check its database connection with:

```bash
curl http://127.0.0.1:5055/api/health
```

To refresh the vendored browser assets or check JavaScript syntax:

```bash
npm ci
npm run vendor
npm run check
```

---

## Create the First Manager Account

Public registration creates a student account. To create a manager, run the management command from the project root in a terminal configured for the intended database.

```powershell
.\.venv\Scripts\python.exe -m flask --app app create-manager
```

On Linux or macOS:

```bash
.venv/bin/python -m flask --app app create-manager
```

Enter the requested name, email, and a password of at least 10 characters. The password prompt hides input. Use a fresh manager email address because this command does not change the role of a registered student account.

---

## Run Tests

### Automated checks

```powershell
.\.venv\Scripts\python.exe -m unittest tests -v
npm run check
```

The model suite verifies known queue results, repeatability, capacity constraints, food accounting, and invalid input. The API suite covers authentication, role checks, private scenarios, meal and attendance operations, feedback, data persistence, and validation. These automated tests use SQLite test databases. This documentation update was checked against a local run of **13 passing Python tests**.

### Postman API test evidence

The FlowTwin Postman collection was run against the local Flask backend, using **4 requests and 9 passing assertions**.

| Request | HTTP result | Assertions |
|---|---|---|
| `GET /api/health` | `200 OK` | Health response and database status |
| `GET /api/session` | `200 OK` | Session response and CSRF token available |
| `POST /api/simulate` with valid inputs | `200 OK` | 180 served, 0 unserved, average wait of 11.04 minutes |
| `POST /api/simulate` with `students: 0` | `400 Bad Request` | Invalid input is rejected with a useful error |

### Repeat the Postman simulation

1. Start the local backend and open Postman.
2. Send `GET http://127.0.0.1:5055/api/session` and copy the `csrf` value from the response.
3. Open `POST http://127.0.0.1:5055/api/simulate`. Keep the session cookie in Postman for `127.0.0.1`.
4. Set `X-CSRF-Token` and choose **Body → raw → JSON**.
5. Send the JSON below. Inspect `summary` or apply the response filter `$.summary`.

```json
{
  "students": 180,
  "serving_points": 3,
  "seats": 96,
  "prepared_portions": 200,
  "seed": 42
}
```

Selected fields from the actual test response:

```json
{
  "summary": {
    "avg_wait": 11.04,
    "max_queue": 82,
    "bottleneck": "Serving capacity",
    "served": 180,
    "unserved": 0
  }
}
```

For the validation case, set the body to `{"students": 0}`. A valid session should receive **400 Bad Request** with `Students must be a whole number from 1 to 1000.`

---

## Simulation Assumptions and Limitations

| Assumption | Practical effect |
|---|---|
| Service and dining times are fixed inputs | Individual variation in meal selection or dining duration is outside the model |
| One portion is allocated per served attendee | Refills and second servings are outside the current counting model |
| All serving stations use the same service duration | Differences between menus and individual counters require a richer model |
| Seats are interchangeable | Group seating, furniture layout constraints, and seat preferences are outside the queue calculation |
| Walking and handwash queues are omitted | The wash area is visible in 3D while its waiting time has no effect on simulation output |
| Arrival patterns are configurable | Outputs depend on the distribution selected for the experiment |
| Operational observations are entered by staff | Recorded crowd data updates through the application workflow rather than from sensors |

---

## Known-Model Validation Example

Use **20 arrivals at minute zero**, **120 seconds per serving**, **24 seats**, **20 portions**, and a dining time of **3 minutes**.

| Serving stations | Batch size | Start times in minutes | Average wait | Last attendee finishes |
|---|---:|---|---:|---:|
| 2 | 2 students | 0, 2, 4, 6, 8, 10, 12, 14, 16, 18 | 9 minutes | 23 minutes |
| 4 | 4 students | 0, 2, 4, 6, 8 | 4 minutes | 13 minutes |

With two stations, the last batch starts at minute 18, finishes receiving food at minute 20, and finishes dining at minute 23. With four stations, the final batch starts at minute 8 and finishes dining at minute 13. Since 24 seats exceed the 20 students, there is no seating delay in either case.

---

## Online Deployment: Render and Neon

The repository includes `render.yaml` for a Flask deployment. Create a Neon PostgreSQL database, connect the repository to Render, supply the database URL as a service secret, and preserve the TLS settings in the connection string.

| Setting | Value |
|---|---|
| Runtime | Python |
| Build command | `pip install -r requirements.txt` |
| Health check | `/api/health` |
| Environment | `APP_ENV=production` |
| Database | `DATABASE_URL` set to the Neon PostgreSQL connection string |
| Session signing | `SECRET_KEY` supplied through Render configuration |

Startup command from the repository blueprint:

```bash
python -m flask --app app init-db && gunicorn app:app --bind 0.0.0.0:$PORT --workers 2 --timeout 60
```

After deployment, verify health, student registration, simulation, and scenario persistence across an application restart. The live demo linked above uses Streamlit and Supabase.

---

## Alternative Deployment: Streamlit Cloud and Supabase

1. Create or select the Supabase project that will hold FlowTwin's PostgreSQL tables.
2. In the Supabase connection dialog, copy the PostgreSQL session pooler connection string and fill in the database password. Preserve SSL and percent-encode reserved characters in the password.
3. In Streamlit Community Cloud, select the GitHub repository and `streamlit_app.py` as the entry point.
4. Add production environment values through Streamlit app secrets. Replace the example values below with the deployment's private values.
5. Deploy and try the 3D studio, simulation, and database-backed workflows from the hosted application.

```toml
APP_ENV = "production"
DATABASE_URL = "postgresql://USER:PASSWORD@POOLER_HOST:5432/postgres?sslmode=require"
SECRET_KEY = "REPLACE_WITH_A_RANDOM_SECRET_AT_LEAST_32_CHARACTERS_LONG"
```

The example uses placeholders. Streamlit's deployment dashboard is where these secrets are managed, while Supabase provides the database connection details. [Streamlit secrets guide](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/secrets-management) · [Supabase database connection guide](https://supabase.com/docs/guides/database/connecting-to-postgres)

---

## Environment and Production Configuration

| Variable | Local use | Production use |
|---|---|---|
| `APP_ENV` | Development or unset | `production` |
| `DATABASE_URL` | Optional, defaults to the project's SQLite database | Required PostgreSQL database URL |
| `SECRET_KEY` | Optional, local instance key is created when needed | Required, at least 32 characters |
| `PORT` | Defaults to `5055` for the direct local server | Assigned by host where applicable |

Generate a session key locally when preparing your deployment settings:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Keep secret values, environment files, database files, and local virtual environments out of the source repository. The Render blueprint supplies an alternative host configuration. The bundled Dockerfile provides a container option for environments that terminate HTTPS in front of the app.

### Troubleshooting

| Symptom | Check |
|---|---|
| Postman cannot reach `127.0.0.1:5055` | Start the local Flask server, confirm the exact port, and select Desktop Agent when using Postman web |
| `403` when sending a mutation | Request `/api/session` again, then use the matching cookie and `X-CSRF-Token` on the same hostname |
| `401` on a protected request | Sign in and retain the authenticated session cookie |
| Manager action is unavailable | Use a manager account created through the server CLI |
| `400` on simulation | Check numeric ranges, accepted arrival patterns, and JSON formatting |
| Streamlit reports a startup error | Verify production database configuration and the app's session secret |
| 3D view fails to render | Check WebGL support, reload the studio, and confirm the browser can load the bundled assets |

---

## Security and Privacy

- Passwords are stored as salted Werkzeug password hashes.
- The application uses HttpOnly and SameSite session cookies, with secure cookies enabled in the production Flask configuration.
- CSRF checks run on API mutations. Authentication and ownership checks protect private records.
- Database access goes through SQLAlchemy. Input validation, payload limits, security headers, and database-backed counters provide additional application safeguards.
- Deployed database credentials and the signing key belong in host-side secrets.
- A full campus rollout would need institutional account verification, backup and restore procedures, audit and retention controls, and password recovery.

---

## Suggested Mentor or Project Demonstration

| Step | Show | Explain |
|---|---|---|
| 1 | Interactive 3D mess layout | Current scene uses procedural geometry based on the campus reference material |
| 2 | Lunch-rush baseline | Introduce serving stations, seats, arrival patterns, and prepared portions |
| 3 | Add one serving point | Compare the baseline and improved average wait using the same seed |
| 4 | Save scenarios and export a CSV | Explain how another person can reproduce a scenario |
| 5 | View student and manager workflows | Show the difference between attendance choices and staff-entered observations |
| 6 | Postman results and schema | Show valid and invalid API responses and the tables behind persistent records |

A concise presentation summary:

> FlowTwin is a 3D campus-mess planning tool with a repeatable Python simulation. It helps compare how stations, seating, arrivals, and food preparation affect queues. Students can indicate whether they plan to attend a meal, and managers can maintain meal plans and record operational observations.

---

## Future Improvements

| Area | Possible improvement |
|---|---|
| Layout | Measure the dining hall, record furniture positions, and calibrate the layout |
| Model accuracy | Calibrate arrival and service-time distributions using approved observations |
| Operations | Add optional station-specific service speeds and variable dining times |
| Planning | Compare multiple visitor-arrival seeds and report variation across runs |
| Accessibility | Improve keyboard alternatives for interactive 3D controls |
| Accounts | Add institutional identity verification and account recovery |
| Data management | Add versioned schema migrations, audit logs, and backup procedures |

---

## Project Status and Important Notes

FlowTwin includes a procedural WebGL studio, Python simulation, authentication, private scenario management, meal operations, attendance, feedback, and reporting. The hosted demo uses Streamlit and Supabase. The Postman evidence in this documentation comes from the local Flask API. The experimental tables show model estimates, and staff-entered records remain the source for observed operational figures.

---

## Official Documentation

- [Flask documentation](https://flask.palletsprojects.com/)
- [SQLAlchemy documentation](https://docs.sqlalchemy.org/)
- [Three.js documentation](https://threejs.org/docs/)
- [Streamlit Community Cloud secrets management](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/secrets-management)
- [Supabase PostgreSQL connection guide](https://supabase.com/docs/guides/database/connecting-to-postgres)
- [Render Flask deployment guide](https://render.com/docs/deploy-flask)
- [Neon connection guide](https://neon.com/docs/connect/connect-from-any-app)
- [Postman documentation](https://learning.postman.com/docs/)

