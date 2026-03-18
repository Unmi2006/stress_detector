"""
journal.py — Stress analysis of free-form journal text.
Uses weighted keyword matching + OpenCV heatmap card.
"""

import re
from db import save_session
from utils import c, header, stress_label, label_color, progress_bar, print_advice
from viz import show_gauge, show_keyword_heatmap

STRESS_TERMS = {
    3: [
        r"\bpanic\b", r"\bcannot cope\b", r"\bcan't cope\b",
        r"\bbreakdown\b", r"\bhopeless\b", r"\bexhausted\b",
        r"\bburnt? out\b", r"\bno sleep\b", r"\bnightmare\b",
    ],
    2: [
        r"\banxious\b", r"\bworried?\b", r"\btense\b", r"\bstressed?\b",
        r"\boverwhelmed\b", r"\bfrustrated?\b", r"\bpressure\b",
        r"\bdeadline\b", r"\bstruggling\b", r"\bdread\b",
        r"\birritab\w*\b", r"\brestless\b", r"\binsomnia\b",
        r"\bheadache\b", r"\bnervous\b",
    ],
    1: [
        r"\btired\b", r"\bbusy\b", r"\bworry\b", r"\bsad\b",
        r"\bunhappy\b", r"\bconcerned?\b", r"\buncomfortab\w*\b",
        r"\bdiscomfort\b", r"\bdifficult\b", r"\bchallenge\b",
        r"\bhard\b", r"\bdown\b",
    ],
}

CALM_TERMS = [
    r"\brelaxed?\b", r"\bcalm\b", r"\bpeaceful\b", r"\bhappy\b",
    r"\bjoyful\b", r"\bgreat\b", r"\bwonderful\b", r"\bexcited\b",
    r"\bfine\b", r"\bthankful\b", r"\bgrateful\b",
]

MAX_J_SCORE = 20


def analyse_journal(text: str):
    text_l = text.lower()
    raw    = 0
    hits   = []

    for weight, patterns in STRESS_TERMS.items():
        for pat in patterns:
            m = re.findall(pat, text_l)
            if m:
                raw += weight * len(m)
                hits.append((weight, m[0].replace("\\b", "").strip(), len(m)))

    calm_hits = []
    for pat in CALM_TERMS:
        m = re.findall(pat, text_l)
        if m:
            raw = max(0, raw - len(m))
            calm_hits.append(m[0].replace("\\b", "").strip())

    pct   = min(round(raw / MAX_J_SCORE * 100, 1), 100)
    level = stress_label(pct)
    return pct, level, hits, calm_hits


def run_journal():
    header("JOURNAL / TEXT STRESS ANALYSER")
    print(c("gray", "  Paste or type your journal entry. Type END on a new line when done.\n"))

    lines = []
    while True:
        line = input()
        if line.strip().upper() == "END":
            break
        lines.append(line)

    text = " ".join(lines).strip()
    if not text:
        print(c("red", "  No text entered. Returning to menu."))
        input(c("gray", "\n  [Press Enter]"))
        return

    pct, level, hits, calm_hits = analyse_journal(text)
    col = label_color(level)
    word_count = len(text.split())

    print()
    print(c("cyan", "  ─" * 28))
    print(f"  Stress score : {progress_bar(pct)}")
    print(f"  Level        : {c(col, c('bold', level))}")

    if hits:
        print(c("bold", "\n  Stress signals detected:"))
        for weight, term, count in sorted(hits, key=lambda x: -x[0]):
            stars = "●" * weight
            print(f"    {c('red', stars)}  '{term}' × {count}")
    else:
        print(c("green", "\n  No notable stress signals found."))

    if calm_hits:
        print(c("bold", "\n  Calming signals detected:"))
        for t in calm_hits:
            print(f"    {c('green', '✔')}  '{t}'")

    print_advice(level)
    save_session("journal", pct, level,
                 f"Words: {word_count}; Hits: {len(hits)}")

    print(c("gray", "\n  Opening OpenCV visualizations…"))
    show_gauge(pct, title="Journal — Stress Level")
    show_keyword_heatmap(hits, calm_hits, word_count,
                         title="Journal Keyword Analysis")

    input(c("gray", "\n  [Press Enter to return to menu]"))
