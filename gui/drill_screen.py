"""
Domain Drill screen — pick domain, subtopic(s), difficulty, and count.
"""
import customtkinter as ctk
from core.question_selector import QuestionSelector

_DOMAINS = [
    "Security Principles",
    "BC/DR/IR",
    "Access Controls",
    "Network Security",
    "Security Operations",
]

_DOMAIN_COLORS = {
    "Security Principles": "#3355cc",
    "BC/DR/IR":            "#cc5533",
    "Access Controls":     "#33cc77",
    "Network Security":    "#cc33aa",
    "Security Operations": "#ccaa33",
}

_DOMAIN_DESC = {
    "Security Principles": "CIA Triad · Risk · Controls · Ethics · Governance · Encryption",
    "BC/DR/IR":            "BCP · DR Sites · RPO/RTO · IR Phases · BIA",
    "Access Controls":     "DAC/MAC/RBAC · MFA · Physical Access · Identity Management",
    "Network Security":    "Firewalls · IDS/IPS · VPN · TLS · DMZ · Wireless · Attacks",
    "Security Operations": "Data States · SIEM · Malware · Social Engineering · Change Mgmt",
}


class DrillScreen(ctk.CTkFrame):
    def __init__(self, parent, db, main_window):
        super().__init__(parent, fg_color="#12121f")
        self.db = db
        self.mw = main_window
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._selected_domain = None
        self._selected_subtopics = []
        self._difficulty = None
        self._count = 20

        self._build()

    def _build(self):
        self.scroll = ctk.CTkScrollableFrame(self, fg_color="transparent",
                                              scrollbar_button_color="#2a2a4e")
        self.scroll.grid(row=0, column=0, sticky="nsew")
        self.scroll.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(self.scroll, text="Domain Drill",
                     font=ctk.CTkFont(size=28, weight="bold"),
                     text_color="white").grid(
            row=0, column=0, sticky="w", padx=50, pady=(40, 4))
        ctk.CTkLabel(self.scroll, text="Target a domain, choose subtopics, and get immediate feedback",
                     font=ctk.CTkFont(size=13), text_color="#555").grid(
            row=1, column=0, sticky="w", padx=50, pady=(0, 30))

        # ── Domain selector ───────────────────────────────────────────────
        ctk.CTkLabel(self.scroll, text="1  ·  Choose Domain",
                     font=ctk.CTkFont(size=14, weight="bold"),
                     text_color="#5c9eff").grid(
            row=2, column=0, sticky="w", padx=52, pady=(0, 10))

        domain_grid = ctk.CTkFrame(self.scroll, fg_color="transparent")
        domain_grid.grid(row=3, column=0, sticky="ew", padx=50)
        for col_i in range(3):
            domain_grid.grid_columnconfigure(col_i, weight=1)

        self.domain_buttons = {}
        for i, domain in enumerate(_DOMAINS):
            r, c = divmod(i, 3)
            color = _DOMAIN_COLORS[domain]
            btn = ctk.CTkButton(
                domain_grid, text=domain,
                font=ctk.CTkFont(size=12),
                fg_color="#1a1a2e", hover_color="#252540",
                border_color="#2a2a4a", border_width=1,
                text_color="#bbb", corner_radius=10, height=50,
                command=lambda d=domain: self._select_domain(d))
            btn.grid(row=r, column=c, padx=8, pady=8, sticky="ew")
            self.domain_buttons[domain] = btn

        # ── Subtopic selector ─────────────────────────────────────────────
        self.subtopic_label = ctk.CTkLabel(self.scroll,
                                           text="2  ·  Choose Subtopics  (optional — leave blank for all)",
                                           font=ctk.CTkFont(size=14, weight="bold"),
                                           text_color="#5c9eff")
        self.subtopic_label.grid(row=4, column=0, sticky="w",
                                  padx=52, pady=(24, 10))

        self.subtopic_frame = ctk.CTkFrame(self.scroll, fg_color="transparent")
        self.subtopic_frame.grid(row=5, column=0, sticky="ew", padx=50)
        self.subtopic_buttons = {}

        # ── Options row ───────────────────────────────────────────────────
        ctk.CTkLabel(self.scroll, text="3  ·  Session Options",
                     font=ctk.CTkFont(size=14, weight="bold"),
                     text_color="#5c9eff").grid(
            row=6, column=0, sticky="w", padx=52, pady=(24, 10))

        opts = ctk.CTkFrame(self.scroll, fg_color="#1a1a2e", corner_radius=12)
        opts.grid(row=7, column=0, sticky="ew", padx=50, pady=(0, 20))
        opts.grid_columnconfigure((0, 1, 2), weight=1)

        # Difficulty
        diff_frame = ctk.CTkFrame(opts, fg_color="transparent")
        diff_frame.grid(row=0, column=0, padx=20, pady=20)
        ctk.CTkLabel(diff_frame, text="Difficulty",
                     font=ctk.CTkFont(size=12, weight="bold"),
                     text_color="#888").pack()
        self.diff_var = ctk.StringVar(value="All")
        diff_seg = ctk.CTkSegmentedButton(
            diff_frame, values=["All", "Easy", "Medium", "Hard"],
            variable=self.diff_var, font=ctk.CTkFont(size=11))
        diff_seg.pack(pady=6)

        # Question count
        count_frame = ctk.CTkFrame(opts, fg_color="transparent")
        count_frame.grid(row=0, column=1, padx=20, pady=20)
        ctk.CTkLabel(count_frame, text="Question Count",
                     font=ctk.CTkFont(size=12, weight="bold"),
                     text_color="#888").pack()
        self.count_var = ctk.StringVar(value="20")
        count_seg = ctk.CTkSegmentedButton(
            count_frame, values=["10", "20", "30", "All"],
            variable=self.count_var, font=ctk.CTkFont(size=11))
        count_seg.pack(pady=6)

        # Feedback
        fb_frame = ctk.CTkFrame(opts, fg_color="transparent")
        fb_frame.grid(row=0, column=2, padx=20, pady=20)
        ctk.CTkLabel(fb_frame, text="Feedback",
                     font=ctk.CTkFont(size=12, weight="bold"),
                     text_color="#888").pack()
        self.feedback_var = ctk.StringVar(value="Immediate")
        fb_seg = ctk.CTkSegmentedButton(
            fb_frame, values=["Immediate", "End only"],
            variable=self.feedback_var, font=ctk.CTkFont(size=11))
        fb_seg.pack(pady=6)

        # ── Launch button ─────────────────────────────────────────────────
        self.launch_btn = ctk.CTkButton(
            self.scroll, text="Launch Drill →",
            font=ctk.CTkFont(size=15, weight="bold"),
            fg_color="#3355cc", hover_color="#4466dd",
            corner_radius=12, height=52, width=220,
            state="disabled",
            command=self._launch)
        self.launch_btn.grid(row=8, column=0, pady=(10, 60))

    def _select_domain(self, domain):
        self._selected_domain = domain
        self._selected_subtopics = []

        # Update button styles
        for d, btn in self.domain_buttons.items():
            if d == domain:
                color = _DOMAIN_COLORS[domain]
                btn.configure(fg_color=color, text_color="white",
                              border_color=color)
            else:
                btn.configure(fg_color="#1a1a2e", text_color="#bbb",
                              border_color="#2a2a4a")

        # Load subtopics
        for w in self.subtopic_frame.winfo_children():
            w.destroy()
        self.subtopic_buttons = {}

        subtopics = self.db.get_subtopics(domain)
        for col_i in range(4):
            self.subtopic_frame.grid_columnconfigure(col_i, weight=1)

        for i, sub in enumerate(subtopics):
            r, c = divmod(i, 4)
            btn = ctk.CTkButton(
                self.subtopic_frame, text=sub,
                font=ctk.CTkFont(size=11),
                fg_color="#1a1a2e", hover_color="#252540",
                border_color="#2a2a4a", border_width=1,
                text_color="#aaa", corner_radius=8, height=36,
                command=lambda s=sub: self._toggle_subtopic(s))
            btn.grid(row=r, column=c, padx=6, pady=4, sticky="ew")
            self.subtopic_buttons[sub] = btn

        self.launch_btn.configure(state="normal")

    def _toggle_subtopic(self, sub):
        color = _DOMAIN_COLORS.get(self._selected_domain, "#5566aa")
        if sub in self._selected_subtopics:
            self._selected_subtopics.remove(sub)
            self.subtopic_buttons[sub].configure(
                fg_color="#1a1a2e", text_color="#aaa",
                border_color="#2a2a4a")
        else:
            self._selected_subtopics.append(sub)
            self.subtopic_buttons[sub].configure(
                fg_color=color, text_color="white",
                border_color=color)

    def _launch(self):
        if not self._selected_domain:
            return

        diff_map = {"All": None, "Easy": 1, "Medium": 2, "Hard": 3}
        difficulty = diff_map.get(self.diff_var.get())

        count_val = self.count_var.get()
        if count_val == "All":
            count = 999
        else:
            count = int(count_val)

        sel = QuestionSelector(self.db)
        questions = sel.select_for_session(
            "drill", count,
            domains=[self._selected_domain],
            subtopics=self._selected_subtopics or None,
            difficulty=difficulty)

        if not questions:
            return

        mode = "drill"
        session_id = self.db.create_session(mode)
        self.mw.start_session(mode, questions, session_id)

    def refresh(self, **kwargs):
        pass
