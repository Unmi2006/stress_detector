"""
history.py — Session history viewer.
Queries in-memory SQLite and shows an OpenCV trend line chart.
"""

from db import fetch_history, fetch_stats
from utils import c, header, label_color
from viz import show_trend_chart


def run_history():
    header("SESSION HISTORY  (in-memory SQLite)")

    rows = fetch_history()
    if not rows:
        print(c("yellow", "  No sessions recorded yet this run."))
        input(c("gray", "\n  [Press Enter]"))
        return

    # ── Terminal table ─────────────────────────────────────────────
    print(c("bold",
        f"  {'#':<4} {'Timestamp':<21} {'Method':<14} {'Score':>6}  {'Level':<10} Note"))
    print(c("gray", "  " + "─" * 70))

    for i, (ts, method, score, level, note) in enumerate(rows, 1):
        col  = label_color(level)
        meth = method.capitalize()
        print(f"  {i:<4} {ts:<21} {meth:<14} {score:>5.1f}%  "
              f"{c(col, level):<22}  {c('gray', note)}")

    # ── SQL stats ─────────────────────────────────────────────────
    stats = fetch_stats()
    total, avg, lo, hi = stats
    print(c("cyan", "\n  ─" * 28))
    print(c("bold", "  Session statistics (SQL):"))
    print(f"    Sessions  : {total}")
    print(f"    Average   : {avg}%")
    print(f"    Lowest    : {lo}%")
    print(f"    Highest   : {hi}%")

    # Trend from SQL
    if len(rows) >= 2:
        delta = rows[-1][2] - rows[0][2]
        if delta > 5:
            trend = c("red",     "↑ Rising stress")
        elif delta < -5:
            trend = c("green",   "↓ Falling stress")
        else:
            trend = c("yellow",  "→ Stable")
        print(f"    Trend     : {trend}")

    # ── OpenCV chart ──────────────────────────────────────────────
    print(c("gray", "\n  Opening OpenCV trend chart…"))
    show_trend_chart(rows, stats, title="Stress Score History")

    input(c("gray", "\n  [Press Enter to return to menu]"))
