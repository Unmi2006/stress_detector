"""
camera.py — Live camera stress analyzer.
Uses OpenCV face detection + facial cue heuristics (blink rate,
eye openness, facial tension proxy) to estimate stress in real time.

Press Q to quit and save the session.
"""

import cv2
import numpy as np
import time
import collections
from db import save_session
from utils import stress_label, cv_color, c, print_advice

# ── Cascade classifiers ───────────────────────────────────────────
FACE_CASCADE = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
EYE_CASCADE  = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_eye.xml")

# ── Drawing constants ─────────────────────────────────────────────
BG_COLOR      = (15, 15, 22)
PANEL_COLOR   = (28, 28, 40)
WHITE         = (240, 240, 240)
GRAY          = (110, 110, 125)
ACCENT        = (0, 200, 180)
FONT          = cv2.FONT_HERSHEY_SIMPLEX

# ── Rolling window for smoothing ──────────────────────────────────
HISTORY_LEN   = 60   # frames (~2 sec at 30 fps)

def _text(img, txt, x, y, scale=0.52, color=WHITE, thickness=1):
    cv2.putText(img, txt, (x, y), FONT, scale, color, thickness, cv2.LINE_AA)

def _bar(img, x, y, w, h, pct, col):
    cv2.rectangle(img, (x, y), (x + w, y + h), (40, 40, 55), -1)
    filled = int(pct / 100 * w)
    if filled > 0:
        cv2.rectangle(img, (x, y), (x + filled, y + h), col, -1)
    cv2.rectangle(img, (x, y), (x + w, y + h), GRAY, 1)

def draw_overlay(frame, metrics: dict):
    """Draw the HUD panel on the right side of the frame."""
    H, W = frame.shape[:2]
    panel_x = W - 260
    # Semi-transparent panel
    overlay = frame.copy()
    cv2.rectangle(overlay, (panel_x - 10, 0), (W, H), PANEL_COLOR, -1)
    cv2.addWeighted(overlay, 0.75, frame, 0.25, 0, frame)

    y = 30
    _text(frame, "STRESS ANALYZER", panel_x, y, 0.55, ACCENT, 1)
    y += 28
    cv2.line(frame, (panel_x - 10, y), (W, y), (50, 50, 65), 1)
    y += 18

    score = metrics.get("score", 0)
    level = stress_label(score)
    col   = cv_color(level)

    # Big score
    _text(frame, f"{score:.0f}%", panel_x, y + 32, 1.3, col, 2)
    _text(frame, level, panel_x, y + 56, 0.55, col, 1)
    y += 72

    cv2.line(frame, (panel_x - 10, y), (W, y), (50, 50, 65), 1)
    y += 16

    # Individual metrics
    items = [
        ("Eye openness",   metrics.get("eye_open_pct", 0),   (80, 200, 120)),
        ("Blink rate",     metrics.get("blink_stress", 0),   (0, 170, 230)),
        ("Face detected",  100 if metrics.get("face") else 0,(160, 120, 220)),
        ("Eye symmetry",   metrics.get("symmetry", 100),     (200, 160, 60)),
    ]
    for label, val, bc in items:
        _text(frame, label, panel_x, y, 0.40, GRAY)
        y += 16
        _bar(frame, panel_x, y, 220, 10, val, bc)
        _text(frame, f"{val:.0f}%", panel_x + 225, y + 9, 0.36, WHITE)
        y += 22

    cv2.line(frame, (panel_x - 10, y), (W, y), (50, 50, 65), 1)
    y += 14

    # Blink counter
    blinks = metrics.get("blinks", 0)
    fps    = metrics.get("fps", 0)
    _text(frame, f"Blinks: {blinks}   FPS: {fps:.0f}", panel_x, y, 0.40, GRAY)
    y += 18
    _text(frame, f"Elapsed: {metrics.get('elapsed','0s')}", panel_x, y, 0.40, GRAY)
    y += 22

    # Mini trend sparkline
    history = metrics.get("history", [])
    if len(history) > 2:
        pts = []
        sw, sh = 220, 40
        for i, v in enumerate(history):
            sx = panel_x + int(i / (len(history) - 1) * sw)
            sy = y + sh - int(v / 100 * sh)
            pts.append((sx, sy))
        for i in range(len(pts) - 1):
            lv = stress_label(history[i])
            cv2.line(frame, pts[i], pts[i+1], cv_color(lv), 1, cv2.LINE_AA)
        y += sh + 6

    cv2.line(frame, (panel_x - 10, y), (W, y), (50, 50, 65), 1)
    y += 14
    _text(frame, "Press Q to finish", panel_x, y, 0.40, GRAY)

    return frame


def compute_eye_openness(eyes, face_h):
    """Estimate eye openness as % — smaller eye height = more squinting."""
    if not eyes:
        return 50.0
    avg_h = np.mean([ey[3] for ey in eyes])
    return min(100.0, avg_h / (face_h * 0.15) * 100)


def compute_symmetry(eyes):
    """Estimate left/right eye symmetry (100 = perfectly symmetric)."""
    if len(eyes) < 2:
        return 50.0
    h_vals = sorted([e[3] for e in eyes])
    ratio  = h_vals[0] / max(h_vals[1], 1)
    return round(ratio * 100, 1)


def run_camera():
    print(c("cyan", "\n  ━" * 28))
    print(c("bold", "  LIVE CAMERA STRESS ANALYZER"))
    print(c("cyan", "  ━" * 28))
    print(c("gray", "  Sit facing the camera in good light."))
    print(c("gray", "  Press  Q  to finish and save results.\n"))

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print(c("red", "  Cannot open camera. Check it is connected and not in use."))
        input(c("gray", "  [Press Enter to return to menu]"))
        return

    cap.set(cv2.CAP_PROP_FRAME_WIDTH,  960)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 540)

    blink_count      = 0
    eyes_were_open   = True
    score_history    = collections.deque(maxlen=HISTORY_LEN)
    all_scores       = []
    start_time       = time.time()
    last_fps_time    = time.time()
    fps              = 0
    frame_count      = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame_count += 1
        now = time.time()
        elapsed = int(now - start_time)

        # FPS
        if now - last_fps_time >= 1.0:
            fps = frame_count / (now - start_time)
            last_fps_time = now

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.equalizeHist(gray)

        faces = FACE_CASCADE.detectMultiScale(gray, 1.15, 5, minSize=(80, 80))
        face_detected = len(faces) > 0

        eye_open_pct = 50.0
        symmetry_pct = 50.0
        eyes_detected = []

        for (fx, fy, fw, fh) in faces[:1]:
            # Draw face box
            col = cv_color(stress_label(score_history[-1] if score_history else 50))
            cv2.rectangle(frame, (fx, fy), (fx+fw, fy+fh), col, 2)

            roi_gray  = gray[fy:fy+fh, fx:fx+fw]
            roi_color = frame[fy:fy+fh, fx:fx+fw]

            eyes = EYE_CASCADE.detectMultiScale(roi_gray, 1.1, 4, minSize=(20, 20))
            eyes_detected = list(eyes)

            for (ex, ey, ew, eh) in eyes:
                cv2.rectangle(roi_color, (ex, ey), (ex+ew, ey+eh), ACCENT, 1)

            eye_open_pct = compute_eye_openness(eyes_detected, fh)
            symmetry_pct = compute_symmetry(eyes_detected)

            # Blink detection
            eyes_open_now = len(eyes) >= 1
            if eyes_were_open and not eyes_open_now:
                blink_count += 1
            eyes_were_open = eyes_open_now

        # ── Stress score heuristic ────────────────────────────────
        # Low eye openness → stressed (squinting / tired)
        eye_stress = max(0, 100 - eye_open_pct)

        # Blink rate: normal ~15-20/min; high blink = stress
        blink_rate_pm = blink_count / max(elapsed / 60, 1/60)
        blink_stress  = min(100, max(0, (blink_rate_pm - 15) / 25 * 100))

        # No face detected = can't assess (penalise mildly)
        face_penalty = 0 if face_detected else 30

        # Asymmetry → tension
        asym_stress = max(0, 100 - symmetry_pct)

        score = (
            eye_stress   * 0.40 +
            blink_stress * 0.25 +
            asym_stress  * 0.20 +
            face_penalty * 0.15
        )
        score = round(min(100, max(0, score)), 1)
        score_history.append(score)
        all_scores.append(score)

        # Smooth display score
        display_score = round(np.mean(score_history), 1)

        metrics = {
            "score":        display_score,
            "face":         face_detected,
            "eye_open_pct": eye_open_pct,
            "blink_stress": blink_stress,
            "symmetry":     symmetry_pct,
            "blinks":       blink_count,
            "fps":          fps,
            "elapsed":      f"{elapsed}s",
            "history":      list(score_history),
        }

        frame = draw_overlay(frame, metrics)
        cv2.imshow("Stress Analyzer — Press Q to quit", frame)

        if cv2.waitKey(1) & 0xFF in (ord('q'), ord('Q'), 27):
            break

    cap.release()
    cv2.destroyAllWindows()
    cv2.waitKey(1)

    # ── Session summary ───────────────────────────────────────────
    if all_scores:
        final_score = round(np.mean(all_scores), 1)
        level = stress_label(final_score)

        print(c("cyan", "\n  ─" * 28))
        print(c("bold", "  Camera Session Summary"))
        print(f"  Duration     : {elapsed}s")
        print(f"  Avg score    : {final_score}%")
        print(f"  Stress level : {c(level.lower().replace(' ',''), c('bold', level))}")
        print(f"  Blinks       : {blink_count}")
        print_advice(level)
        save_session("camera", final_score, level,
                     f"Duration {elapsed}s, blinks {blink_count}")
    else:
        print(c("yellow", "  No data collected."))

    input(c("gray", "\n  [Press Enter to return to menu]"))
