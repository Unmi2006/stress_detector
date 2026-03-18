"""
utils.py — Shared helpers: terminal colors, stress labels, advice text.
"""

ANSI = {
    "reset":   "\033[0m",
    "bold":    "\033[1m",
    "cyan":    "\033[96m",
    "green":   "\033[92m",
    "yellow":  "\033[93m",
    "red":     "\033[91m",
    "magenta": "\033[95m",
    "gray":    "\033[90m",
}

def c(color: str, text: str) -> str:
    return f"{ANSI.get(color,'')}{text}{ANSI['reset']}"

def header(title: str):
    print()
    print(c("cyan", "━" * 56))
    print(c("bold", f"  {title}"))
    print(c("cyan", "━" * 56))

# ── Stress classification ─────────────────────────────────────────

def stress_label(pct: float) -> str:
    if pct <= 25:   return "Low"
    if pct <= 50:   return "Moderate"
    if pct <= 75:   return "High"
    return "Very High"

def label_color(level: str) -> str:
    return {"Low": "green", "Moderate": "yellow",
            "High": "red",  "Very High": "magenta"}.get(level, "reset")

# BGR tuples for OpenCV
CV_LEVEL_COLOR = {
    "Low":       (80,  200,  80),
    "Moderate":  (0,   200, 220),
    "High":      (0,   100, 230),
    "Very High": (100,  50, 200),
}

def cv_color(level: str):
    return CV_LEVEL_COLOR.get(level, (180, 180, 180))

# ── Progress bar (terminal) ───────────────────────────────────────

def progress_bar(pct: float, width: int = 30) -> str:
    filled = int(pct / 100 * width)
    bar = "█" * filled + "░" * (width - filled)
    col = ("green" if pct <= 25 else
           "yellow" if pct <= 50 else
           "red"    if pct <= 75 else "magenta")
    return c(col, bar) + f" {pct:.0f}%"

# ── Advice ────────────────────────────────────────────────────────

ADVICE = {
    "Low": [
        "Great — your stress level is well managed.",
        "Keep up healthy habits: sleep, exercise, and connection.",
    ],
    "Moderate": [
        "Some stress is present — normal, but worth watching.",
        "Try a 5-minute breathing exercise or a short walk.",
        "Prioritise one task at a time to reduce overwhelm.",
    ],
    "High": [
        "Your stress level is high — please take this seriously.",
        "Schedule a break today — even 10 minutes helps.",
        "Talk to someone you trust about what you're experiencing.",
    ],
    "Very High": [
        "Very high stress detected — your wellbeing matters.",
        "Reach out to a friend, family member, or professional.",
        "iCall (India): 9152987821  |  Vandrevala Foundation: 1860-2662-345",
        "Asking for help is a sign of strength, not weakness.",
    ],
}

def print_advice(level: str):
    tips = ADVICE.get(level, [])
    print(c("bold", f"\n  Advice ({level}):"))
    for tip in tips:
        print(f"    {c('cyan','→')} {tip}")
