"""
main.py — Stress Detector entry point
Run: python main.py
"""

import sys
from db import init_db
from questionnaire import run_questionnaire
from journal import run_journal
from history import run_history
from camera import run_camera

COLORS = {
    "reset":   "\033[0m",
    "bold":    "\033[1m",
    "cyan":    "\033[96m",
    "green":   "\033[92m",
    "yellow":  "\033[93m",
    "red":     "\033[91m",
    "magenta": "\033[95m",
    "gray":    "\033[90m",
}

def c(color, text):
    return f"{COLORS.get(color,'')}{text}{COLORS['reset']}"

def header(title):
    print()
    print(c("cyan", "━" * 56))
    print(c("bold", f"  {title}"))
    print(c("cyan", "━" * 56))

MENU = [
    ("1", "Stress Questionnaire     (10 questions + OpenCV gauge)"),
    ("2", "Journal / Text Analyser  (keyword scan + OpenCV heatmap)"),
    ("3", "Session History & Stats  (SQL + OpenCV trend chart)"),
    ("4", "Live Camera Analyzer     (face detection + real-time HUD)"),
    ("q", "Quit"),
]

def main():
    init_db()
    while True:
        header("STRESS DETECTOR  —  Python + SQLite + OpenCV")
        for key, label in MENU:
            print(f"    {c('cyan', key)}  {label}")
        print()
        choice = input(c("bold", "  Choose an option: ")).strip().lower()
        if choice == "q":
            print(c("green", "\n  Take care of yourself. Goodbye!\n"))
            sys.exit(0)
        elif choice == "1":
            run_questionnaire()
        elif choice == "2":
            run_journal()
        elif choice == "3":
            run_history()
        elif choice == "4":
            run_camera()
        else:
            print(c("red", "  Invalid choice — please try again."))

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(c("green", "\n\n  Interrupted. Take care!\n"))
        sys.exit(0)
