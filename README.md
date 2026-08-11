# SNAP 🤌

SNAP is a Python-based, real-time computer vision application that lets you control macOS media playback using hand-snap gestures. It tracks hand landmarks via your Mac's built-in webcam using MediaPipe, detects thumb-index pinches ("snaps"), counts how many happen in quick succession, and fires the matching AppleScript media command.

## ✨ Features

*   **Real-Time Hand Tracking:** Uses Google's MediaPipe for low-latency hand landmark detection.
*   **Snap Counting, Not Per-Finger Gestures:** A single pinch type (thumb + index) is detected as one "snap." The app counts how many snaps happen inside a short time window and fires the matching action once the window closes — so 1, 2, or 3 quick snaps map to different commands.
*   **Scale-Normalized Detection:** The pinch threshold is measured relative to your hand's own size (index-to-pinky knuckle span), not a fixed pixel distance, so it doesn't break when you move closer to or farther from the camera.
*   **Native macOS Integration:** Injects multi-line AppleScript via stdin, bypassing terminal quote-stripping issues, so it works regardless of system language settings.
*   **Live-Tunable GUI:** Adjust the pinch threshold and snap-window timing with sliders while watching your live pinch ratio, instead of guessing at values.
*   **Standalone Application:** Can be compiled into a native macOS `.app` bundle via PyInstaller, allowing you to launch it directly from your Applications folder without keeping a terminal open.

## 🎛️ Controls

| Snaps (within the time window) | Action |
| :--- | :--- |
| **1 snap** | Play / Pause |
| **2 snaps** | Next Track |
| **3 snaps** | Previous Track |

All snaps use the same gesture: thumb tip touching index fingertip. The GUI shows the current snap window (default 0.6s) — snap that many times within the window to trigger the corresponding action.

## 📁 Project Structure

```text
SNAP/
├── gui.py        # GUI entry point (Tkinter) — run this
├── main.py       # Detection logic and AppleScript control (imported by gui.py)
└── SNAP.spec     # PyInstaller configuration for building the .app bundle
```

## 💻 Prerequisites

* OS: macOS (tested on Apple Silicon)
* Python: 3.11 (MediaPipe compatibility)
* MediaPipe: Pinned to `0.10.14` — newer versions lack the legacy `solutions` module required for this tracking architecture.

## 🚀 Installation & Setup

1. Install Python 3.11 and Tk support (Homebrew's `python@3.11` doesn't bundle Tk by default):

```bash
brew install python@3.11
brew install python-tk@3.11
```

2. Clone the repository:

```bash
git clone https://github.com/MurathanKbk/FingerSnap-Music-Track-Control-System
cd SNAP
```

3. Create and activate a virtual environment:

```bash
python3.11 -m venv venv
source venv/bin/activate
```

4. Install dependencies:

```bash
pip install opencv-python mediapipe==0.10.14 pillow pyinstaller
```

5. Run it locally:

```bash
python gui.py
```

> Note: On first run, macOS will prompt for camera access — approve it, or the video panel will just stay black with no error. If you're running from Terminal or iTerm, also check System Settings → Privacy & Security → Camera to make sure the terminal app itself has permission.

## 📦 Building the macOS .app Bundle

To run SNAP as a standalone macOS application without the terminal:

1. Generate a PyInstaller spec file if you haven't already:

```bash
pyinstaller --windowed --name "SnapController" gui.py
```

2. Open the generated `SnapController.spec` file and make the following updates:
   - Add `from PyInstaller.utils.hooks import collect_data_files` at the top.
   - Update the `datas` array in the `Analysis` block: `datas=collect_data_files('mediapipe')`.
   - Add the camera permission to the `BUNDLE` block at the bottom:
     `info_plist={'NSCameraUsageDescription': 'This app requires camera access to detect finger snaps.'}`

3. Build the application using the modified spec file:

```bash
pyinstaller --noconfirm SnapController.spec
```

4. Navigate to the newly created `dist/` folder.
5. Drag and drop `SnapController.app` into your Mac's Applications folder. Double-click to launch!

## 🎚️ Tuning

The GUI ships with a default pinch threshold of `0.35` and a snap window of `0.6s`. These are starting points, not verified values — watch the live pinch-ratio readout in the GUI while snapping naturally, and drag the threshold slider until it reliably separates your pinched and open-hand states. Lighting, hand size, and camera angle all shift this number.

## ⚠️ Known Limitations

* Occasional false positives/misses are expected — this is a webcam-based vision model, not a dedicated motion sensor.
* Only Apple Music is targeted by default. To use Spotify instead, change `com.apple.Music` to `com.spotify.client` in `main.py`.

## 📺 Reference

[Setting Up Hand Tracking in Python](https://www.youtube.com/watch?v=7Wx_tLXDhuY&vl=en) — covers configuring MediaPipe in a Python environment and troubleshooting common installation errors for vision tracking projects.