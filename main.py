
import time
import math
import subprocess
import mediapipe as mp

mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

# snap count -> (label, AppleScript command)
ACTION_MAP = {
    1: ("Play/Pause", "playpause"),
    2: ("Next Track", "next track"),
    3: ("Previous Track", "previous track"),
}


def control_media(action):
    # Multi-line block fed via stdin bypasses macOS terminal quote-stripping bugs.
    # (If you use Spotify, change "com.apple.Music" to "com.spotify.client")
    script = f"""
    tell application id "com.apple.Music"
        {action}
    end tell
    """
    try:
        subprocess.run(["osascript", "-"], input=script.encode('utf-8'))
    except Exception as e:
        print(f"Failed to control media: {e}")


def perform_action(count, log_fn=print):
    """Look up and run the action for a finalized snap count. Returns the label used, or None."""
    count = min(count, max(ACTION_MAP.keys()))
    if count not in ACTION_MAP:
        return None
    label, applescript_cmd = ACTION_MAP[count]
    log_fn(f"{count} snap(s) -> {label}")
    control_media(applescript_cmd)
    return label


class SnapDetector:
    """
    Tracks one hand, detects thumb-index pinches as discrete "snap" events
    (rising-edge only, not "currently pinched"), and reports a finalized
    snap count once `snap_window` seconds pass without a new snap.
    """

    def __init__(self, pinch_threshold=0.35, snap_window=0.6, max_snaps=3):
        self.hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)
        self.pinch_threshold = pinch_threshold
        self.snap_window = snap_window
        self.max_snaps = max_snaps

        self.is_pinched = False
        self.snap_count = 0
        self.last_snap_time = 0.0

    def process(self, frame):
        """
        Processes a BGR frame in place (draws landmarks onto it).
        Returns (ratio, fired_count):
          - ratio: current thumb-index pinch ratio, or None if no hand seen
          - fired_count: an int (1-3) if a gesture just finalized this call, else None
        """
        img_rgb = frame[:, :, ::-1]  # BGR -> RGB without importing cv2 here
        results = self.hands.process(img_rgb)
        current_time = time.time()
        ratio = None

        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

                h, w, _ = frame.shape
                lm = hand_landmarks.landmark

                tx, ty = lm[4].x * w, lm[4].y * h    # thumb tip
                ix, iy = lm[8].x * w, lm[8].y * h    # index tip
                imx, imy = lm[5].x * w, lm[5].y * h  # index MCP
                pmx, pmy = lm[17].x * w, lm[17].y * h  # pinky MCP

                hand_size = math.hypot(imx - pmx, imy - pmy)
                if hand_size == 0:
                    continue

                dist_index = math.hypot(ix - tx, iy - ty)
                ratio = dist_index / hand_size

                currently_pinched = ratio < self.pinch_threshold
                if currently_pinched and not self.is_pinched:
                    self.snap_count += 1
                    self.last_snap_time = current_time
                self.is_pinched = currently_pinched

        fired_count = None
        if self.snap_count > 0 and (current_time - self.last_snap_time) > self.snap_window:
            fired_count = min(self.snap_count, self.max_snaps)
            self.snap_count = 0

        return ratio, fired_count