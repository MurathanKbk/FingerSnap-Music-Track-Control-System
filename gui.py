"""
snap_gui.py — Tkinter entry point. Handles video display and controls only.
Detection logic lives in snap_core.py, not here.
"""

import cv2
import time
import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk

from main import SnapDetector, perform_action


class SnapApp:
    def __init__(self, root):
        self.root = root
        self.root.title("SNAP — Gesture Media Control")
        self.root.geometry("760x560")
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

        self.detector = SnapDetector(pinch_threshold=0.35, snap_window=0.6)
        self.cap = None
        self.running = False

        # Sliders control the detector's live parameters directly
        self.pinch_threshold = tk.DoubleVar(value=self.detector.pinch_threshold)
        self.snap_window = tk.DoubleVar(value=self.detector.snap_window)
        self.current_ratio = tk.StringVar(value="—")

        self._build_ui()

    # ---------------- UI ----------------
    def _build_ui(self):
        main = ttk.Frame(self.root, padding=10)
        main.pack(fill="both", expand=True)

        self.video_label = ttk.Label(main)
        self.video_label.pack(side="top")

        controls = ttk.Frame(main)
        controls.pack(side="top", fill="x", pady=10)

        self.status_label = ttk.Label(controls, text="Status: Stopped", font=("Helvetica", 12, "bold"))
        self.status_label.grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 8))

        self.start_btn = ttk.Button(controls, text="Start", command=self.start)
        self.start_btn.grid(row=1, column=0, padx=(0, 6))
        self.stop_btn = ttk.Button(controls, text="Stop", command=self.stop, state="disabled")
        self.stop_btn.grid(row=1, column=1)

        ttk.Label(controls, text="Pinch threshold").grid(row=2, column=0, sticky="w", pady=(10, 0))
        ttk.Scale(controls, from_=0.15, to=0.6, variable=self.pinch_threshold,
                   orient="horizontal", length=250).grid(row=3, column=0, columnspan=2, sticky="w")

        ttk.Label(controls, text="Snap window (seconds)").grid(row=4, column=0, sticky="w", pady=(10, 0))
        ttk.Scale(controls, from_=0.3, to=1.0, variable=self.snap_window,
                   orient="horizontal", length=250).grid(row=5, column=0, columnspan=2, sticky="w")

        ttk.Label(controls, text="Live pinch ratio:").grid(row=6, column=0, sticky="w", pady=(10, 0))
        ttk.Label(controls, textvariable=self.current_ratio).grid(row=6, column=1, sticky="w", pady=(10, 0))

        log_frame = ttk.LabelFrame(main, text="Activity Log")
        log_frame.pack(side="top", fill="both", expand=True, pady=(10, 0))
        self.log_text = tk.Text(log_frame, height=8, state="disabled")
        self.log_text.pack(fill="both", expand=True)

    def log(self, msg):
        self.log_text.configure(state="normal")
        self.log_text.insert("end", f"{time.strftime('%H:%M:%S')}  {msg}\n")
        self.log_text.see("end")
        self.log_text.configure(state="disabled")

    # ---------------- Camera control ----------------
    def start(self):
        if self.running:
            return
        self.cap = cv2.VideoCapture(0, cv2.CAP_AVFOUNDATION)
        self.running = True
        self.status_label.config(text="Status: Running")
        self.start_btn.config(state="disabled")
        self.stop_btn.config(state="normal")
        self.log("Camera started.")
        self.update_frame()

    def stop(self):
        self.running = False
        if self.cap:
            self.cap.release()
            self.cap = None
        self.status_label.config(text="Status: Stopped")
        self.start_btn.config(state="normal")
        self.stop_btn.config(state="disabled")
        self.log("Camera stopped.")

    def on_close(self):
        self.stop()
        self.root.destroy()

    # ---------------- Frame loop ----------------
    def update_frame(self):
        if not self.running or self.cap is None:
            return

        # Push live slider values into the shared detector each frame
        self.detector.pinch_threshold = self.pinch_threshold.get()
        self.detector.snap_window = self.snap_window.get()

        success, frame = self.cap.read()
        if success:
            ratio, fired = self.detector.process(frame)

            self.current_ratio.set(f"{ratio:.3f}" if ratio is not None else "no hand")

            if fired:
                perform_action(fired, log_fn=self.log)

            display_frame = cv2.resize(frame, (640, 360))
            img = Image.fromarray(cv2.cvtColor(display_frame, cv2.COLOR_BGR2RGB))
            imgtk = ImageTk.PhotoImage(image=img)
            self.video_label.imgtk = imgtk  # keep reference, avoid garbage collection
            self.video_label.configure(image=imgtk)

        self.root.after(15, self.update_frame)


if __name__ == "__main__":
    root = tk.Tk()
    app = SnapApp(root)
    root.mainloop()