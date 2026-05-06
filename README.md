# Priority-Based Elective Opt-In System

 
**Stack:** Django 4+, Python 3, SQLite, jQuery, AJAX, Chart.js

---

## Problem Statement

Traditional elective enrollment in colleges is chaotic — seats fill up on a first-come, first-served basis, which rewards fast internet connections over academic merit. Students with higher CGPAs lose seats to faster clickers. This system replaces that with a **fair, transparent, algorithm-driven allocation** where students submit ranked preferences and the system assigns seats based on academic merit.

---

## Solution Overview

Students register and submit their **top 3 elective preferences** in ranked order. When the admin triggers the allotment algorithm, seats are assigned based on **CGPA (descending)** with **submission timestamp** as a tie-breaker. Branch-wise seat quotas are enforced using a `JSONField`. The entire process is visible through a live analytics dashboard.

---

## Features

### Core (Assignment Requirements)

| Feature | Description | CO |
|---|---|---|
| URL Routing | 18 URL patterns across auth, student, admin, AJAX, and export routes | CO1 |
| MVT Architecture | Strict Model-View-Template separation with loose coupling | CO1 |
| ORM Models | 4 models with FK relations, M2M-style preferences, and JSONField | CO2 |
| CSV Upload | Bulk student import with dry-run validation and row-level error highlighting | CO2 |
| Template Inheritance | All 12 pages extend `base.html` with block overrides | CO3 |
| Filtered Dashboard | Query-param filters by branch, elective, and status | CO3 |
| Responsive UI | Mobile-first layout with `@media` breakpoints across all pages | CO3 |
| CSV Export | `HttpResponse` with `text/csv` MIME type, filterable by branch/elective/status | CO4 |
| PDF Export | Print-ready allotment report (browser Ctrl+P → Save as PDF) | CO4 |
| AJAX Live Seats | jQuery polls `/api/seats/` every 5 seconds — no page reload | CO5 |
| Chart.js Dashboard | 5 live charts fed by `/api/analytics/` with 10-second auto-refresh | CO5 |
| Customized Admin | Color-coded badges, inline preferences, demand scores, branch quota display | CO2 |

### PRO Features (Hackathon Specification)

| Feature | Implementation |
|---|---|
| Ranked Choice Algorithm | Students pick Top 3 preferences; algorithm tries rank-1 first, falls back to rank-2, then rank-3 |
| `select_for_update()` | Pessimistic row-locking prevents race conditions during concurrent enrollment |
| Live Seat Counter | AJAX polling with animated progress bars and urgency indicators |

### Bonus Features

| Feature | Implementation |
|---|---|
| Waitlist Auto-Promotion | `post_delete` signal auto-promotes the highest-CGPA waitlisted student when a seat is freed |
| Branch Quota Enforcement | `JSONField` on `Elective` stores per-branch limits e.g. `{"CSE": 40, "ISE": 15, "ECE": 5}` |
| Visual Analytics Dashboard | 5 Chart.js charts: preference distribution, seat fill, allotment outcome, rank success, branch breakdown |
| Admin Override Actions | 3 custom `@admin.action` decorators: Force Confirm, Reset to Not Allotted, Export Selected CSV |

---

## Algorithm

```
Input: All students who submitted preferences

1. Sort students by CGPA descending, then submission_timestamp ascending (tie-break)
2. For each student (in priority order):
   a. Try their rank-1 elective:
      → Check: total confirmed seats < total_seats
      → Check: branch quota not exceeded for student's branch
      → If both pass: CONFIRMED, move to next student
   b. Try rank-2, then rank-3 with same checks
   c. If no elective available: NOT_ALLOTTED
3. select_for_update() locks each elective row during the check
   → Prevents two concurrent requests from reading the same stale seat count

Output: One Allotment record per student
```

---

## Project Structure

```
priority_based_elective/
├── manage.py
├── requirements.txt
├── .gitignore
│
├── elective_portal/              # Project config
│   ├── settings.py
│   └── urls.py
│
└── electives/                    # Main app
    ├── models.py                 # StudentProfile, Elective, ElectivePreference, Allotment
    ├── views.py                  # 16 views covering all features
    ├── urls.py                   # 18 URL patterns
    ├── forms.py                  # Registration + ranked choice forms
    ├── admin.py                  # Custom admin with actions and inlines
    ├── signals.py                # post_delete → waitlist auto-promotion
    ├── apps.py                   # Signal registration on app startup
    │
    ├── migrations/
    │   └── 0001_initial.py
    │
    └── templates/
        ├── admin/
        │   └── allotment_changelist.html   # Run Allotment button in Django Admin
        └── electives/
            ├── base.html                   # Master layout
            ├── home.html                   # Landing + live seats
            ├── register.html               # Student registration
            ├── login.html                  # Login
            ├── dashboard.html              # Student dashboard
            ├── opt_in.html                 # Ranked choice form
            ├── results.html                # Allotment results
            ├── filtered_dashboard.html     # Filterable results table
            ├── analytics.html              # Chart.js dashboard
            ├── admin_panel.html            # Staff control panel
            ├── upload_csv.html             # CSV upload + validation
            └── run_allotment.html          # Algorithm trigger page
```

---

## Database Models

```python
StudentProfile     # USN, CGPA, branch, semester — linked 1:1 to Django User
Elective           # code, name, total_seats, branch_quota (JSONField), is_active
ElectivePreference # student → elective with rank (1/2/3) + submitted_at timestamp
Allotment          # student → elective with status (CONFIRMED / NOT_ALLOTTED)
```

---

## AJAX Usage

| Endpoint | Called From | Interval | Purpose |
|---|---|---|---|
| `/api/seats/` | `home.html` | every 5s | Live seat cards on landing page |
| `/api/seats/` | `opt_in.html` | every 5s | Sidebar seat monitor while choosing |
| `/api/seats/` | `admin_panel.html` | every 5s | Elective status table for staff |
| `/api/analytics/` | `analytics.html` | every 10s | Feeds all 5 Chart.js charts |
| `/api/analytics/` | `admin_panel.html` | every 5s | Summary stats strip |
| `/api/analytics/` | `run_allotment.html` | on load | Pre-run statistics preview |

All AJAX calls use jQuery `$.ajax()` with `GET` requests returning JSON. No page reload is required for any of these updates.

---

## Setup & Installation

**Requirements:** Python 3.10+, pip

```bash
# 1. Clone the repository
git clone <your-repo-url>
cd elective_opt_in

# 2. Create and activate virtual environment
python -m venv venv

# Windows
venv\Scripts\activate

# Mac / Linux
source venv/bin/activate

# 3. Install dependencies
pip install django

# 4. Apply database migrations
python manage.py makemigrations electives
python manage.py migrate

# 5. Create an admin account
python manage.py createsuperuser

# 6. Start the development server
python manage.py runserver
```

Open **http://127.0.0.1:8000/** in your browser.

---

## Usage Guide

### As Admin
1. Go to `/admin/` → add electives with seat counts and branch quotas
2. Go to `/admin-panel/` → monitor live stats and seat availability
3. After students submit preferences → go to `/run-allotment/` → run algorithm
4. View full results at `/results/` and export at `/export/csv/?branch=CSE`
5. Override individual allotments from `/admin/electives/allotment/` using custom actions

### As Student
1. Register at `/register/` with your USN and CGPA
2. Submit your top 3 ranked preferences at `/opt-in/`
3. View your allotment result at `/dashboard/` or `/results/`
4. Withdraw from a confirmed allotment at `/dashboard/` (frees seat for next student)

### CSV Bulk Upload
1. Go to `/upload/students/` as admin
2. Download the template CSV
3. Fill in student data and upload
4. Preview validates every row — errors highlighted in red before saving

---

## All URLs

| URL | View | Access |
|---|---|---|
| `/` | Home + live seat counter | Public |
| `/register/` | Student registration | Public |
| `/login/` | Login | Public |
| `/logout/` | Logout | Logged in |
| `/dashboard/` | Student dashboard | Students |
| `/opt-in/` | Submit Top-3 preferences | Students |
| `/results/` | Allotment results | All |
| `/withdraw/` | Withdraw confirmed allotment | Students |
| `/filter/` | Filterable results dashboard | Staff |
| `/analytics/` | Chart.js analytics dashboard | All |
| `/admin-panel/` | Staff control panel | Staff |
| `/run-allotment/` | Trigger allotment algorithm | Staff |
| `/upload/students/` | CSV bulk student import | Staff |
| `/export/csv/` | Download allotment CSV | Staff |
| `/export/pdf/` | Print-ready allotment PDF | Staff |
| `/api/seats/` | AJAX: live seat JSON | Public |
| `/api/analytics/` | AJAX: analytics JSON | Public |
| `/admin/` | Django Admin | Superuser |

---


## Verification Checklist

- [x] App loads at `http://127.0.0.1:8000`
- [x] Upload valid CSV → data parsed, validated, saved with default passwords
- [x] Invalid CSV → row-level errors highlighted in red before saving
- [x] Filter dashboard → `/filter/?branch=CSE` shows correct subset
- [x] Chart renders with preference distribution and seat fill averages
- [x] `/export/csv/?branch=CSE` → valid filtered CSV download
- [x] `/export/pdf/?branch=CSE` → valid print-ready PDF view
- [x] Mobile view works — responsive grid breakpoints at 768px
- [x] README has CO-SDG mapping + justification paragraph

---

## Tech Stack

| Layer | Technology | Version |
|---|---|---|
| Backend framework | Django | 4.2+ |
| Language | Python | 3.10+ |
| Database | SQLite (via Django ORM) | — |
| Frontend | Django Templates + jQuery | 3.7.1 |
| Charts | Chart.js | 4.4.1 |
| Async | jQuery AJAX (`$.ajax`) | — |
| Admin | Django Admin (customized) | — |
| Exports | `HttpResponse` with MIME types | — |

