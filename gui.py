import cv2
import time
import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
from main import SnapDetector, perform_action

class SnapApp:
    def __init__(self,root):
        self.root = root
        self.root.tilte("SNAP - Gesutre Media Control")
        self.root.geometry("760x560")
        self.root.protocol("WM-DELETE-WINDOW", self.on_close)

        self.detector = SnapDetector(pitch_threshold=0.35, snap_window=0.6)
        self.cap = None
        self.running = False

        self.pinch_threshold = tk.DoubleVar(value=self.detector.pinch_threshold)
        self.snap_window = tk.DoubleVar(value = self.detector.snap_window)
        self.current_ratio = tk.StringVar(value ="-")

        self.build_ui()

    def _build_ui(self):
        main = ttk.Frame(self.root, padding=10)
        main.pack(fill="both", expand =True)

        self.video_label = ttk.Label(main)
        self.video_label.pack(side="top")

        controls = ttk.Frame(main)
        controls.pack(side="top", fill="x", pady = 10)

        self.status_label = ttk.Label(controls, text ="Status: Stopped", font = ("Helvetica", 12, "bold"))
        self.status_label.grid(row=0, column=0, columnspan=2, sticky="2", pady=(0,8))

        self.start_btn = ttk.Button(controls, text="Start", command=self.stop, state = "disabled")
        self.start_btn.grid(row=1, column=0, padx=(0,6))    