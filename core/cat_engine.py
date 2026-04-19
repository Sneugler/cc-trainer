"""
CAT Engine — Approximates ISC2 CC Computerized Adaptive Testing.

Disclaimer: This does NOT replicate the proprietary ISC2 CAT algorithm.
It provides a realistic approximation for practice purposes:
  - Variable length 100–125 questions
  - No backtracking
  - Difficulty adjustment based on rolling performance
  - Domain balance tracking
  - Confidence-based early stopping heuristic
"""


class CATEngine:
    MIN_QUESTIONS = 100
    MAX_QUESTIONS = 125
    PASSING_THRESHOLD = 0.70  # 70% as practice indicator

    def __init__(self, questions):
        self.questions = list(questions)
        self.current_idx = 0
        self.answers = []  # list of answer dicts
        self.difficulty = 2  # 1=easy 2=medium 3=hard
        self.recent_window = []  # last 5 results (bool)
        self.domain_correct = {}
        self.domain_total = {}

    # ── Navigation ────────────────────────────────────────────────────────────

    def get_current_question(self):
        if self.current_idx < len(self.questions):
            return self.questions[self.current_idx]
        return None

    def submit_answer(self, user_answer, confidence, time_seconds):
        q = self.get_current_question()
        if not q:
            return False

        is_correct = user_answer == q["correct_answer"]

        self.answers.append({
            "question": q,
            "user_answer": user_answer,
            "is_correct": is_correct,
            "confidence": confidence,
            "time_seconds": time_seconds,
        })

        domain = q["domain"]
        self.domain_total[domain] = self.domain_total.get(domain, 0) + 1
        if is_correct:
            self.domain_correct[domain] = self.domain_correct.get(domain, 0) + 1

        self.recent_window.append(is_correct)
        if len(self.recent_window) > 5:
            self.recent_window.pop(0)

        self.current_idx += 1
        self._adjust_difficulty()
        return is_correct

    # ── Adaptive logic ────────────────────────────────────────────────────────

    def _adjust_difficulty(self):
        if len(self.recent_window) < 3:
            return
        acc = sum(self.recent_window) / len(self.recent_window)
        if acc >= 0.80 and self.difficulty < 3:
            self.difficulty = min(3, self.difficulty + 1)
        elif acc <= 0.40 and self.difficulty > 1:
            self.difficulty = max(1, self.difficulty - 1)

    def should_continue(self):
        answered = len(self.answers)
        if answered < self.MIN_QUESTIONS:
            return True
        if answered >= self.MAX_QUESTIONS:
            return False

        # Heuristic early stop: if performance is statistically clear
        correct = sum(1 for a in self.answers if a["is_correct"])
        acc = correct / answered
        if answered >= 105 and acc > 0.80:
            return False  # Clearly passing
        if answered >= 105 and acc < 0.35:
            return False  # Clearly failing

        return True

    def is_complete(self):
        return (
            not self.should_continue()
            or self.current_idx >= len(self.questions)
        )

    # ── Results ───────────────────────────────────────────────────────────────

    def get_result(self):
        total = len(self.answers)
        correct = sum(1 for a in self.answers if a["is_correct"])

        domain_breakdown = {}
        for a in self.answers:
            d = a["question"]["domain"]
            if d not in domain_breakdown:
                domain_breakdown[d] = {"total": 0, "correct": 0, "percent": 0}
            domain_breakdown[d]["total"] += 1
            if a["is_correct"]:
                domain_breakdown[d]["correct"] += 1

        for d in domain_breakdown:
            t = domain_breakdown[d]["total"]
            c = domain_breakdown[d]["correct"]
            domain_breakdown[d]["percent"] = (c / t * 100) if t > 0 else 0

        return {
            "total": total,
            "correct": correct,
            "score_percent": (correct / total * 100) if total > 0 else 0,
            "domain_breakdown": domain_breakdown,
            "answers": self.answers,
        }

    @property
    def progress(self):
        return len(self.answers)

    @property
    def estimated_total(self):
        return self.MIN_QUESTIONS
