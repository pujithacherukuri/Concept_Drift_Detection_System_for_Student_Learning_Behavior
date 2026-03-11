# DriftLens — Learning Intelligence Platform

## Overview
DriftLens detects learning drift (guessing vs genuine engagement) in students via a 3-model ensemble of behavioural signals captured during quiz sessions — no exam required.

---

## Quick Start

### Requirements
- Python 3.9+
- No external packages needed (pure stdlib backend)

### Run

```bash
python3 backend.py
```

Then open `index.html` in your browser (double-click or `open index.html`).

---

## Login Credentials

### Instructors (10-digit ID starting with INS)
| User ID      | Password     | Name               |
|--------------|--------------|--------------------|
| INS0000001   | Priya@2025   | Dr. Priya Sharma   |
| INS0000002   | Arjun@2025   | Prof. Arjun Mehta  |

### Students (10-digit ID starting with STU)
| User ID      | Password     | Name             |
|--------------|--------------|------------------|
| STU0000001   | Aanya@2025   | Aanya Kapoor     |
| STU0000002   | Rohan@2025   | Rohan Verma      |
| STU0000003   | Sneha@2025   | Sneha Pillai     |
| STU0000004   | Dev@2025     | Dev Bhatia       |
| STU0000005   | Kavya@2025   | Kavya Nair       |
| STU0000006   | Aryan@2025   | Aryan Singh      |
| STU0000007   | Meera@2025   | Meera Iyer       |
| STU0000008   | Ishaan@2025  | Ishaan Dubey     |
| STU0000009   | Tanvi@2025   | Tanvi Rao        |
| STU0000010   | Karan@2025   | Karan Malhotra   |
| STU0000011   | Pooja@2025   | Pooja Gupta      |
| STU0000012   | Nikhil@2025  | Nikhil Saxena    |

---

## Quiz Domains (10 tests × 20 questions each)

| ID    | Domain                  | Duration |
|-------|-------------------------|----------|
| QZ001 | Data Structures         | 30 min   |
| QZ002 | Algorithms & Complexity | 35 min   |
| QZ003 | Object-Oriented Prog.   | 25 min   |
| QZ004 | DBMS                    | 30 min   |
| QZ005 | Operating Systems       | 30 min   |
| QZ006 | Computer Networks       | 30 min   |
| QZ007 | Machine Learning        | 35 min   |
| QZ008 | Web Technologies        | 25 min   |
| QZ009 | Cybersecurity           | 30 min   |
| QZ010 | Software Engineering    | 25 min   |

---

## Architecture

```
backend.py          — Pure Python stdlib HTTP server (no FastAPI/Flask needed)
index.html          — React 18 SPA (CDN, no build step)
driftlens.db        — SQLite database (auto-created on first run)
```

### API Endpoints
| Method | Path                          | Description                    |
|--------|-------------------------------|--------------------------------|
| POST   | /auth/login                   | Authenticate user              |
| POST   | /auth/register                | Create new account             |
| GET    | /quizzes/assigned             | Student's assigned quizzes     |
| GET    | /quizzes/{id}/questions       | Questions for a quiz           |
| GET    | /drift/{student_id}           | Latest drift score for student |
| GET    | /drift/class/all              | All students' drift scores     |
| GET    | /history/{student_id}         | Drift score history            |
| GET    | /alerts/{instructor_id}       | All alerts for instructor      |
| GET    | /students                     | Instructor's student list      |
| POST   | /interactions/log             | Log quiz interaction           |
| POST   | /quiz/complete                | Record quiz completion         |

### Drift Engine
```
Ensemble Score = 0.35 × RandomForest + 0.35 × IsolationForest + 0.30 × ADWIN

Thresholds:
  0.00 – 0.39 → Stable (green)
  0.40 – 0.69 → Early Warning (amber)
  0.70 – 1.00 → Significant Drift (red) → Alert triggered
```

### Behavioural Features Tracked
- Response time per question
- Retry count
- Answer correctness
- Accuracy drop (rolling window)
- Answer entropy (randomness measure)
- Time ratio vs baseline

---

## ID Format Rules
- **Instructor ID**: starts with `INS`, exactly 10 characters (e.g. `INS0000001`)
- **Student ID**: starts with `STU`, exactly 10 characters (e.g. `STU0000001`)

---

## Notes
- Database auto-seeds with all users, quizzes, assignments, and demo drift history on first run
- Frontend falls back to empty state gracefully if backend is unreachable
- All quiz question answers are hidden from students on the API (`correct` field stripped)
- Drift scores recomputed after every quiz interaction submission
