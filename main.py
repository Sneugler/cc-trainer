"""
CC Trainer — ISC2 CC Practice Simulator
Practice trainer only. Not an official ISC2 product.
Questions are original and CC-outline-aligned, not real exam items.
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def check_deps():
    missing = []
    for pkg in ["customtkinter", "matplotlib", "PIL"]:
        try:
            __import__(pkg)
        except ImportError:
            missing.append(pkg if pkg != "PIL" else "Pillow")
    if missing:
        print(f"Installing: {', '.join(missing)}")
        os.system(f"{sys.executable} -m pip install {' '.join(missing)} -q")


def main():
    check_deps()

    import customtkinter as ctk
    from db.database import Database
    from gui.main_window import MainWindow

    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")

    db = Database()
    db.initialize()

    app = MainWindow(db)
    app.mainloop()


if __name__ == "__main__":
    main()
