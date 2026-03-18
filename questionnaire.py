"""
questionnaire.py — PSS-style 10-question stress questionnaire.
Shows OpenCV gauge + bar chart after completion.
"""

from db import save_session
from utils import c, header, stress_label, label_color, progress_bar, print_advice
from viz import show_gauge, show_bar_chart

QUESTIONS = [
    ("In the last month, how often have you been upset because of something unexpected?",
     ["Never", "Almost never", "Sometimes", "Fairly often", "Very often"]),
    ("How often have you felt unable to control the important things in your life?",
     ["Never", "Almost never", "Sometimes", "Fairly often", "Very often"]),
    ("How often have you felt nervous and stressed?",
     ["Never", "Almost never", "Sometimes", "Fairly often", "Very often"]),
    ("How often have you felt difficulties were piling up so high you could not overcome them?",
     ["Never", "Almost never", "Sometimes", "Fairly often", "Very often"]),
    ("How often have you felt that things were going your way?",
     ["Very often", "Fairly often", "Sometimes", "Almost never", "Never"]),
    ("How often have you been able to control irritations in your life?",
     ["Very often", "Fairly often", "Sometimes", "Almost never", "Never"]),
    ("How often have you felt on top of things?",
     ["Very often", "Fairly often", "Sometimes", "Almost never", "Never"]),
    ("How often have you been angered because of things outside your control?",
     ["Never", "Almost never", "Sometimes", "Fairly often", "Very often"]),
    ("How often have you found it difficult to relax?",
     ["Never", "Almost never", "Sometimes", "Fairly often", "Very often"]),
    ("How often have you felt that you could not cope with all things you had to do?",
     ["Never", "Almost never", "Sometimes", "Fairly often", "Very often"]),
]

MAX_SCORE = len(QUESTIONS) * 4  # 40


def run_questionnaire():
    header("STRESS QUESTIONNAIRE  (PSS-style, 10 questions)")
    print(c("gray", "  Answer 0–4 by typing the option number.\n"))

    individual = []
    total = 0

    for i, (question, options) in enumerate(QUESTIONS, 1):
        print(c("bold", f"  Q{i}. {question}"))
        for idx, opt in enumerate(options):
            print(f"       {idx}  {opt}")
        while True:
            raw = input(c("cyan", "     Your answer [0-4]: ")).strip()
            if raw in {"0", "1", "2", "3", "4"}:
                v = int(raw)
                individual.append(v)
                total += v
                break
            print(c("red", "     Please enter a number between 0 and 4."))
        print()

    pct   = round(total / MAX_SCORE * 100, 1)
    level = stress_label(pct)
    col   = label_color(level)

    print(c("cyan", "  ─" * 28))
    print(f"  Raw score : {c('bold', str(total))} / {MAX_SCORE}")
    print(f"  Stress    : {progress_bar(pct)}")
    print(f"  Level     : {c(col, c('bold', level))}")
    print_advice(level)

    save_session("questionnaire", pct, level, f"Raw {total}/{MAX_SCORE}")

    print(c("gray", "\n  Opening OpenCV visualizations…"))
    show_gauge(pct, title="Questionnaire — Stress Level")
    show_bar_chart(individual, title="Per-Question Scores (0-4)")

    input(c("gray", "\n  [Press Enter to return to menu]"))
