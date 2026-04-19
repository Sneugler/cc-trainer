"""
Dashboard — home screen with readiness score, stats, and recent sessions.
"""
import json
import customtkinter as ctk

_DOMAIN_COLORS = {
    "Security Principles": "#3355cc",
    "BC/DR/IR":            "#cc5533",
    "Access Controls":     "#33cc77",
    "Network Security":    "#cc33aa",
    "Security Operations": "#ccaa33",
}

_MODE_LABELS = {
    "cat": "CAT-Style",
    "overtraining": "Overtraining",
    "quick": "Quick",
    "weak": "Weak Areas",
    "drill": "Drill",
}


def _dc(d):
    return _DOMAIN_COLORS.get(d, "#5566aa")


class DashboardScreen(ctk.CTkFrame):
    def __init__(self, parent, db, main_window):
        super().__init__(parent, fg_color="#12121f")
        self.db = db
        self.mw = main_window
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

    def refresh(self, **kwargs):
        for w in self.winfo_children():
            w.destroy()
        self._build()

    def _build(self):
        stats = self.db.get_overall_stats()
        sessions = self.db.get_sessions(limit=6)

        outer = ctk.CTkScrollableFrame(self, fg_color="transparent",
                                       scrollbar_button_color="#2a2a4e")
        outer.grid(row=0, column=0, sticky="nsew")
        outer.grid_columnconfigure(0, weight=1)

        # ── Header ────────────────────────────────────────────────────────
        hdr = ctk.CTkFrame(outer, fg_color="transparent")
        hdr.grid(row=0, column=0, sticky="ew", padx=50, pady=(40, 10))
        hdr.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(hdr, text="Dashboard",
                     font=ctk.CTkFont(size=28, weight="bold"),
                     text_color="white").grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(hdr, text=self._readiness_label(stats),
                     font=ctk.CTkFont(size=13),
                     text_color="#666").grid(row=1, column=0, sticky="w")

        # ── Readiness gauge + key stats ───────────────────────────────────
        top_row = ctk.CTkFrame(outer, fg_color="transparent")
        top_row.grid(row=1, column=0, sticky="ew", padx=50, pady=(10, 0))
        top_row.grid_columnconfigure(1, weight=1)

        # Readiness card
        readiness = self._compute_readiness(stats)
        r_card = ctk.CTkFrame(top_row, fg_color="#1a1a2e", corner_radius=16, width=200)
        r_card.grid(row=0, column=0, padx=(0, 16), sticky="nsew")
        r_card.grid_propagate(False)
        ctk.CTkLabel(r_card, text="Exam Readiness",
                     font=ctk.CTkFont(size=12), text_color="#666").pack(pady=(22, 4))
        color = "#4eff4e" if readiness >= 70 else "#ffaa33" if readiness >= 50 else "#ff5555"
        ctk.CTkLabel(r_card, text=f"{readiness:.0f}%",
                     font=ctk.CTkFont(size=46, weight="bold"),
                     text_color=color).pack()
        bar = ctk.CTkProgressBar(r_card, progress_color=color, fg_color="#2a2a45", height=8)
        bar.pack(padx=20, pady=(8, 18), fill="x")
        bar.set(readiness / 100)

        # Stat cards
        stat_grid = ctk.CTkFrame(top_row, fg_color="transparent")
        stat_grid.grid(row=0, column=1, sticky="ew")
        stat_grid.grid_columnconfigure((0, 1, 2), weight=1)

        stat_items = [
            ("Sessions", str(stats["total_sessions"]), "#5c9eff"),
            ("Avg Score", f"{stats['avg_score']:.1f}%", "#ccaa33"),
            ("Best Score", f"{stats['best_score']:.1f}%", "#33cc77"),
            ("Accuracy", f"{stats['accuracy']:.1f}%", "#cc33aa"),
            ("Qs Attempted", str(stats["total_attempts"]), "#cc5533"),
            ("Qs Correct", str(stats["total_correct"]), "#33cc77"),
        ]
        for i, (label, val, color) in enumerate(stat_items):
            r, c = divmod(i, 3)
            card = ctk.CTkFrame(stat_grid, fg_color="#1a1a2e", corner_radius=12)
            card.grid(row=r, column=c, padx=6, pady=6, sticky="ew")
            ctk.CTkLabel(card, text=label,
                         font=ctk.CTkFont(size=11), text_color="#555").pack(pady=(12, 2))
            ctk.CTkLabel(card, text=val,
                         font=ctk.CTkFont(size=20, weight="bold"),
                         text_color=color).pack(pady=(0, 12))

        # ── Domain mastery ────────────────────────────────────────────────
        ctk.CTkLabel(outer, text="Domain Mastery",
                     font=ctk.CTkFont(size=17, weight="bold"),
                     text_color="white").grid(
            row=2, column=0, sticky="w", padx=55, pady=(30, 10))

        dom_frame = ctk.CTkFrame(outer, fg_color="transparent")
        dom_frame.grid(row=3, column=0, sticky="ew", padx=50)
        dom_frame.grid_columnconfigure(0, weight=1)

        domain_data = {d["domain"]: d for d in stats.get("domain_stats", [])}
        all_domains = [
            "Security Principles", "BC/DR/IR",
            "Access Controls", "Network Security", "Security Operations",
        ]
        for ri, domain in enumerate(all_domains):
            data = domain_data.get(domain, {})
            mastery = float(data.get("mastery", 0.5)) * 100
            attempts = data.get("attempts", 0)
            correct = data.get("correct", 0)
            acc = (correct / attempts * 100) if attempts else 0
            color = _dc(domain)

            row_f = ctk.CTkFrame(dom_frame, fg_color="#1a1a2e", corner_radius=10)
            row_f.grid(row=ri, column=0, sticky="ew", pady=4)
            row_f.grid_columnconfigure(1, weight=1)

            ctk.CTkLabel(row_f, text=domain,
                         font=ctk.CTkFont(size=13), text_color="#ccc",
                         width=220, anchor="w").grid(
                row=0, column=0, padx=(16, 10), pady=12)

            prog = ctk.CTkProgressBar(row_f, height=10,
                                      fg_color="#252540", progress_color=color)
            prog.grid(row=0, column=1, sticky="ew", padx=(0, 10))
            prog.set(mastery / 100)

            ctk.CTkLabel(row_f,
                         text=f"{mastery:.0f}% mastery  ·  {attempts} attempts",
                         font=ctk.CTkFont(size=11), text_color="#555",
                         width=180, anchor="e").grid(
                row=0, column=2, padx=(4, 16), pady=12)

        # ── Recent sessions ───────────────────────────────────────────────
        ctk.CTkLabel(outer, text="Recent Sessions",
                     font=ctk.CTkFont(size=17, weight="bold"),
                     text_color="white").grid(
            row=4, column=0, sticky="w", padx=55, pady=(30, 10))

        if not sessions:
            ctk.CTkLabel(outer, text="No sessions yet — start your first practice!",
                         font=ctk.CTkFont(size=13), text_color="#555").grid(
                row=5, column=0, pady=20)
        else:
            sess_frame = ctk.CTkFrame(outer, fg_color="transparent")
            sess_frame.grid(row=5, column=0, sticky="ew", padx=50, pady=(0, 10))
            for col_i in range(min(3, len(sessions))):
                sess_frame.grid_columnconfigure(col_i, weight=1)

            for si, sess in enumerate(sessions[:6]):
                pct = sess.get("score_percent", 0)
                mode = _MODE_LABELS.get(sess.get("mode", ""), sess.get("mode", ""))
                total = sess.get("total_questions", 0)
                correct = sess.get("correct", 0)
                color = "#4eff4e" if pct >= 70 else "#ffaa33" if pct >= 50 else "#ff5555"

                row_n, col_n = divmod(si, 3)
                card = ctk.CTkFrame(sess_frame, fg_color="#1a1a2e", corner_radius=12)
                card.grid(row=row_n, column=col_n, padx=8, pady=8, sticky="ew")

                ctk.CTkLabel(card, text=mode,
                             font=ctk.CTkFont(size=11), text_color="#666").pack(pady=(14, 2))
                ctk.CTkLabel(card, text=f"{pct:.1f}%",
                             font=ctk.CTkFont(size=28, weight="bold"),
                             text_color=color).pack()
                ctk.CTkLabel(card, text=f"{correct}/{total} correct",
                             font=ctk.CTkFont(size=11), text_color="#555").pack(pady=(0, 14))

        # ── Quick start buttons ───────────────────────────────────────────
        btn_row = ctk.CTkFrame(outer, fg_color="transparent")
        btn_row.grid(row=6, column=0, pady=(20, 60))

        ctk.CTkButton(btn_row, text="🚀  Start Session",
                      font=ctk.CTkFont(size=13, weight="bold"),
                      fg_color="#3355cc", hover_color="#4466dd",
                      corner_radius=10, height=44, width=160,
                      command=lambda: self.mw.show_screen("start")).pack(
            side="left", padx=10)
        ctk.CTkButton(btn_row, text="📚  Domain Drill",
                      font=ctk.CTkFont(size=13),
                      fg_color="#1e1e35", hover_color="#2a2a45",
                      corner_radius=10, height=44, width=150,
                      command=lambda: self.mw.show_screen("drill")).pack(
            side="left", padx=10)
        ctk.CTkButton(btn_row, text="📊  Analytics",
                      font=ctk.CTkFont(size=13),
                      fg_color="#1e1e35", hover_color="#2a2a45",
                      corner_radius=10, height=44, width=150,
                      command=lambda: self.mw.show_screen("analytics")).pack(
            side="left", padx=10)

    def _compute_readiness(self, stats):
        if stats["total_sessions"] == 0:
            return 0
        recent = stats.get("recent_scores", [])
        if not recent:
            return 0
        recent_avg = sum(recent) / len(recent)
        all_avg = stats.get("avg_score", 0)
        # Weight recent more heavily
        readiness = recent_avg * 0.7 + all_avg * 0.3
        return min(100, readiness)

    def _readiness_label(self, stats):
        if stats["total_sessions"] == 0:
            return "Complete your first session to see your readiness score"
        r = self._compute_readiness(stats)
        if r >= 80:
            return "Looking exam-ready — keep the momentum!"
        if r >= 70:
            return "Above passing threshold — tighten your weak domains"
        if r >= 50:
            return "Building up — focus on your weak areas"
        return "Early stages — consistent daily practice will build your score fast"
