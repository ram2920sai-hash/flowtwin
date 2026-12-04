# FlowTwin — Campus Mess Planning & Simulation

> **FlowTwin** is a campus mess planning and simulation platform. It helps students and mess managers explore how arrival patterns, serving capacity, available seating and prepared food portions can affect queues and dining operations.
>
> The project combines a procedural 3D dining-hall scene, a seeded Python discrete-event simulation, user accounts, saved scenarios, meal operations and reporting. Simulated results and staff-observed operational records are kept separate so that estimates are not presented as real measurements.

---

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
9. Charts sample the event history for display, while the underlying metrics use all modelled attendees.

### Arrival patterns

- **Uniformly spread:** arrivals are distributed across the configured arrival period.
- **Triangular lunch rush:** arrivals are concentrated around a busier part of the period.
- **All at once:** all attendees arrive together. This mode is useful for a simple validation example.

### Queue behaviour

Both waiting lines follow FIFO order: first in, first out. The serving queue and seating queue are modelled separately, allowing the application to show whether food service or seating is the stronger constraint under the selected assumptions.

### Simulation outputs

The model can report queue and resource metrics such as:

- Average serving wait.
- Time at which the final diner completes the modelled process.
- Peak serving-queue length.
- Peak seat occupancy.
- Unserved demand when prepared portions are insufficient.
- Queue history used by the charts and playback.

The exact values depend on the selected inputs and random seed. Use the same seed and assumptions when comparing runs that are intended to be reproducible.

---

## What-If Experiments

The what-if controls let users test one or more changes against a baseline scenario.

| Experiment | Question it helps explore |
|---|---|
| Add a serving station | Does more serving capacity reduce the food-service queue? |
| Add more seats | Does extra seating reduce the wait to sit down? |
| Stagger arrivals | Does spreading arrivals reduce the rush-period queue? |
| Increase service speed | How does a shorter service time affect waiting? |
| Increase attendance | What happens when more students arrive? |

A useful experiment changes one main input at a time. This makes it easier to explain which change caused a difference in the results. More complex experiments can change several inputs, but the assumptions should be recorded clearly.

The application can save and compare up to three scenarios. The CSV export includes the scenario assumptions and queue series so that results can be reviewed outside the application.

---

## Accounts and Permissions

FlowTwin has two application roles:

| Role | Main responsibilities |
|---|---|
| Student | Use the simulation, manage personal scenarios, view meal information, submit attendance choices and manage owned feedback |
| Manager | Manage meal plans, enter operational records, review feedback and access manager workflows |

Role checks are enforced by the API, not only by hiding or showing frontend controls. Public registration creates student accounts and cannot grant manager privileges.

A manager account is created through a command-line operation. The command prompts for the account details and does not put the password in source code or display it as a command-line argument.

The current application is intended for one campus workspace. University email verification or an enrollment allowlist is not currently implemented.

---

## Scenario Management

A signed-in user can work with their own saved scenarios.

Available actions include:

- Save a simulation configuration and its server-calculated results.
- View the list of saved scenarios.
- Search and sort the list.
- Rename a saved scenario.
- Delete an owned scenario.
- Compare up to three scenarios.
- Download a CSV containing assumptions and queue-series data.

Scenario ownership is checked by the API. A user should not be able to read, update or delete another user's private scenario by changing a browser-side identifier.

---

## Meal Operations and Food Records

FlowTwin provides a separate operational workflow for managers and students.

### Manager workflow

Managers can create meal plans and enter operational information. Staff-observed crowd counts and food weights are recorded as operational data rather than generated by the simulation.

### Student workflow

Students can view meal information and select whether they plan to attend or skip a meal. Attendance choices are associated with the relevant student and meal.

### Food accounting

The application keeps these quantities separate:

| Record | Meaning |
|---|---|
| Prepared food | Food prepared for the meal, recorded using the application's supported quantity fields |
| Unserved food | Food remaining unserved, recorded separately |
| Plate waste | Food waste recorded from plates, using a weight such as kilograms |

Actual food and waste weights are recorded in kilograms. They are not silently converted into portions. Likewise, spare portions in the simulation are not measured food waste.

### Refresh behaviour

The meal page refreshes staff-entered data every 30 seconds so that users can see updated operational information without manually reloading the page.

---

## Feedback and Reporting

Students can submit private feedback about the dining experience. Managers can review feedback and update its resolution status. Students retain the ability to delete feedback they own.

Operational information can be exported for review. Exports should be interpreted according to the type of record they contain: model output, attendance choice, observed crowd count or measured food weight.

Keeping these categories separate improves the reliability of project demonstrations and prevents estimated values from being reported as actual observations.

---

## Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| Frontend | HTML, CSS and JavaScript ES modules | Responsive user interface without a required frontend build step for normal local use |
| 3D rendering | Three.js and OrbitControls | Procedural scene, camera controls, selectable zones and simulation playback geometry |
| Backend API | Python Flask | Application routes, authentication and server-side business logic |
| ORM | SQLAlchemy | Database models and database access |
| Local database | SQLite | Simple local development and testing |
| Production database | PostgreSQL | Persistent production data storage |
| Simulation | Python heap-based discrete-event model | Deterministic and auditable queue calculations without an external AI API |
| Fonts | Self-hosted Manrope and Inter | Consistent typography without external browser font requests |

Static vendor assets and fonts are stored under `static/vendor` and `static/fonts`. Node.js is needed only when refreshing those vendored assets; it is not required for the normal delivered frontend to run.

To refresh/check the frontend vendor assets, use:

```sh
npm ci
npm run vendor
npm run check
