# SNAP 🤌

SNAP is a Python-based, real-time computer vision application that allows you to control your macOS media playback using simple hand gestures. By tracking 3D hand landmarks via your Mac's built-in webcam, the script detects finger "snaps" (pinches) to trigger native AppleScript media commands.

## ✨ Features
*   **Real-Time Hand Tracking:** Utilizes Google's MediaPipe for highly accurate, low-latency hand landmark detection.
*   **Custom Gesture Recognition:** Calculates Euclidean distance between the thumb and fingertips to detect distinct snaps.
*   **Native macOS Integration:** Bypasses terminal quoting bugs by injecting multi-line AppleScript directly into the system, ensuring seamless control over Apple Music regardless of OS language settings.

## 🎛️ Controls
| Gesture | Fingers Involved | Action |
| :--- | :--- | :--- |
| **1-Finger Snap** | Thumb + Index | Play / Pause |
| **2-Finger Snap** | Thumb + Middle | Next Track |
| **3-Finger Snap** | Thumb + Ring | Previous Track |

*(Note: There is a built-in 1.5-second cooldown between gestures to prevent rapid-fire skipping).*

## 💻 Prerequisites
*   **OS:** macOS (Optimized for Apple Silicon / M-Series chips)
*   **Python:** Version 3.11 is strictly recommended for MediaPipe compatibility.

## 🚀 Installation

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/YOUR_USERNAME/SNAP.git](https://github.com/YOUR_USERNAME/SNAP.git)
   cd SNAP