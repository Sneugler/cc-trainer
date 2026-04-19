# CC Trainer — ISC2 CC Practice Simulator

> **Practice trainer only. NOT an official ISC2 product.**
> All questions are original and CC-outline-aligned. These are NOT real ISC2 exam questions.

**Current question bank: 800 questions** across all 5 CC domains.
Import `cc_questions_800.json` via Settings → Import Questions to load the full bank.

---

## Quick Start

```bash
# 1. Install Python 3.10+
# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the app
python main.py
```

The app auto-creates the SQLite database and seeds 80 starter questions on first launch.
To load the full 800-question bank, go to **Settings → Import Questions (JSON)** and select `cc_questions_800.json`.

---

## Features

| Mode | Description |
|---|---|
| 🎯 CAT-Style Practice | Variable 100–125 questions · Adaptive difficulty · No backtracking |
| 💪 Overtraining Mode | Fixed 140 questions · Full domain coverage · Endurance training |
| ⚡ Quick Practice | 50 questions · Mixed domains · Immediate feedback |
| 🔥 Weak Areas Focus | Targets your lowest-mastery concepts via spaced repetition |
| 📚 Domain Drill | Pick a domain + subtopic + difficulty for targeted practice |

---

## Project Structure

```
cc_trainer/
├── main.py                  # Entry point — auto-installs deps, launches app
├── requirements.txt
├── db/
│   └── database.py          # SQLite layer — all CRUD + analytics queries
├── core/
│   ├── question_selector.py # Domain-weighted, spaced-repetition selection
│   └── cat_engine.py        # CAT approximation engine
├── gui/
│   ├── main_window.py       # Sidebar + screen switcher
│   ├── dashboard.py         # Home — readiness, domain mastery, recent sessions
│   ├── session_picker.py    # Mode selection cards
│   ├── quiz_screen.py       # Core exam screen with timer + confidence tracking
│   ├── report_screen.py     # Post-session report + missed questions
│   ├── analytics_screen.py  # Score trend charts + domain stats
│   ├── drill_screen.py      # Domain drill setup
│   └── settings_screen.py  # Import, reset, and course notes analyzer
└── data/
    ├── seed_questions.py    # 80 original CC-style questions (built-in seed)
    └── cc_questions_800.json # Full 800-question bank (import via Settings)
```

---

## Question Bank Schema

Each question has:

| Field | Description |
|---|---|
| `id` | Unique string ID (e.g. SP001, NS007) |
| `domain` | One of the 5 CC domains |
| `subtopic` | Specific subtopic within the domain |
| `difficulty` | 1=Easy, 2=Medium, 3=Hard |
| `question_text` | The question |
| `choice_a/b/c/d` | Four answer options |
| `correct_answer` | A, B, C, or D |
| `explanation` | Detailed explanation of why the answer is correct |
| `tags` | JSON array of concept tags |
| `is_scenario` | 1 if scenario-based, 0 if direct concept |
| `mastery_score` | 0.0–1.0, updated after each answer |
| `times_correct/wrong` | Running tally |
| `last_seen` | ISO timestamp of last attempt |

---

## Domain Coverage

| Domain | CC Weight | Questions |
|---|---|---|
| Security Principles | 26% | 201 |
| Network Security | 24% | 193 |
| Access Controls | 22% | 176 |
| Security Operations | 18% | 150 |
| BC/DR/IR | 10% | 80 |
| **Total** | | **800** |

At 140 questions per overtraining session, the full bank gives you ~5 complete unique runs before any repeats.

---

## How the CAT Approximation Works

The real ISC2 CC exam uses a proprietary CAT (Computerized Adaptive Testing) algorithm.
This app approximates that behavior for practice purposes:

1. **Start**: Medium difficulty (level 2), domain-weighted question pool
2. **Adapt**: After every 3+ questions, evaluates rolling accuracy
   - ≥80% correct → increase difficulty
   - ≤40% correct → decrease difficulty
3. **Length**: Minimum 100 questions. May continue up to 125.
4. **Early stop**: If clearly passing (>80% after 105 questions) or failing (<38%), stops early
5. **No backtrack**: Answers are locked immediately — no revisiting
6. **Report**: Shows score, domain breakdown, missed questions, explanations

This is NOT the real algorithm. It is an honest approximation for training purposes.

---

## Adding More Questions

**Option A — Load the full bank (recommended):**
Go to Settings → Import Questions (JSON) and select `cc_questions_800.json`.
This loads all 800 questions without touching the seed bank.

**Option B — Edit seed_questions.py:**
Add entries to the `QUESTIONS` list, then delete `data/cc_trainer.db` and relaunch.

**Option C — Custom import:**
Create your own JSON array matching the schema above and import it the same way.

---

## Course Notes Import

Settings → Import Course Notes (TXT):
Paste your course notes and click "Analyze Coverage."
The app scans for CC keywords across all 5 domains and shows a coverage percentage breakdown — useful for identifying gaps before the exam.

---

## Mastery System

- Starting mastery: 0.5 (neutral)
- Correct answer: +0.08 (max 1.0)
- Wrong answer: −0.12 (min 0.0)
- Weak Areas mode: Prioritizes questions with lowest mastery + highest wrong count
- Spaced repetition: Questions seen recently are deprioritized in selection

---

## Disclaimer

This is a self-study tool. ISC2, CC, and Certified in Cybersecurity are trademarks of ISC2.
This application is not affiliated with, endorsed by, or sponsored by ISC2.
All questions are original and created for practice purposes only.
Passing this practice trainer does NOT guarantee passing the actual ISC2 CC exam.
