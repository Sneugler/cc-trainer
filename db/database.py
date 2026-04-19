"""
Database layer — SQLite backend for CC Trainer.
All question stats, session history, and analytics are persisted here.
"""
import sqlite3
import os
import json
from datetime import datetime

DOMAIN_WEIGHTS = {
    "Security Principles": 0.26,
    "BC/DR/IR": 0.10,
    "Access Controls": 0.22,
    "Network Security": 0.24,
    "Security Operations": 0.18,
}


class Database:
    def __init__(self, db_path=None):
        if db_path is None:
            base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            db_path = os.path.join(base, "data", "cc_trainer.db")
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self.db_path = db_path

    def _conn(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    def initialize(self):
        with self._conn() as conn:
            conn.executescript("""
            CREATE TABLE IF NOT EXISTS questions (
                id TEXT PRIMARY KEY,
                domain TEXT NOT NULL,
                subtopic TEXT NOT NULL,
                difficulty INTEGER NOT NULL DEFAULT 2,
                source_alignment TEXT DEFAULT 'public_outline',
                question_text TEXT NOT NULL,
                choice_a TEXT NOT NULL,
                choice_b TEXT NOT NULL,
                choice_c TEXT NOT NULL,
                choice_d TEXT NOT NULL,
                correct_answer TEXT NOT NULL,
                explanation TEXT NOT NULL,
                tags TEXT DEFAULT '[]',
                is_scenario INTEGER DEFAULT 0,
                confidence_weight REAL DEFAULT 1.0,
                last_seen TEXT,
                times_correct INTEGER DEFAULT 0,
                times_wrong INTEGER DEFAULT 0,
                mastery_score REAL DEFAULT 0.5
            );

            CREATE TABLE IF NOT EXISTS sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                mode TEXT NOT NULL,
                started_at TEXT NOT NULL,
                completed_at TEXT,
                total_questions INTEGER DEFAULT 0,
                correct INTEGER DEFAULT 0,
                score_percent REAL DEFAULT 0,
                duration_seconds INTEGER DEFAULT 0,
                domain_breakdown TEXT DEFAULT '{}'
            );

            CREATE TABLE IF NOT EXISTS session_answers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id INTEGER NOT NULL,
                question_id TEXT NOT NULL,
                user_answer TEXT,
                correct_answer TEXT NOT NULL,
                is_correct INTEGER NOT NULL DEFAULT 0,
                confidence TEXT DEFAULT 'unsure',
                time_seconds REAL DEFAULT 0,
                FOREIGN KEY(session_id) REFERENCES sessions(id)
            );

            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );

            CREATE INDEX IF NOT EXISTS idx_sa_session ON session_answers(session_id);
            CREATE INDEX IF NOT EXISTS idx_q_domain ON questions(domain);
            """)

        # Seed if empty
        with self._conn() as conn:
            count = conn.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
        if count == 0:
            self._seed()

    def _seed(self):
        from data.seed_questions import QUESTIONS
        with self._conn() as conn:
            conn.executemany(
                """INSERT OR IGNORE INTO questions
                   (id, domain, subtopic, difficulty, source_alignment, question_text,
                    choice_a, choice_b, choice_c, choice_d, correct_answer, explanation,
                    tags, is_scenario, confidence_weight)
                   VALUES (:id,:domain,:subtopic,:difficulty,:source_alignment,:question_text,
                           :choice_a,:choice_b,:choice_c,:choice_d,:correct_answer,:explanation,
                           :tags,:is_scenario,:confidence_weight)""",
                [
                    {
                        **q,
                        "tags": json.dumps(q.get("tags", [])),
                        "is_scenario": 1 if q.get("is_scenario") else 0,
                        "confidence_weight": q.get("confidence_weight", 1.0),
                        "source_alignment": q.get("source_alignment", "public_outline"),
                    }
                    for q in QUESTIONS
                ],
            )

    # ── Question methods ──────────────────────────────────────────────────────

    def get_questions(self, domain=None, subtopic=None, difficulty=None):
        sql = "SELECT * FROM questions WHERE 1=1"
        params = []
        if domain:
            sql += " AND domain=?"; params.append(domain)
        if subtopic:
            sql += " AND subtopic=?"; params.append(subtopic)
        if difficulty:
            sql += " AND difficulty=?"; params.append(difficulty)
        with self._conn() as conn:
            return [dict(r) for r in conn.execute(sql, params).fetchall()]

    def get_question(self, qid):
        with self._conn() as conn:
            r = conn.execute("SELECT * FROM questions WHERE id=?", (qid,)).fetchone()
            return dict(r) if r else None

    def update_question_stats(self, qid, is_correct):
        now = datetime.now().isoformat()
        with self._conn() as conn:
            if is_correct:
                conn.execute(
                    "UPDATE questions SET times_correct=times_correct+1, last_seen=?, "
                    "mastery_score=MIN(1.0, mastery_score+0.08) WHERE id=?",
                    (now, qid),
                )
            else:
                conn.execute(
                    "UPDATE questions SET times_wrong=times_wrong+1, last_seen=?, "
                    "mastery_score=MAX(0.0, mastery_score-0.12) WHERE id=?",
                    (now, qid),
                )

    def get_domains(self):
        with self._conn() as conn:
            return [r[0] for r in conn.execute(
                "SELECT DISTINCT domain FROM questions ORDER BY domain"
            ).fetchall()]

    def get_subtopics(self, domain):
        with self._conn() as conn:
            return [r[0] for r in conn.execute(
                "SELECT DISTINCT subtopic FROM questions WHERE domain=? ORDER BY subtopic",
                (domain,),
            ).fetchall()]

    def get_weak_questions(self, limit=60):
        with self._conn() as conn:
            return [dict(r) for r in conn.execute(
                "SELECT * FROM questions WHERE times_wrong>0 "
                "ORDER BY mastery_score ASC, times_wrong DESC LIMIT ?",
                (limit,),
            ).fetchall()]

    def get_question_count(self):
        with self._conn() as conn:
            return conn.execute("SELECT COUNT(*) FROM questions").fetchone()[0]

    # ── Session methods ───────────────────────────────────────────────────────

    def create_session(self, mode):
        with self._conn() as conn:
            cur = conn.execute(
                "INSERT INTO sessions (mode, started_at) VALUES (?,?)",
                (mode, datetime.now().isoformat()),
            )
            return cur.lastrowid

    def save_answer(self, session_id, question_id, user_answer, correct_answer,
                    is_correct, confidence, time_seconds):
        with self._conn() as conn:
            conn.execute(
                """INSERT INTO session_answers
                   (session_id, question_id, user_answer, correct_answer,
                    is_correct, confidence, time_seconds)
                   VALUES (?,?,?,?,?,?,?)""",
                (session_id, question_id, user_answer, correct_answer,
                 1 if is_correct else 0, confidence, time_seconds),
            )

    def complete_session(self, session_id, total, correct, duration_seconds, domain_breakdown):
        pct = (correct / total * 100) if total > 0 else 0
        with self._conn() as conn:
            conn.execute(
                """UPDATE sessions SET completed_at=?, total_questions=?, correct=?,
                   score_percent=?, duration_seconds=?, domain_breakdown=?
                   WHERE id=?""",
                (datetime.now().isoformat(), total, correct, pct,
                 duration_seconds, json.dumps(domain_breakdown), session_id),
            )

    def get_sessions(self, limit=30):
        with self._conn() as conn:
            return [dict(r) for r in conn.execute(
                "SELECT * FROM sessions WHERE completed_at IS NOT NULL "
                "ORDER BY completed_at DESC LIMIT ?",
                (limit,),
            ).fetchall()]

    def get_session_answers(self, session_id):
        with self._conn() as conn:
            return [dict(r) for r in conn.execute(
                """SELECT sa.*, q.domain, q.subtopic, q.question_text, q.explanation,
                          q.choice_a, q.choice_b, q.choice_c, q.choice_d, q.difficulty
                   FROM session_answers sa
                   JOIN questions q ON sa.question_id=q.id
                   WHERE sa.session_id=?""",
                (session_id,),
            ).fetchall()]

    # ── Analytics methods ─────────────────────────────────────────────────────

    def get_overall_stats(self):
        with self._conn() as conn:
            total = conn.execute("SELECT COUNT(*) FROM session_answers").fetchone()[0]
            correct = conn.execute("SELECT SUM(is_correct) FROM session_answers").fetchone()[0] or 0
            sessions = conn.execute(
                "SELECT COUNT(*) FROM sessions WHERE completed_at IS NOT NULL"
            ).fetchone()[0]
            avg = conn.execute(
                "SELECT AVG(score_percent) FROM sessions WHERE completed_at IS NOT NULL"
            ).fetchone()[0] or 0
            recent = [
                r[0] for r in conn.execute(
                    "SELECT score_percent FROM sessions WHERE completed_at IS NOT NULL "
                    "ORDER BY completed_at DESC LIMIT 10"
                ).fetchall()
            ]
            domain_stats = [
                dict(r) for r in conn.execute(
                    """SELECT q.domain, COUNT(sa.id) as attempts,
                              SUM(sa.is_correct) as correct, AVG(q.mastery_score) as mastery
                       FROM session_answers sa
                       JOIN questions q ON sa.question_id=q.id
                       GROUP BY q.domain"""
                ).fetchall()
            ]
            best = conn.execute(
                "SELECT MAX(score_percent) FROM sessions WHERE completed_at IS NOT NULL"
            ).fetchone()[0] or 0

        return {
            "total_attempts": total,
            "total_correct": correct,
            "accuracy": (correct / total * 100) if total > 0 else 0,
            "total_sessions": sessions,
            "avg_score": avg,
            "best_score": best,
            "recent_scores": recent,
            "domain_stats": domain_stats,
        }

    def get_subtopic_stats(self):
        with self._conn() as conn:
            return [dict(r) for r in conn.execute(
                """SELECT q.domain, q.subtopic,
                          COUNT(sa.id) as attempts,
                          SUM(sa.is_correct) as correct,
                          AVG(q.mastery_score) as mastery
                   FROM session_answers sa
                   JOIN questions q ON sa.question_id=q.id
                   GROUP BY q.domain, q.subtopic
                   ORDER BY mastery ASC"""
            ).fetchall()]

    def get_missed_questions(self, limit=30):
        with self._conn() as conn:
            return [dict(r) for r in conn.execute(
                "SELECT * FROM questions WHERE times_wrong>0 "
                "ORDER BY mastery_score ASC LIMIT ?",
                (limit,),
            ).fetchall()]

    def reset_question_stats(self):
        with self._conn() as conn:
            conn.execute(
                "UPDATE questions SET times_correct=0, times_wrong=0, "
                "mastery_score=0.5, last_seen=NULL"
            )

    def import_questions(self, questions_list):
        """Bulk import additional questions."""
        with self._conn() as conn:
            conn.executemany(
                """INSERT OR IGNORE INTO questions
                   (id, domain, subtopic, difficulty, source_alignment, question_text,
                    choice_a, choice_b, choice_c, choice_d, correct_answer, explanation,
                    tags, is_scenario)
                   VALUES (:id,:domain,:subtopic,:difficulty,:source_alignment,
                           :question_text,:choice_a,:choice_b,:choice_c,:choice_d,
                           :correct_answer,:explanation,:tags,:is_scenario)""",
                questions_list,
            )
        return len(questions_list)
