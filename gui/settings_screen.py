"""
Settings screen — reset stats, import questions, app info.
"""
import os
import json
import customtkinter as ctk


class SettingsScreen(ctk.CTkFrame):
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

        ctk.CTkLabel(scroll, text="Settings",
                     font=ctk.CTkFont(size=28, weight="bold"),
                     text_color="white").grid(
            row=0, column=0, sticky="w", padx=50, pady=(40, 30))

        # ── Question bank info ────────────────────────────────────────────
        q_count = self.db.get_question_count()
        info_card = ctk.CTkFrame(scroll, fg_color="#1a1a2e", corner_radius=14)
        info_card.grid(row=1, column=0, sticky="ew", padx=50, pady=(0, 20))
        info_card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(info_card, text="📚  Question Bank",
                     font=ctk.CTkFont(size=15, weight="bold"),
                     text_color="white").grid(
            row=0, column=0, sticky="w", padx=22, pady=(20, 4))
        ctk.CTkLabel(info_card,
                     text=f"{q_count} original questions loaded · All 5 CC domains covered",
                     font=ctk.CTkFont(size=12), text_color="#666").grid(
            row=1, column=0, sticky="w", padx=22, pady=(0, 20))

        # ── Import questions ──────────────────────────────────────────────
        import_card = ctk.CTkFrame(scroll, fg_color="#1a1a2e", corner_radius=14)
        import_card.grid(row=2, column=0, sticky="ew", padx=50, pady=(0, 20))
        import_card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(import_card, text="📥  Import Questions (JSON)",
                     font=ctk.CTkFont(size=15, weight="bold"),
                     text_color="white").grid(
            row=0, column=0, sticky="w", padx=22, pady=(20, 4))
        ctk.CTkLabel(import_card,
                     text="Import a JSON file with additional questions. "
                          "Each question must have: id, domain, subtopic, difficulty, "
                          "question_text, choice_a/b/c/d, correct_answer, explanation.",
                     font=ctk.CTkFont(size=12), text_color="#666",
                     wraplength=700, justify="left").grid(
            row=1, column=0, sticky="w", padx=22, pady=(0, 12))

        self.import_status = ctk.CTkLabel(import_card, text="",
                                          font=ctk.CTkFont(size=12),
                                          text_color="#88cc88")
        self.import_status.grid(row=2, column=0, sticky="w", padx=22)

        ctk.CTkButton(import_card, text="Choose JSON File…",
                      font=ctk.CTkFont(size=13),
                      fg_color="#3355cc", hover_color="#4466dd",
                      corner_radius=10, height=40, width=180,
                      command=self._import_json).grid(
            row=3, column=0, padx=22, pady=(8, 20), sticky="w")

        # ── Course notes import ───────────────────────────────────────────
        notes_card = ctk.CTkFrame(scroll, fg_color="#1a1a2e", corner_radius=14)
        notes_card.grid(row=3, column=0, sticky="ew", padx=50, pady=(0, 20))
        notes_card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(notes_card, text="📝  Import Course Notes (TXT)",
                     font=ctk.CTkFont(size=15, weight="bold"),
                     text_color="white").grid(
            row=0, column=0, sticky="w", padx=22, pady=(20, 4))
        ctk.CTkLabel(notes_card,
                     text="Paste or import TXT notes. The app will scan for CC keywords "
                          "and show you coverage across all 5 domains.",
                     font=ctk.CTkFont(size=12), text_color="#666",
                     wraplength=700, justify="left").grid(
            row=1, column=0, sticky="w", padx=22, pady=(0, 12))

        self.notes_box = ctk.CTkTextbox(notes_card, height=120,
                                        fg_color="#12121f", text_color="#ccc",
                                        font=ctk.CTkFont(size=12))
        self.notes_box.grid(row=2, column=0, sticky="ew", padx=22, pady=(0, 10))
        self.notes_box.insert("end", "Paste your course notes here and click Analyze…")

        self.notes_result = ctk.CTkLabel(notes_card, text="",
                                          font=ctk.CTkFont(size=12),
                                          text_color="#aaa",
                                          wraplength=700, justify="left")
        self.notes_result.grid(row=3, column=0, sticky="w", padx=22)

        ctk.CTkButton(notes_card, text="Analyze Coverage",
                      font=ctk.CTkFont(size=13),
                      fg_color="#1e3a1e", hover_color="#2a4a2a",
                      border_color="#33cc77", border_width=1,
                      corner_radius=10, height=40, width=180,
                      command=self._analyze_notes).grid(
            row=4, column=0, padx=22, pady=(8, 20), sticky="w")

        # ── Reset stats ───────────────────────────────────────────────────
        reset_card = ctk.CTkFrame(scroll, fg_color="#1a1a2e", corner_radius=14)
        reset_card.grid(row=4, column=0, sticky="ew", padx=50, pady=(0, 20))
        reset_card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(reset_card, text="⚠️  Reset Question Statistics",
                     font=ctk.CTkFont(size=15, weight="bold"),
                     text_color="#ffaa33").grid(
            row=0, column=0, sticky="w", padx=22, pady=(20, 4))
        ctk.CTkLabel(reset_card,
                     text="Resets mastery scores, times_correct, and times_wrong for all questions. "
                          "Session history is preserved.",
                     font=ctk.CTkFont(size=12), text_color="#666",
                     wraplength=700, justify="left").grid(
            row=1, column=0, sticky="w", padx=22, pady=(0, 12))

        self.reset_btn = ctk.CTkButton(reset_card, text="Reset Question Stats",
                                       font=ctk.CTkFont(size=13),
                                       fg_color="#3a1a1a", hover_color="#4a2a2a",
                                       border_color="#cc5533", border_width=1,
                                       text_color="#ff8866",
                                       corner_radius=10, height=40, width=180,
                                       command=self._confirm_reset)
        self.reset_btn.grid(row=2, column=0, padx=22, pady=(0, 20), sticky="w")

        # ── About ─────────────────────────────────────────────────────────
        about_card = ctk.CTkFrame(scroll, fg_color="#111", corner_radius=14)
        about_card.grid(row=5, column=0, sticky="ew", padx=50, pady=(0, 60))

        ctk.CTkLabel(about_card,
                     text="CC Trainer  v1.0\n\n"
                          "ISC2 CC-style practice trainer based on the public exam outline.\n"
                          "This is NOT an official ISC2 product.\n"
                          "Questions are original and for practice only.\n\n"
                          "All 5 CC domains · CAT-style simulation · Adaptive engine · "
                          "Spaced repetition · Analytics",
                     font=ctk.CTkFont(size=12),
                     text_color="#444",
                     justify="left").grid(padx=22, pady=22, sticky="w")

    def _import_json(self):
        try:
            import tkinter.filedialog as fd
            path = fd.askopenfilename(
                title="Select question JSON file",
                filetypes=[("JSON files", "*.json"), ("All files", "*.*")])
            if not path:
                return

            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)

            if not isinstance(data, list):
                self.import_status.configure(
                    text="❌ Expected a JSON array of question objects.",
                    text_color="#ff6666")
                return

            # Basic validation
            required = {"id", "domain", "subtopic", "question_text",
                        "choice_a", "choice_b", "choice_c", "choice_d",
                        "correct_answer", "explanation"}
            invalid = [q.get("id", f"#{i}") for i, q in enumerate(data)
                       if not required.issubset(q.keys())]
            valid = [q for q in data if required.issubset(q.keys())]

            for q in valid:
                q.setdefault("difficulty", 2)
                q.setdefault("is_scenario", 0)
                q.setdefault("tags", "[]")
                q.setdefault("source_alignment", "user_import")

            count = self.db.import_questions(valid)
            msg = f"✅ Imported {count} questions."
            if invalid:
                msg += f" Skipped {len(invalid)} (missing required fields)."
            self.import_status.configure(text=msg, text_color="#88cc88")

        except Exception as e:
            self.import_status.configure(
                text=f"❌ Error: {e}", text_color="#ff6666")

    def _analyze_notes(self):
        text = self.notes_box.get("1.0", "end").strip()
        if not text or text.startswith("Paste your course"):
            self.notes_result.configure(text="Paste your notes first.")
            return

        keywords = {
            "Security Principles": [
                "CIA", "confidentiality", "integrity", "availability",
                "risk", "threat", "vulnerability", "control", "policy",
                "governance", "ethics", "encryption", "authentication",
                "authorization", "non-repudiation", "defense in depth",
                "least privilege", "classification", "privacy",
            ],
            "BC/DR/IR": [
                "BCP", "business continuity", "disaster recovery", "DR",
                "incident response", "BIA", "RTO", "RPO", "hot site",
                "cold site", "warm site", "IR", "containment", "eradication",
                "lessons learned",
            ],
            "Access Controls": [
                "DAC", "MAC", "RBAC", "MFA", "biometric", "SSO",
                "access control", "authentication factor", "tailgating",
                "mantrap", "ACL", "provisioning", "privilege", "need to know",
            ],
            "Network Security": [
                "firewall", "IDS", "IPS", "VPN", "TLS", "SSL", "DMZ",
                "VLAN", "WPA", "wireless", "DDoS", "phishing", "DNS",
                "packet", "network", "stateful", "proxy",
            ],
            "Security Operations": [
                "SIEM", "malware", "ransomware", "trojan", "vulnerability scan",
                "patch", "change management", "baseline", "log", "monitoring",
                "data destruction", "zero-day", "social engineering", "vishing",
                "data at rest", "data in transit", "data in use",
            ],
        }

        text_lower = text.lower()
        scores = {}
        for domain, kws in keywords.items():
            hits = sum(text_lower.count(kw.lower()) for kw in kws)
            scores[domain] = hits

        total_hits = sum(scores.values()) or 1
        lines = ["Coverage detected in your notes:\n"]
        for domain, hits in sorted(scores.items(), key=lambda x: -x[1]):
            pct = hits / total_hits * 100
            bar = "█" * int(pct / 5) + "░" * (20 - int(pct / 5))
            lines.append(f"{domain[:22]:<23} {bar}  {pct:.0f}%  ({hits} hits)")

        if max(scores.values()) == 0:
            lines.append("\nNo CC keywords detected. Make sure your notes cover CC topics.")

        self.notes_result.configure(text="\n".join(lines),
                                     font=ctk.CTkFont(family="Courier", size=11))

    def _confirm_reset(self):
        self.reset_btn.configure(text="Click again to confirm",
                                  fg_color="#5a2a2a")
        self.reset_btn.configure(command=self._do_reset)

    def _do_reset(self):
        self.db.reset_question_stats()
        self.reset_btn.configure(text="✅ Stats Reset",
                                  state="disabled",
                                  fg_color="#1a3a1a",
                                  text_color="#4eff4e")

    def refresh(self, **kwargs):
        pass
