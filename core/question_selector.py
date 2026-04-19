"""
Smart question selector with domain weighting, spaced repetition, and adaptive logic.
"""
import random
from datetime import datetime

DOMAIN_WEIGHTS = {
    "Security Principles": 0.26,
    "BC/DR/IR": 0.10,
    "Access Controls": 0.22,
    "Network Security": 0.24,
    "Security Operations": 0.18,
}


class QuestionSelector:
    def __init__(self, db):
        self.db = db

    def select_for_session(self, mode, count, domains=None, subtopics=None,
                           difficulty=None, weak_focus=False):
        """Select questions for a session based on mode and parameters."""
        if weak_focus:
            return self._select_weak_focus(count)

        if domains or subtopics or difficulty:
            return self._select_drill(count, domains, subtopics, difficulty)

        if mode == "cat":
            return self._select_weighted(count + 10)  # slight overpool for CAT

        return self._select_weighted(count, domains)

    def _select_weighted(self, count, domains=None):
        """Select questions weighted by domain proportion."""
        all_q = self.db.get_questions()
        if domains:
            all_q = [q for q in all_q if q["domain"] in domains]

        by_domain = {}
        for q in all_q:
            by_domain.setdefault(q["domain"], []).append(q)

        available_domains = list(by_domain.keys())
        total_weight = sum(DOMAIN_WEIGHTS.get(d, 0.2) for d in available_domains)

        selected = []
        for domain, qs in by_domain.items():
            w = DOMAIN_WEIGHTS.get(domain, 0.2) / total_weight
            domain_count = max(1, round(count * w))
            selected.extend(self._smart_sample(qs, min(domain_count, len(qs))))

        random.shuffle(selected)
        selected = selected[:count]

        # Top up if short
        if len(selected) < count:
            used_ids = {q["id"] for q in selected}
            remaining = [q for q in all_q if q["id"] not in used_ids]
            selected.extend(self._smart_sample(remaining, count - len(selected)))

        random.shuffle(selected)
        return selected[:count]

    def _select_drill(self, count, domains, subtopics, difficulty):
        """Select for domain drill mode."""
        all_q = self.db.get_questions()
        if domains:
            all_q = [q for q in all_q if q["domain"] in domains]
        if subtopics:
            all_q = [q for q in all_q if q["subtopic"] in subtopics]
        if difficulty:
            all_q = [q for q in all_q if q["difficulty"] == difficulty]
        return self._smart_sample(all_q, min(count, len(all_q)))

    def _select_weak_focus(self, count):
        """70% weakest questions, 30% general pool."""
        weak = self.db.get_weak_questions(count * 2)
        all_q = self.db.get_questions()

        weak_count = min(int(count * 0.7), len(weak))
        general_count = count - weak_count

        selected = self._smart_sample(weak, weak_count)
        used_ids = {q["id"] for q in selected}
        remaining = [q for q in all_q if q["id"] not in used_ids]
        selected.extend(self._smart_sample(remaining, general_count))

        random.shuffle(selected)
        return selected[:count]

    def _smart_sample(self, questions, count):
        """Sample with preference for unseen and lower-mastery questions."""
        if not questions:
            return []
        if len(questions) <= count:
            return list(questions)

        now = datetime.now()
        scored = []
        for q in questions:
            recency_penalty = 0
            if q.get("last_seen"):
                try:
                    last = datetime.fromisoformat(q["last_seen"])
                    hours_ago = (now - last).total_seconds() / 3600
                    recency_penalty = max(0, 48 - hours_ago)
                except Exception:
                    pass

            mastery_pull = (1.0 - q.get("mastery_score", 0.5)) * 3
            noise = random.uniform(0, 1.5)
            score = recency_penalty - mastery_pull + noise
            scored.append((score, q))

        scored.sort(key=lambda x: x[0])
        return [q for _, q in scored[:count]]
