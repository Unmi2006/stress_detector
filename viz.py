"""
viz.py — All OpenCV visualization functions.

Each function creates and shows a cv2 window.
Press any key to close the window and continue.
"""

import math
import numpy as np
import cv2
from utils import cv_color, stress_label

# ── Shared drawing helpers ─────────────────────────────────────────

BG      = (18, 18, 24)       # near-black background
PANEL   = (30, 30, 40)       # card background
WHITE   = (240, 240, 240)
GRAY    = (120, 120, 130)
FONT    = cv2.FONT_HERSHEY_SIMPLEX

def _blank(w, h):
    img = np.zeros((h, w, 3), dtype=np.uint8)
    img[:] = BG
    return img

def _text(img, txt, x, y, scale=0.55, color=WHITE, thickness=1):
    cv2.putText(img, txt, (x, y), FONT, scale, color, thickness, cv2.LINE_AA)

def _panel(img, x1, y1, x2, y2, radius=12):
    """Rounded-corner filled rectangle."""
    cv2.rectangle(img, (x1 + radius, y1), (x2 - radius, y2), PANEL, -1)
    cv2.rectangle(img, (x1, y1 + radius), (x2, y2 - radius), PANEL, -1)
    for cx, cy in [(x1+radius, y1+radius), (x2-radius, y1+radius),
                   (x1+radius, y2-radius), (x2-radius, y2-radius)]:
        cv2.circle(img, (cx, cy), radius, PANEL, -1)

def _show(name, img):
    cv2.imshow(name, img)
    cv2.waitKey(0)
    cv2.destroyAllWindows()
    cv2.waitKey(1)  # flush OS window events on Windows


# ── 1. GAUGE  (arc speedometer) ────────────────────────────────────

def show_gauge(pct: float, title: str = "Stress Level"):
    """Semicircular gauge for 0-100% stress score."""
    W, H = 520, 340
    img  = _blank(W, H)
    cx, cy, R = W // 2, 220, 140

    level = stress_label(pct)
    col   = cv_color(level)

    # Background arc
    cv2.ellipse(img, (cx, cy), (R, R), 0, 180, 360, (50, 50, 60), 22, cv2.LINE_AA)

    # Filled arc proportional to pct
    end_angle = 180 + pct / 100 * 180
    cv2.ellipse(img, (cx, cy), (R, R), 0, 180, end_angle, col, 22, cv2.LINE_AA)

    # Inner circle (clean look)
    cv2.circle(img, (cx, cy), R - 30, BG, -1)

    # Needle
    angle_rad = math.radians(180 + pct / 100 * 180)
    nx = int(cx + (R - 35) * math.cos(angle_rad))
    ny = int(cy + (R - 35) * math.sin(angle_rad))
    cv2.line(img, (cx, cy), (nx, ny), WHITE, 3, cv2.LINE_AA)
    cv2.circle(img, (cx, cy), 8, WHITE, -1)

    # Labels along arc
    for val, label in [(0, "0"), (25, "25"), (50, "50"), (75, "75"), (100, "100")]:
        a = math.radians(180 + val / 100 * 180)
        lx = int(cx + (R + 22) * math.cos(a))
        ly = int(cy + (R + 22) * math.sin(a))
        _text(img, label, lx - 10, ly + 5, 0.38, GRAY)

    # Score text
    _text(img, f"{pct:.1f}%", cx - 30, cy - 18, 1.1, col, 2)
    _text(img, level,         cx - len(level)*7, cy + 22, 0.65, col, 1)

    # Title
    _text(img, title, W//2 - len(title)*6, 38, 0.72, WHITE, 1)

    # Level zone labels
    for val, lbl, lc in [(12, "Low", (80,200,80)),
                          (37, "Moderate", (0,200,200)),
                          (62, "High", (0,120,230)),
                          (87, "Very High", (120,60,200))]:
        a  = math.radians(180 + val / 100 * 180)
        lx = int(cx + (R - 60) * math.cos(a))
        ly = int(cy + (R - 60) * math.sin(a))
        _text(img, lbl, lx - len(lbl)*4, ly, 0.3, lc)

    _text(img, "Press any key to close", W//2 - 90, H - 14, 0.38, GRAY)
    _show("Stress Gauge", img)


# ── 2. BAR CHART  (per-question scores) ───────────────────────────

def show_bar_chart(scores: list[int], title: str = "Question Scores"):
    """Vertical bar chart of individual question scores (0-4)."""
    n    = len(scores)
    W, H = max(600, n * 54 + 80), 380
    img  = _blank(W, H)

    _text(img, title, W//2 - len(title)*6, 32, 0.68, WHITE, 1)

    bar_w  = 36
    gap    = (W - 80) // n
    max_h  = 240
    base_y = 300

    for i, score in enumerate(scores):
        bar_h = int(score / 4 * max_h)
        x     = 50 + i * gap
        frac  = score / 4
        # colour gradient low→high
        r = int(40  + frac * 200)
        g = int(200 - frac * 160)
        b = int(80)
        col = (b, g, r)

        # Bar
        cv2.rectangle(img, (x, base_y - bar_h), (x + bar_w, base_y), col, -1)
        # Top shine
        cv2.rectangle(img, (x, base_y - bar_h), (x + bar_w, base_y - bar_h + 4),
                      tuple(min(255, v+60) for v in col), -1)
        # Score label above bar
        _text(img, str(score), x + bar_w//2 - 5, base_y - bar_h - 8, 0.5, WHITE)
        # Q label below
        _text(img, f"Q{i+1}", x + bar_w//2 - 10, base_y + 20, 0.42, GRAY)

    # Baseline
    cv2.line(img, (40, base_y), (W - 30, base_y), GRAY, 1)

    # Y-axis ticks
    for v in range(5):
        y = base_y - int(v / 4 * max_h)
        cv2.line(img, (36, y), (44, y), GRAY, 1)
        _text(img, str(v), 18, y + 5, 0.38, GRAY)

    _text(img, "Press any key to close", W//2 - 90, H - 10, 0.38, GRAY)
    _show("Question Scores", img)


# ── 3. KEYWORD HEATMAP CARD ────────────────────────────────────────

def show_keyword_heatmap(hits: list, calm_hits: list, total_words: int,
                          title: str = "Journal Keyword Analysis"):
    """Card showing stress/calm keyword hits as coloured pill badges."""
    W = 640
    row_h  = 44
    pad    = 24
    n_rows = max(1, math.ceil((len(hits) + len(calm_hits)) / 3))
    H      = 120 + n_rows * row_h + 60
    img    = _blank(W, H)

    _panel(img, 16, 16, W - 16, H - 16)
    _text(img, title, W//2 - len(title)*6, 48, 0.68, WHITE, 1)
    _text(img, f"Total words: {total_words}", pad, 72, 0.42, GRAY)

    # All keywords as pills
    keywords = []
    for weight, term, count in sorted(hits, key=lambda x: -x[0]):
        intensity = min(1.0, weight / 3)
        r = int(60  + intensity * 180)
        g = int(60)
        b = int(60  + (1 - intensity) * 60)
        keywords.append((term, count, (b, g, r), "stress"))

    for term in calm_hits:
        keywords.append((term, 1, (60, 160, 80), "calm"))

    col_w = (W - pad * 2) // 3
    for idx, (term, count, col, kind) in enumerate(keywords):
        row = idx // 3
        col_i = idx % 3
        x = pad + col_i * col_w
        y = 92 + row * row_h

        # Pill background
        label = f"{term} x{count}" if kind == "stress" else term
        pill_w = min(col_w - 10, len(label) * 11 + 20)
        pill_h = 26
        cv2.rectangle(img, (x, y), (x + pill_w, y + pill_h),
                      tuple(max(0, v - 120) for v in col), -1)
        cv2.rectangle(img, (x, y), (x + pill_w, y + pill_h), col, 2)
        _text(img, label, x + 8, y + 18, 0.42, col)

    if not keywords:
        _text(img, "No stress or calm keywords found.", pad, 120, 0.50, GRAY)

    _text(img, "Press any key to close", W//2 - 90, H - 14, 0.38, GRAY)
    _show("Keyword Heatmap", img)


# ── 4. TREND LINE CHART  (session history) ─────────────────────────

def show_trend_chart(rows: list, stats: tuple,
                     title: str = "Stress Score History"):
    """Line chart of all session scores over time."""
    W, H   = 680, 400
    img    = _blank(W, H)
    pad_l, pad_r, pad_t, pad_b = 70, 30, 60, 70
    chart_w = W - pad_l - pad_r
    chart_h = H - pad_t - pad_b

    _text(img, title, W//2 - len(title)*6, 34, 0.68, WHITE, 1)

    if not rows:
        _text(img, "No sessions recorded yet.", W//2 - 120, H//2, 0.6, GRAY)
        _show("Stress Trend", img)
        return

    scores = [r[2] for r in rows]
    n      = len(scores)
    total, avg, lo, hi = stats

    # Grid lines
    for v in [0, 25, 50, 75, 100]:
        y = pad_t + chart_h - int(v / 100 * chart_h)
        cv2.line(img, (pad_l, y), (W - pad_r, y), (45, 45, 55), 1)
        _text(img, f"{v}%", 8, y + 5, 0.38, GRAY)
        # Zone label on right
        zone = stress_label(v + 1) if v < 100 else ""
        _text(img, zone, W - pad_r - len(zone)*7 - 4, y - 4, 0.30, GRAY)

    # Plot points and connecting lines
    def pt(i, s):
        x = pad_l + int(i / max(n - 1, 1) * chart_w)
        y = pad_t + chart_h - int(s / 100 * chart_h)
        return x, y

    for i in range(n - 1):
        p1 = pt(i,     scores[i])
        p2 = pt(i + 1, scores[i + 1])
        lv = stress_label(scores[i])
        cv2.line(img, p1, p2, cv_color(lv), 2, cv2.LINE_AA)

    for i, s in enumerate(scores):
        x, y = pt(i, s)
        lv   = stress_label(s)
        col  = cv_color(lv)
        cv2.circle(img, (x, y), 7, col, -1, cv2.LINE_AA)
        cv2.circle(img, (x, y), 7, WHITE, 1, cv2.LINE_AA)
        # Score label above dot
        _text(img, f"{s:.0f}", x - 10, y - 12, 0.38, WHITE)
        # Method label below x-axis
        meth = rows[i][1][:3].upper()
        _text(img, meth, x - 12, H - pad_b + 18, 0.32, GRAY)

    # Average line
    avg_y = pad_t + chart_h - int(avg / 100 * chart_h)
    cv2.line(img, (pad_l, avg_y), (W - pad_r, avg_y), (200, 180, 60), 1)
    _text(img, f"avg {avg}%", W - pad_r - 68, avg_y - 6, 0.36, (200, 180, 60))

    # Stats panel bottom
    stat_y = H - pad_b + 36
    _text(img, f"Sessions: {total}   Avg: {avg}%   Min: {lo}%   Max: {hi}%",
          pad_l, stat_y, 0.42, GRAY)

    # Trend arrow
    if n >= 2:
        delta = scores[-1] - scores[0]
        arrow = "Rising stress" if delta > 5 else "Falling stress" if delta < -5 else "Stable"
        acol  = ((60,80,220) if delta > 5 else (60,180,80) if delta < -5 else (180,180,60))
        _text(img, f"Trend: {arrow}", pad_l, stat_y + 22, 0.42, acol)

    _text(img, "Press any key to close", W//2 - 90, H - 8, 0.38, GRAY)
    _show("Stress Trend", img)
