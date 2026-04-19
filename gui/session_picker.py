"""
Session picker — choose training mode and launch quiz.
"""
import customtkinter as ctk
from core.question_selector import QuestionSelector


class SessionPickerScreen(ctk.CTkFrame):
    def __init__(self, parent, db, main_window):
        super().__init__(parent, fg_color="#12121f")
        self.db = db
        self.mw = main_window
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self._build()

    def _build(self):
        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent",
                                        scrollbar_button_color="#2a2a4e")
        scroll.grid(row=0, column=0, sticky="nsew")
        scroll.grid_columnconfigure(0, weight=1)

        # Header
        hdr = ctk.CTkFrame(scroll, fg_color="transparent")
        hdr.grid(row=0, column=0, pady=(50, 40), sticky="ew")
        ctk.CTkLabel(hdr, text="Choose Your Training Mode",
                     font=ctk.CTkFont(size=28, weight="bold"),
                     text_color="white").pack()
        ctk.CTkLabel(hdr, text="Pick the session type that fits your goal today",
                     font=ctk.CTkFont(size=14), text_color="#666").pack(pady=(6, 0))

        # Cards grid
        grid = ctk.CTkFrame(scroll, fg_color="transparent")
        grid.grid(row=1, column=0, padx=60)
        grid.grid_columnconfigure((0, 1), weight=1)

        modes = [
            ("🎯", "CAT-Style Exam",
             "Variable length · 100–125 questions\nAdaptive difficulty · No backtracking\nClosest simulation to the real exam",
             "#1e3a6e", "cat"),
            ("💪", "Overtraining Mode",
             "Fixed 140 questions · All domains\nBuild stamina for exam day\nComplete review when done",
             "#2a1e5e", "overtraining"),
            ("⚡", "Quick Practice",
             "50 questions · Mixed domains\nGet instant feedback\nPerfect for daily warm-up",
             "#1e4a3a", "quick"),
            ("🔥", "Weak Areas Focus",
             "Targets your missed concepts\nSpaced repetition engine\nSmart remediation mode",
             "#4a1e1e", "weak"),
        ]

        for i, (icon, title, desc, color, mode_key) in enumerate(modes):
            row, col = divmod(i, 2)
            card = self._make_card(grid, icon, title, desc, color, mode_key)
            card.grid(row=row, column=col, padx=15, pady=15, sticky="nsew")

        # Stats reminder
        q_count = self.db.get_question_count()
        ctk.CTkLabel(scroll,
                     text=f"Question bank: {q_count} original questions across all 5 CC domains",
                     font=ctk.CTkFont(size=11),
                     text_color="#444").grid(row=2, column=0, pady=(30, 50))

    def _make_card(self, parent, icon, title, desc, accent, mode_key):
        card = ctk.CTkFrame(parent, fg_color="#1a1a2e", corner_radius=18,
                            border_color="#2a2a4a", border_width=1)
        card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(card, text=icon, font=ctk.CTkFont(size=40)).grid(
            row=0, column=0, pady=(30, 6))
        ctk.CTkLabel(card, text=title,
                     font=ctk.CTkFont(size=18, weight="bold"),
                     text_color="white").grid(row=1, column=0)
        ctk.CTkLabel(card, text=desc,
                     font=ctk.CTkFont(size=12), text_color="#777",
                     wraplength=280, justify="center").grid(
            row=2, column=0, padx=20, pady=12)
        ctk.CTkButton(card, text="Start Session →",
                      font=ctk.CTkFont(size=13, weight="bold"),
                      fg_color="#3355cc", hover_color="#4466dd",
                      corner_radius=10, height=40,
                      command=lambda m=mode_key: self._launch(m)).grid(
            row=3, column=0, padx=30, pady=(10, 28), sticky="ew")
        return card

    def _launch(self, mode):
        sel = QuestionSelector(self.db)

        count_map = {
            "cat": 135,
            "overtraining": 140,
            "quick": 50,
            "weak": 60,
        }
        count = count_map.get(mode, 60)
        weak = mode == "weak"
        questions = sel.select_for_session(mode, count, weak_focus=weak)

        if not questions:
            return

        session_id = self.db.create_session(mode)
        self.mw.start_session(mode, questions, session_id)

    def refresh(self, **kwargs):
        pass
