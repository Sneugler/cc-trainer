"""
Main window — sidebar nav + content area frame switcher.
"""
import customtkinter as ctk

from gui.dashboard import DashboardScreen
from gui.quiz_screen import QuizScreen
from gui.report_screen import ReportScreen
from gui.analytics_screen import AnalyticsScreen
from gui.drill_screen import DrillScreen
from gui.settings_screen import SettingsScreen
from gui.session_picker import SessionPickerScreen


SIDEBAR_BG = "#0f0f1e"
CONTENT_BG = "#12121f"


class MainWindow(ctk.CTk):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.title("CC Trainer — ISC2 CC Practice Simulator")
        self.geometry("1260x800")
        self.minsize(1050, 700)
        self.configure(fg_color=CONTENT_BG)

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._build_sidebar()
        self._build_content()
        self._init_screens()
        self.show_screen("dashboard")

    # ── Layout ────────────────────────────────────────────────────────────────

    def _build_sidebar(self):
        self.sidebar = ctk.CTkFrame(self, width=210, corner_radius=0,
                                    fg_color=SIDEBAR_BG)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)
        self.sidebar.grid_rowconfigure(10, weight=1)

        # Logo area
        logo_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        logo_frame.grid(row=0, column=0, padx=20, pady=(28, 0), sticky="ew")

        ctk.CTkLabel(logo_frame, text="⚡ CC Trainer",
                     font=ctk.CTkFont(size=21, weight="bold"),
                     text_color="#5c9eff").pack(anchor="w")
        ctk.CTkLabel(logo_frame, text="ISC2 CC Practice Simulator",
                     font=ctk.CTkFont(size=10),
                     text_color="#555").pack(anchor="w")

        ctk.CTkFrame(self.sidebar, height=1, fg_color="#222").grid(
            row=1, column=0, sticky="ew", padx=15, pady=20)

        # Nav items: (label, screen_key, emoji)
        nav_items = [
            ("🏠  Dashboard", "dashboard"),
            ("🚀  Start Session", "start"),
            ("📚  Domain Drill", "drill"),
            ("📊  Analytics", "analytics"),
            ("⚙️  Settings", "settings"),
        ]

        self.nav_buttons = {}
        for i, (label, key) in enumerate(nav_items):
            btn = ctk.CTkButton(
                self.sidebar, text=label, anchor="w",
                font=ctk.CTkFont(size=13),
                fg_color="transparent",
                text_color="#9999bb",
                hover_color="#1e1e38",
                corner_radius=10,
                height=44,
                command=lambda k=key: self.show_screen(k),
            )
            btn.grid(row=i + 2, column=0, padx=10, pady=2, sticky="ew")
            self.nav_buttons[key] = btn

        # Disclaimer at bottom
        ctk.CTkLabel(
            self.sidebar,
            text="Practice trainer only.\nNot an official ISC2 product.\nAll questions are original.",
            font=ctk.CTkFont(size=9),
            text_color="#333",
            wraplength=170,
            justify="center",
        ).grid(row=11, column=0, padx=10, pady=20)

    def _build_content(self):
        self.content = ctk.CTkFrame(self, corner_radius=0, fg_color=CONTENT_BG)
        self.content.grid(row=0, column=1, sticky="nsew")
        self.content.grid_columnconfigure(0, weight=1)
        self.content.grid_rowconfigure(0, weight=1)

    def _init_screens(self):
        self.screens = {}
        screen_classes = {
            "dashboard": DashboardScreen,
            "start": SessionPickerScreen,
            "drill": DrillScreen,
            "analytics": AnalyticsScreen,
            "settings": SettingsScreen,
        }
        for key, cls in screen_classes.items():
            self.screens[key] = cls(self.content, self.db, self)
            self.screens[key].grid(row=0, column=0, sticky="nsew")

        # Quiz and report screens are special (reused)
        self.screens["quiz"] = QuizScreen(self.content, self.db, self)
        self.screens["quiz"].grid(row=0, column=0, sticky="nsew")

        self.screens["report"] = ReportScreen(self.content, self.db, self)
        self.screens["report"].grid(row=0, column=0, sticky="nsew")

    # ── Navigation ────────────────────────────────────────────────────────────

    def show_screen(self, name, **kwargs):
        # Highlight active nav button
        nav_keys = {"dashboard", "start", "drill", "analytics", "settings"}
        for key, btn in self.nav_buttons.items():
            if key == name:
                btn.configure(fg_color="#1e2a50", text_color="white")
            else:
                btn.configure(fg_color="transparent", text_color="#9999bb")

        screen = self.screens.get(name)
        if screen:
            if hasattr(screen, "refresh"):
                screen.refresh(**kwargs)
            screen.tkraise()

    def start_session(self, mode, questions, session_id):
        """Called by SessionPickerScreen to launch quiz."""
        self.screens["quiz"].setup(mode, questions, session_id)
        self.screens["quiz"].tkraise()

    def show_report(self, session_id, answers, mode):
        """Called by QuizScreen when session finishes."""
        self.screens["report"].load_report(session_id, answers, mode)
        self.screens["report"].tkraise()
