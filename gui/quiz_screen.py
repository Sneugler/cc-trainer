"""
Quiz screen — the core exam experience.
Handles CAT mode (adaptive, no backtrack) and standard modes (with explanation option).
"""
import customtkinter as ctk
import time
from core.cat_engine import CATEngine

_COLORS = {
    "bg": "#12121f",
    "topbar": "#0f0f1e",
    "card": "#1a1a30",
    "card_hover": "#222240",
    "correct": "#1a3a1a",
    "correct_letter": "#2a5a2a",
    "wrong": "#3a1a1a",
    "wrong_letter": "#5a2a2a",
    "selected": "#1e2a50",
    "selected_letter": "#2a3a6a",
    "accent": "#3355cc",
    "text": "#ddddee",
    "muted": "#666677",
}


class QuizScreen(ctk.CTkFrame):
    def __init__(self, parent, db, main_window):
        super().__init__(parent, fg_color=_COLORS["bg"])
        self.db = db
        self.mw = main_window
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # State
        self._mode = None
        self._session_id = None
        self._questions = []
        self._cat = None
        self._idx = 0
        self._answers = []
        self._q_start = None
        self._session_start = None
        self._selected = None
        self._confidence = "unsure"
        self._timer_active = False

        self._build()

    # ── Layout ────────────────────────────────────────────────────────────────

    def _build(self):
        # Top bar
        self.topbar = ctk.CTkFrame(self, fg_color=_COLORS["topbar"],
                                   height=64, corner_radius=0)
        self.topbar.grid(row=0, column=0, sticky="ew")
        self.topbar.grid_propagate(False)
        self.topbar.grid_columnconfigure(1, weight=1)

        self.lbl_progress = ctk.CTkLabel(
            self.topbar, text="Question 1 of 100",
            font=ctk.CTkFont(size=14, weight="bold"), text_color="white")
        self.lbl_progress.grid(row=0, column=0, padx=28, pady=18)

        self.lbl_domain = ctk.CTkLabel(
            self.topbar, text="",
            font=ctk.CTkFont(size=12), text_color=_COLORS["muted"])
        self.lbl_domain.grid(row=0, column=1, pady=18)

        self.lbl_timer = ctk.CTkLabel(
            self.topbar, text="⏱  0:00",
            font=ctk.CTkFont(size=13), text_color="#5c9eff")
        self.lbl_timer.grid(row=0, column=2, padx=28, pady=18)

        # Progress bar
        self.progress_bar = ctk.CTkProgressBar(
            self, fg_color="#1e1e35", progress_color="#3355cc", height=3)
        self.progress_bar.grid(row=1, column=0, sticky="ew")
        self.progress_bar.set(0)

        # Scroll content
        self.scroll = ctk.CTkScrollableFrame(
            self, fg_color=_COLORS["bg"],
            scrollbar_button_color="#2a2a4e",
            scrollbar_button_hover_color="#3a3a6e")
        self.scroll.grid(row=2, column=0, sticky="nsew", padx=70, pady=30)
        self.scroll.grid_columnconfigure(0, weight=1)

        # Question badge
        self.badge = ctk.CTkLabel(
            self.scroll, text="Q1",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color="#5c9eff", fg_color="#1a1a40",
            corner_radius=6, width=42, height=24)
        self.badge.grid(row=0, column=0, sticky="w", pady=(0, 10))

        # Question text
        self.lbl_question = ctk.CTkLabel(
            self.scroll, text="",
            font=ctk.CTkFont(size=16),
            text_color=_COLORS["text"],
            wraplength=820, justify="left", anchor="w")
        self.lbl_question.grid(row=1, column=0, sticky="ew", pady=(0, 28))

        # Answer choices
        self.answer_frame = ctk.CTkFrame(self.scroll, fg_color="transparent")
        self.answer_frame.grid(row=2, column=0, sticky="ew")
        self.answer_frame.grid_columnconfigure(0, weight=1)

        self.choice_widgets = {}
        for i, letter in enumerate("ABCD"):
            frm = ctk.CTkFrame(self.answer_frame, fg_color=_COLORS["card"],
                               corner_radius=12)
            frm.grid(row=i, column=0, sticky="ew", pady=5)
            frm.grid_columnconfigure(1, weight=1)

            lbl_letter = ctk.CTkLabel(
                frm, text=letter,
                font=ctk.CTkFont(size=13, weight="bold"),
                text_color="#5c9eff",
                fg_color="#1e1e45", corner_radius=8,
                width=36, height=36)
            lbl_letter.grid(row=0, column=0, padx=(14, 10), pady=12)

            lbl_text = ctk.CTkLabel(
                frm, text="",
                font=ctk.CTkFont(size=13),
                text_color="#ccccdd",
                wraplength=700, justify="left", anchor="w")
            lbl_text.grid(row=0, column=1, sticky="ew", padx=(0, 14), pady=12)

            for w in (frm, lbl_letter, lbl_text):
                w.bind("<Button-1>", lambda e, l=letter: self._select_answer(l))
                w.bind("<Enter>",
                       lambda e, f=frm, l=letter: self._on_enter(f, l))
                w.bind("<Leave>",
                       lambda e, f=frm, l=letter: self._on_leave(f, l))

            self.choice_widgets[letter] = {
                "frame": frm, "letter": lbl_letter, "text": lbl_text}

        # Confidence selector
        conf_row = ctk.CTkFrame(self.scroll, fg_color="transparent")
        conf_row.grid(row=3, column=0, sticky="w", pady=(22, 4))

        ctk.CTkLabel(conf_row, text="Confidence:",
                     font=ctk.CTkFont(size=12),
                     text_color=_COLORS["muted"]).pack(side="left", padx=(0, 14))

        self.conf_btns = {}
        for label, key in [("✅ Confident", "confident"),
                            ("🤔 Unsure", "unsure"),
                            ("🎲 Guessed", "guessed")]:
            btn = ctk.CTkButton(
                conf_row, text=label,
                font=ctk.CTkFont(size=11),
                fg_color="transparent", border_color="#2a2a4a",
                border_width=1, text_color="#888",
                hover_color="#1e1e38", width=108, height=32,
                corner_radius=8,
                command=lambda k=key: self._set_conf(k))
            btn.pack(side="left", padx=4)
            self.conf_btns[key] = btn

        # Explanation panel (drill modes only)
        self.exp_frame = ctk.CTkFrame(self.scroll, fg_color="#111f11",
                                      corner_radius=12)
        self.exp_lbl = ctk.CTkLabel(
            self.exp_frame, text="",
            font=ctk.CTkFont(size=13),
            text_color="#88cc88",
            wraplength=800, justify="left")
        self.exp_lbl.pack(padx=22, pady=18, anchor="w")

        # Next button (non-CAT modes)
        self.btn_next = ctk.CTkButton(
            self.scroll, text="Next Question  →",
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="#3355cc", hover_color="#4466dd",
            corner_radius=10, height=46,
            command=self._next)

        self._set_conf("unsure")

    # ── Session setup ─────────────────────────────────────────────────────────

    def setup(self, mode, questions, session_id):
        self._mode = mode
        self._session_id = session_id
        self._questions = questions
        self._idx = 0
        self._answers = []
        self._selected = None
        self._session_start = time.time()
        self._cat = CATEngine(questions) if mode == "cat" else None
        self._timer_active = True
        self._set_conf("unsure")
        self._show_question()
        self._tick()

    # ── Question display ──────────────────────────────────────────────────────

    def _current_q(self):
        if self._cat:
            return self._cat.get_current_question()
        if self._idx < len(self._questions):
            return self._questions[self._idx]
        return None

    def _show_question(self):
        q = self._current_q()
        if not q:
            self._finish()
            return

        answered = len(self._answers)
        total = self._cat.estimated_total if self._cat else len(self._questions)

        self.lbl_progress.configure(
            text=f"Question {answered + 1} of {total}" +
                 ("+" if self._cat else ""))
        self.lbl_domain.configure(
            text=f"{q['domain']}  ›  {q['subtopic']}")
        self.progress_bar.set(min(1.0, answered / max(total, 1)))
        self.badge.configure(text=f"Q{answered + 1}")
        self.lbl_question.configure(text=q["question_text"])

        choices = {
            "A": q["choice_a"], "B": q["choice_b"],
            "C": q["choice_c"], "D": q["choice_d"],
        }
        for letter, w in self.choice_widgets.items():
            w["text"].configure(text=choices[letter])
            w["frame"].configure(fg_color=_COLORS["card"])
            w["letter"].configure(fg_color="#1e1e45", text_color="#5c9eff")

        # Hide feedback widgets
        self.exp_frame.grid_forget()
        self.btn_next.grid_forget()

        self._selected = None
        self._q_start = time.time()
        self._set_conf("unsure")

    # ── Answer interaction ────────────────────────────────────────────────────

    def _on_enter(self, frame, letter):
        if letter != self._selected and self._selected is None:
            frame.configure(fg_color=_COLORS["card_hover"])

    def _on_leave(self, frame, letter):
        if letter != self._selected and self._selected is None:
            frame.configure(fg_color=_COLORS["card"])

    def _select_answer(self, letter):
        if self._selected is not None:
            return  # Already answered

        self._selected = letter
        q = self._current_q()
        if not q:
            return

        is_correct = letter == q["correct_answer"]
        elapsed = time.time() - self._q_start

        # Colour feedback
        for l, w in self.choice_widgets.items():
            if l == q["correct_answer"]:
                w["frame"].configure(fg_color=_COLORS["correct"])
                w["letter"].configure(
                    fg_color=_COLORS["correct_letter"], text_color="#4eff4e")
            elif l == letter and not is_correct:
                w["frame"].configure(fg_color=_COLORS["wrong"])
                w["letter"].configure(
                    fg_color=_COLORS["wrong_letter"], text_color="#ff4e4e")

        # Persist
        self.db.save_answer(
            self._session_id, q["id"], letter, q["correct_answer"],
            is_correct, self._confidence, elapsed)
        self.db.update_question_stats(q["id"], is_correct)

        self._answers.append({
            "question": q,
            "user_answer": letter,
            "is_correct": is_correct,
            "confidence": self._confidence,
            "time_seconds": elapsed,
        })

        if self._cat:
            self._cat.submit_answer(letter, self._confidence, elapsed)

        # Show explanation in non-CAT modes
        if self._mode in ("quick", "weak", "drill"):
            result_prefix = "✅ Correct!" if is_correct else f"❌ Wrong — correct answer: {q['correct_answer']}"
            self.exp_lbl.configure(
                text=f"{result_prefix}\n\n{q['explanation']}")
            self.exp_frame.grid(row=4, column=0, sticky="ew", pady=(20, 8))
            self.btn_next.grid(row=5, column=0, sticky="ew", pady=(8, 40))
        else:
            # CAT / overtraining: auto-advance after brief pause
            delay = 900 if is_correct else 1400
            self.after(delay, self._next)

        # Check CAT completion
        if self._cat and self._cat.is_complete():
            self.after(1800, self._finish)

    def _set_conf(self, key):
        self._confidence = key
        for k, btn in self.conf_btns.items():
            if k == key:
                btn.configure(fg_color="#1e2a50", text_color="white",
                              border_color="#3355cc")
            else:
                btn.configure(fg_color="transparent", text_color="#888",
                              border_color="#2a2a4a")

    # ── Navigation ────────────────────────────────────────────────────────────

    def _next(self):
        if self._cat:
            if self._cat.is_complete():
                self._finish()
                return
        else:
            self._idx += 1
            if self._idx >= len(self._questions):
                self._finish()
                return
        self._show_question()

    def _finish(self):
        self._timer_active = False
        duration = int(time.time() - self._session_start)

        # Build domain breakdown
        breakdown = {}
        for a in self._answers:
            d = a["question"]["domain"]
            breakdown.setdefault(d, {"total": 0, "correct": 0})
            breakdown[d]["total"] += 1
            if a["is_correct"]:
                breakdown[d]["correct"] += 1
        for d in breakdown:
            t = breakdown[d]["total"]
            c = breakdown[d]["correct"]
            breakdown[d]["percent"] = (c / t * 100) if t > 0 else 0

        total = len(self._answers)
        correct = sum(1 for a in self._answers if a["is_correct"])
        self.db.complete_session(
            self._session_id, total, correct, duration, breakdown)
        self.mw.show_report(self._session_id, self._answers, self._mode)

    # ── Timer ─────────────────────────────────────────────────────────────────

    def _tick(self):
        if not self._timer_active:
            return
        elapsed = int(time.time() - self._session_start)
        m, s = divmod(elapsed, 60)
        self.lbl_timer.configure(text=f"⏱  {m}:{s:02d}")
        self.after(1000, self._tick)

    def refresh(self, **kwargs):
        pass
