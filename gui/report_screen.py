"""
Report screen — displayed after every session.
Shows score, domain breakdown, missed questions, and recommendations.
"""
import json
import customtkinter as ctk

PASS_THRESHOLD = 70.0

_DOMAIN_COLORS = {
    "Security Principles": "#3355cc",
    "BC/DR/IR": "#cc5533",
    "Access Controls": "#33cc77",
    "Network Security": "#cc33aa",
    "Security Operations": "#ccaa33",
}


def _domain_color(d):
    return _DOMAIN_COLORS.get(d, "#5566aa")


class ReportScreen(ctk.CTkFrame):
    def __init__(self, parent, db, main_window):
        super().__init__(parent, fg_color="#12121f")
        self.db = db
        self.mw = main_window
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

    def load_report(self, session_id, answers, mode):
        # Clear previous content
        for w in self.winfo_children():
            w.destroy()

        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent",
                                        scrollbar_button_color="#2a2a4e")
        scroll.grid(row=0, column=0, sticky="nsew")
        scroll.grid_columnconfigure(0, weight=1)

        session = next(
            (s for s in self.db.get_sessions(limit=5) if s["id"] == session_id), None)
        if not session:
            ctk.CTkLabel(scroll, text="Session data not found.",
                         text_color="#888").pack(pady=40)
            return

        total = session["total_questions"] or len(answers)
        correct = session["correct"]
        pct = session["score_percent"]
        passed = pct >= PASS_THRESHOLD

        # ── Hero banner ────────────────────────────────────────────────────
        banner = ctk.CTkFrame(scroll,
                              fg_color="#1a3a1a" if passed else "#3a1a1a",
                              corner_radius=18)
        banner.grid(row=0, column=0, sticky="ew", padx=50, pady=(40, 20))
        banner.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(banner,
                     text="✅  Practice Pass" if passed else "❌  Below Threshold",
                     font=ctk.CTkFont(size=15, weight="bold"),
                     text_color="#4eff4e" if passed else "#ff6666").grid(
            row=0, column=0, pady=(22, 4))

        ctk.CTkLabel(banner,
                     text=f"{pct:.1f}%",
                     font=ctk.CTkFont(size=56, weight="bold"),
                     text_color="#4eff4e" if passed else "#ff6666").grid(row=1, column=0)

        ctk.CTkLabel(banner,
                     text=f"{correct} correct out of {total} questions",
                     font=ctk.CTkFont(size=14), text_color="#aaa").grid(
            row=2, column=0, pady=(4, 22))

        # ── Stat cards row ─────────────────────────────────────────────────
        stats_row = ctk.CTkFrame(scroll, fg_color="transparent")
        stats_row.grid(row=1, column=0, sticky="ew", padx=50, pady=10)
        stats_row.grid_columnconfigure((0, 1, 2, 3), weight=1)

        dur = session.get("duration_seconds", 0)
        m, s = divmod(dur, 60)
        wrong = total - correct
        avg_time = (dur / total) if total > 0 else 0
        conf_correct = sum(
            1 for a in answers
            if a["is_correct"] and a.get("confidence") == "confident")
        conf_total = sum(
            1 for a in answers if a.get("confidence") == "confident")
        conf_acc = (conf_correct / conf_total * 100) if conf_total > 0 else 0

        for i, (label, value) in enumerate([
            ("⏱ Time", f"{m}:{s:02d}"),
            ("❌ Missed", str(wrong)),
            ("⚡ Avg/Q", f"{avg_time:.1f}s"),
            ("🎯 Confident Acc.", f"{conf_acc:.0f}%"),
        ]):
            card = ctk.CTkFrame(stats_row, fg_color="#1a1a2e", corner_radius=12)
            card.grid(row=0, column=i, padx=8, sticky="ew")
            ctk.CTkLabel(card, text=label,
                         font=ctk.CTkFont(size=11), text_color="#666").pack(pady=(14, 2))
            ctk.CTkLabel(card, text=value,
                         font=ctk.CTkFont(size=22, weight="bold"),
                         text_color="white").pack(pady=(0, 14))

        # ── Domain breakdown ───────────────────────────────────────────────
        ctk.CTkLabel(scroll, text="Domain Breakdown",
                     font=ctk.CTkFont(size=18, weight="bold"),
                     text_color="white").grid(
            row=2, column=0, sticky="w", padx=55, pady=(30, 10))

        breakdown = {}
        for a in answers:
            d = a["question"]["domain"]
            breakdown.setdefault(d, {"total": 0, "correct": 0})
            breakdown[d]["total"] += 1
            if a["is_correct"]:
                breakdown[d]["correct"] += 1

        dom_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        dom_frame.grid(row=3, column=0, sticky="ew", padx=50)
        dom_frame.grid_columnconfigure(0, weight=1)

        for row_i, (domain, data) in enumerate(breakdown.items()):
            t = data["total"]
            c = data["correct"]
            dp = (c / t * 100) if t > 0 else 0
            color = _domain_color(domain)

            row_frame = ctk.CTkFrame(dom_frame, fg_color="#1a1a2e",
                                     corner_radius=10)
            row_frame.grid(row=row_i, column=0, sticky="ew", pady=4)
            row_frame.grid_columnconfigure(1, weight=1)

            ctk.CTkLabel(row_frame, text=domain,
                         font=ctk.CTkFont(size=13), text_color="#ccc",
                         width=220, anchor="w").grid(
                row=0, column=0, padx=(16, 10), pady=10)

            bar = ctk.CTkProgressBar(row_frame, height=10,
                                     fg_color="#252540",
                                     progress_color=color)
            bar.grid(row=0, column=1, sticky="ew", padx=(0, 10))
            bar.set(dp / 100)

            ctk.CTkLabel(row_frame,
                         text=f"{dp:.0f}%  ({c}/{t})",
                         font=ctk.CTkFont(size=12, weight="bold"),
                         text_color=color, width=90, anchor="e").grid(
                row=0, column=2, padx=(4, 16), pady=10)

        # ── Missed questions ───────────────────────────────────────────────
        missed = [a for a in answers if not a["is_correct"]]
        if missed:
            ctk.CTkLabel(scroll, text=f"Missed Questions ({len(missed)})",
                         font=ctk.CTkFont(size=18, weight="bold"),
                         text_color="white").grid(
                row=4, column=0, sticky="w", padx=55, pady=(30, 10))

            missed_frame = ctk.CTkFrame(scroll, fg_color="transparent")
            missed_frame.grid(row=5, column=0, sticky="ew", padx=50)
            missed_frame.grid_columnconfigure(0, weight=1)

            for mi, a in enumerate(missed[:25]):
                q = a["question"]
                item = ctk.CTkFrame(missed_frame, fg_color="#1a1a2e",
                                    corner_radius=10)
                item.grid(row=mi, column=0, sticky="ew", pady=5)
                item.grid_columnconfigure(0, weight=1)

                choices = {
                    "A": q.get("choice_a", ""), "B": q.get("choice_b", ""),
                    "C": q.get("choice_c", ""), "D": q.get("choice_d", ""),
                }
                your = a.get("user_answer", "?")
                right = a.get("correct_answer", q.get("correct_answer", "?"))

                ctk.CTkLabel(item, text=f"❌  {q['question_text']}",
                             font=ctk.CTkFont(size=13), text_color="#dd8888",
                             wraplength=800, justify="left", anchor="w").grid(
                    row=0, column=0, sticky="ew", padx=16, pady=(14, 4))

                summary = (
                    f"Your answer: {your}) {choices.get(your, '?')}   |   "
                    f"Correct: {right}) {choices.get(right, '?')}"
                )
                ctk.CTkLabel(item, text=summary,
                             font=ctk.CTkFont(size=11), text_color="#777",
                             wraplength=800, justify="left", anchor="w").grid(
                    row=1, column=0, sticky="ew", padx=16, pady=(0, 4))

                ctk.CTkLabel(item, text=f"💡 {q.get('explanation', '')}",
                             font=ctk.CTkFont(size=12), text_color="#88aa88",
                             wraplength=800, justify="left", anchor="w").grid(
                    row=2, column=0, sticky="ew", padx=16, pady=(4, 14))

        # ── Recommendations ────────────────────────────────────────────────
        rec_text = self._make_recommendations(pct, breakdown)
        rec_frame = ctk.CTkFrame(scroll, fg_color="#111828", corner_radius=14)
        rec_frame.grid(row=6, column=0, sticky="ew", padx=50, pady=25)
        ctk.CTkLabel(rec_frame, text="📋  Recommendations",
                     font=ctk.CTkFont(size=14, weight="bold"),
                     text_color="#5c9eff").pack(anchor="w", padx=20, pady=(16, 4))
        ctk.CTkLabel(rec_frame, text=rec_text,
                     font=ctk.CTkFont(size=12), text_color="#aaa",
                     wraplength=860, justify="left").pack(
            anchor="w", padx=20, pady=(0, 16))

        # ── Action buttons ─────────────────────────────────────────────────
        btn_row = ctk.CTkFrame(scroll, fg_color="transparent")
        btn_row.grid(row=7, column=0, pady=(10, 60))

        ctk.CTkButton(btn_row, text="🚀  New Session",
                      font=ctk.CTkFont(size=13, weight="bold"),
                      fg_color="#3355cc", hover_color="#4466dd",
                      corner_radius=10, height=44, width=170,
                      command=lambda: self.mw.show_screen("start")).pack(
            side="left", padx=10)

        ctk.CTkButton(btn_row, text="🏠  Dashboard",
                      font=ctk.CTkFont(size=13),
                      fg_color="#1e1e35", hover_color="#2a2a45",
                      corner_radius=10, height=44, width=150,
                      command=lambda: self.mw.show_screen("dashboard")).pack(
            side="left", padx=10)

        ctk.CTkButton(btn_row, text="📊  Analytics",
                      font=ctk.CTkFont(size=13),
                      fg_color="#1e1e35", hover_color="#2a2a45",
                      corner_radius=10, height=44, width=150,
                      command=lambda: self.mw.show_screen("analytics")).pack(
            side="left", padx=10)

    def _make_recommendations(self, pct, breakdown):
        lines = []
        if pct >= 85:
            lines.append("Strong performance — you're well-prepared in most areas.")
        elif pct >= 70:
            lines.append("You're tracking above the passing threshold. Keep refining weak spots.")
        else:
            lines.append("Focus on consistent daily practice to build your baseline above 70%.")

        # Weakest domain
        if breakdown:
            worst = min(breakdown.items(),
                        key=lambda x: (x[1]["correct"] / x[1]["total"])
                        if x[1]["total"] else 0)
            d, data = worst
            dp = (data["correct"] / data["total"] * 100) if data["total"] else 0
            if dp < 70:
                lines.append(
                    f"Priority review: {d} ({dp:.0f}%) — use Domain Drill to target this area.")

        lines.append(
            "Tip: Use the Weak Areas session to surface questions you've missed most.")
        return "\n".join(f"• {l}" for l in lines)

    def refresh(self, **kwargs):
        pass
