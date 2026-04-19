"""
Analytics screen — score trend chart, domain performance bar chart, subtopic breakdown.
Uses matplotlib embedded in customtkinter via FigureCanvasTkAgg.
"""
import customtkinter as ctk

_DOMAIN_COLORS = {
    "Security Principles": "#3355cc",
    "BC/DR/IR":            "#cc5533",
    "Access Controls":     "#33cc77",
    "Network Security":    "#cc33aa",
    "Security Operations": "#ccaa33",
}


class AnalyticsScreen(ctk.CTkFrame):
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
        subtopic_stats = self.db.get_subtopic_stats()
        sessions = self.db.get_sessions(limit=20)

        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent",
                                        scrollbar_button_color="#2a2a4e")
        scroll.grid(row=0, column=0, sticky="nsew")
        scroll.grid_columnconfigure(0, weight=1)

        # Header
        ctk.CTkLabel(scroll, text="Analytics",
                     font=ctk.CTkFont(size=28, weight="bold"),
                     text_color="white").grid(
            row=0, column=0, sticky="w", padx=50, pady=(40, 4))
        ctk.CTkLabel(scroll,
                     text=f"{stats['total_sessions']} sessions  ·  "
                          f"{stats['total_attempts']} questions attempted  ·  "
                          f"{stats['accuracy']:.1f}% overall accuracy",
                     font=ctk.CTkFont(size=13), text_color="#555").grid(
            row=1, column=0, sticky="w", padx=50, pady=(0, 20))

        # ── Score trend ───────────────────────────────────────────────────
        if sessions:
            self._score_trend_section(scroll, sessions, row=2)
        else:
            ctk.CTkLabel(scroll,
                         text="Complete some sessions to see your score trend here.",
                         font=ctk.CTkFont(size=13), text_color="#555").grid(
                row=2, column=0, padx=50, pady=20)

        # ── Domain performance ────────────────────────────────────────────
        self._domain_section(scroll, stats, row=3)

        # ── Subtopic breakdown ────────────────────────────────────────────
        if subtopic_stats:
            self._subtopic_section(scroll, subtopic_stats, row=4)

        # ── Most missed ───────────────────────────────────────────────────
        self._missed_section(scroll, row=5)

    def _score_trend_section(self, parent, sessions, row):
        try:
            import matplotlib
            matplotlib.use("Agg")
            import matplotlib.pyplot as plt
            from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

            scores = [s["score_percent"] for s in reversed(sessions)]
            xs = list(range(1, len(scores) + 1))

            fig, ax = plt.subplots(figsize=(9, 3))
            fig.patch.set_facecolor("#1a1a2e")
            ax.set_facecolor("#12121f")

            ax.plot(xs, scores, color="#5c9eff", linewidth=2.5,
                    marker="o", markersize=5)
            ax.axhline(70, color="#ff5555", linestyle="--",
                       linewidth=1, alpha=0.7, label="70% threshold")
            ax.fill_between(xs, scores, 70,
                            where=[s >= 70 for s in scores],
                            alpha=0.15, color="#4eff4e")
            ax.fill_between(xs, scores, 70,
                            where=[s < 70 for s in scores],
                            alpha=0.15, color="#ff5555")
            ax.set_ylim(0, 105)
            ax.set_xlabel("Session", color="#888", fontsize=10)
            ax.set_ylabel("Score %", color="#888", fontsize=10)
            ax.set_title("Score Trend", color="#ccc", fontsize=13, pad=10)
            ax.tick_params(colors="#666")
            for spine in ax.spines.values():
                spine.set_color("#2a2a4a")
            ax.legend(facecolor="#1a1a2e", edgecolor="#333",
                      labelcolor="#888", fontsize=9)

            fig.tight_layout()

            container = ctk.CTkFrame(parent, fg_color="#1a1a2e", corner_radius=14)
            container.grid(row=row, column=0, sticky="ew",
                           padx=50, pady=(10, 20))
            canvas = FigureCanvasTkAgg(fig, master=container)
            canvas.draw()
            canvas.get_tk_widget().pack(padx=16, pady=16, fill="both")
            plt.close(fig)

        except ImportError:
            # Fallback: text-based trend
            ctk.CTkLabel(parent,
                         text="Install matplotlib for charts: pip install matplotlib",
                         font=ctk.CTkFont(size=12), text_color="#666").grid(
                row=row, column=0, padx=50, pady=20)

    def _domain_section(self, parent, stats, row):
        ctk.CTkLabel(parent, text="Domain Performance",
                     font=ctk.CTkFont(size=17, weight="bold"),
                     text_color="white").grid(
            row=row, column=0, sticky="w", padx=55, pady=(10, 10))

        dom_frame = ctk.CTkFrame(parent, fg_color="transparent")
        dom_frame.grid(row=row, column=0, sticky="ew", padx=50, pady=(50, 0))
        dom_frame.grid_columnconfigure(0, weight=1)

        domain_map = {d["domain"]: d for d in stats.get("domain_stats", [])}
        all_domains = [
            "Security Principles", "BC/DR/IR",
            "Access Controls", "Network Security", "Security Operations",
        ]

        for ri, domain in enumerate(all_domains):
            data = domain_map.get(domain, {})
            attempts = data.get("attempts", 0)
            correct = data.get("correct", 0)
            mastery = float(data.get("mastery", 0.5)) * 100
            acc = (correct / attempts * 100) if attempts else 0
            color = _DOMAIN_COLORS.get(domain, "#5566aa")

            row_f = ctk.CTkFrame(dom_frame, fg_color="#1a1a2e", corner_radius=10)
            row_f.grid(row=ri, column=0, sticky="ew", pady=4)
            row_f.grid_columnconfigure(1, weight=1)

            ctk.CTkLabel(row_f, text=domain,
                         font=ctk.CTkFont(size=13), text_color="#ccc",
                         width=220, anchor="w").grid(
                row=0, column=0, padx=(16, 10), pady=10, rowspan=2)

            acc_bar = ctk.CTkProgressBar(row_f, height=7,
                                         fg_color="#252540", progress_color=color)
            acc_bar.grid(row=0, column=1, sticky="ew", padx=(0, 10), pady=(10, 2))
            acc_bar.set(acc / 100)

            ctk.CTkLabel(row_f,
                         text=f"Acc: {acc:.0f}%  |  Mastery: {mastery:.0f}%  |  Attempts: {attempts}",
                         font=ctk.CTkFont(size=10), text_color="#555").grid(
                row=1, column=1, sticky="w", padx=(0, 10), pady=(0, 10))

            ctk.CTkLabel(row_f,
                         text=f"{correct}/{attempts}",
                         font=ctk.CTkFont(size=12, weight="bold"),
                         text_color=color, width=80, anchor="e").grid(
                row=0, column=2, padx=(4, 16), pady=10, rowspan=2)

    def _subtopic_section(self, parent, subtopic_stats, row):
        ctk.CTkLabel(parent, text="Weakest Subtopics",
                     font=ctk.CTkFont(size=17, weight="bold"),
                     text_color="white").grid(
            row=row, column=0, sticky="w", padx=55, pady=(30, 10))

        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.grid(row=row, column=0, sticky="ew", padx=50, pady=(50, 0))
        frame.grid_columnconfigure(0, weight=1)

        # Show bottom 10 by mastery
        worst = sorted(subtopic_stats, key=lambda x: x.get("mastery", 1))[:10]
        for i, item in enumerate(worst):
            attempts = item.get("attempts", 0)
            correct = item.get("correct", 0)
            acc = (correct / attempts * 100) if attempts else 0
            color = _DOMAIN_COLORS.get(item["domain"], "#5566aa")

            row_f = ctk.CTkFrame(frame, fg_color="#1a1a2e", corner_radius=8)
            row_f.grid(row=i, column=0, sticky="ew", pady=3)
            row_f.grid_columnconfigure(1, weight=1)

            ctk.CTkLabel(row_f,
                         text=f"{item['subtopic']}",
                         font=ctk.CTkFont(size=12), text_color="#bbb",
                         anchor="w").grid(row=0, column=0, padx=(14, 8), pady=8)

            ctk.CTkLabel(row_f,
                         text=f"({item['domain']})",
                         font=ctk.CTkFont(size=10), text_color="#555",
                         anchor="w").grid(row=0, column=1, sticky="w", pady=8)

            bar = ctk.CTkProgressBar(row_f, height=6,
                                     fg_color="#252540", progress_color=color,
                                     width=120)
            bar.grid(row=0, column=2, padx=8, pady=8)
            bar.set(acc / 100)

            ctk.CTkLabel(row_f,
                         text=f"{acc:.0f}%",
                         font=ctk.CTkFont(size=11, weight="bold"),
                         text_color=color, width=45).grid(
                row=0, column=3, padx=(4, 14), pady=8)

    def _missed_section(self, parent, row):
        missed = self.db.get_missed_questions(limit=8)
        if not missed:
            return

        ctk.CTkLabel(parent, text="Needs Review",
                     font=ctk.CTkFont(size=17, weight="bold"),
                     text_color="white").grid(
            row=row, column=0, sticky="w", padx=55, pady=(30, 10))

        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.grid(row=row, column=0, sticky="ew", padx=50, pady=(50, 50))
        frame.grid_columnconfigure(0, weight=1)

        for i, q in enumerate(missed):
            color = _DOMAIN_COLORS.get(q["domain"], "#5566aa")
            row_f = ctk.CTkFrame(frame, fg_color="#1a1a2e", corner_radius=8)
            row_f.grid(row=i, column=0, sticky="ew", pady=3)
            row_f.grid_columnconfigure(0, weight=1)

            text = q["question_text"]
            if len(text) > 120:
                text = text[:117] + "…"

            ctk.CTkLabel(row_f, text=text,
                         font=ctk.CTkFont(size=12), text_color="#aaa",
                         wraplength=700, justify="left", anchor="w").grid(
                row=0, column=0, sticky="ew", padx=(14, 8), pady=(10, 2))

            ctk.CTkLabel(row_f,
                         text=f"{q['domain']}  ·  wrong {q['times_wrong']}x  ·  mastery {q['mastery_score']:.0%}",
                         font=ctk.CTkFont(size=10), text_color=color).grid(
                row=1, column=0, sticky="w", padx=(14, 8), pady=(0, 10))
