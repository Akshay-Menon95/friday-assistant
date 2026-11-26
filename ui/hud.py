import math
import os
import queue
import tkinter as tk
import config


STATE_STYLES = {
    "STANDBY":   {"color": "#38bdf8", "glow": "#0c4a6e", "label": "STANDBY — SAY 'HEY JARVIS'"},
    "LISTENING": {"color": "#34d399", "glow": "#064e3b", "label": "LISTENING..."},
    "THINKING":  {"color": "#fbbf24", "glow": "#78350f", "label": "PROCESSING..."},
    "SPEAKING":  {"color": "#60a5fa", "glow": "#1e3a8a", "label": "SPEAKING"},
}


class FridayHUD:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title(config.ASSISTANT_NAME)
        self.root.overrideredirect(True)          # Borderless floating widget
        self.root.attributes("-topmost", True)    # Always stay visible above other apps
        self.root.attributes("-alpha", 0.92)      # Subtle glass transparency
        self.root.configure(bg="#090d16")

        # Position in the bottom-right corner above the Windows taskbar
        width, height = 360, 125
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        x = screen_w - width - 24
        y = screen_h - height - 64
        self.root.geometry(f"{width}x{height}+{x}+{y}")

        self.queue = queue.Queue()
        self.current_state = "STANDBY"
        self.phase = 0.0
        self._drag_x = 0
        self._drag_y = 0

        self._build_ui(width, height)
        self._bind_drag()

    def _build_ui(self, width: int, height: int):
        # Outer thin cyan border frame
        border = tk.Frame(self.root, bg="#1e3a5f", padx=1, pady=1)
        border.pack(fill="both", expand=True)

        container = tk.Frame(border, bg="#090d16")
        container.pack(fill="both", expand=True)

        # Left side: Animated Arc-Reactor status ring
        self.canvas = tk.Canvas(
            container, width=96, height=height - 2,
            bg="#090d16", highlightthickness=0
        )
        self.canvas.pack(side="left", padx=(6, 4))

        # Right side: Header, state badge, and live subtitle text
        right = tk.Frame(container, bg="#090d16")
        right.pack(side="left", fill="both", expand=True, padx=(0, 10), pady=8)

        top_row = tk.Frame(right, bg="#090d16")
        top_row.pack(fill="x")

        tk.Label(
            top_row,
            text=f"{config.ASSISTANT_NAME} // CORE",
            font=("Consolas", 10, "bold"),
            fg="#38bdf8",
            bg="#090d16",
        ).pack(side="left")

        close_btn = tk.Label(
            top_row,
            text="✕",
            font=("Consolas", 10, "bold"),
            fg="#64748b",
            bg="#090d16",
            cursor="hand2",
        )
        close_btn.pack(side="right")
        close_btn.bind("<Button-1>", lambda _: self.shutdown())

        self.state_label = tk.Label(
            right,
            text=STATE_STYLES["STANDBY"]["label"],
            font=("Consolas", 8, "bold"),
            fg="#38bdf8",
            bg="#090d16",
            anchor="w",
        )
        self.state_label.pack(fill="x", pady=(2, 4))

        self.subtitle_label = tk.Label(
            right,
            text="Initializing audio & neural systems...",
            font=("Segoe UI", 9),
            fg="#e2e8f0",
            bg="#090d16",
            wraplength=235,
            justify="left",
            anchor="nw",
        )
        self.subtitle_label.pack(fill="both", expand=True)

    def _bind_drag(self):
        """Lets you click and drag the HUD anywhere on your desktop."""
        for widget in (self.root, self.canvas, self.state_label, self.subtitle_label):
            widget.bind("<ButtonPress-1>", self._start_drag)
            widget.bind("<B1-Motion>", self._on_drag)

    def _start_drag(self, event):
        self._drag_x = event.x
        self._drag_y = event.y

    def _on_drag(self, event):
        x = self.root.winfo_x() + (event.x - self._drag_x)
        y = self.root.winfo_y() + (event.y - self._drag_y)
        self.root.geometry(f"+{x}+{y}")

    def update_status(self, state: str, subtitle: str = None):
        """Thread-safe method called by FRIDAY's background voice loop."""
        self.queue.put((state, subtitle))

    def _poll_queue(self):
        try:
            while True:
                state, subtitle = self.queue.get_nowait()
                if state in STATE_STYLES:
                    self.current_state = state
                    style = STATE_STYLES[state]
                    self.state_label.config(text=style["label"], fg=style["color"])
                if subtitle is not None:
                    self.subtitle_label.config(text=subtitle)
        except queue.Empty:
            pass

        self._animate_ring()
        self.root.after(40, self._poll_queue)

    def _animate_ring(self):
        self.canvas.delete("all")
        cx, cy = 48, 61
        style = STATE_STYLES[self.current_state]
        color = style["color"]
        glow = style["glow"]

        # Pulse speed varies by state
        speed = 0.28 if self.current_state in ("LISTENING", "SPEAKING", "THINKING") else 0.08
        self.phase += speed
        pulse = math.sin(self.phase) * 3.5

        # Outer glow ring
        r_outer = 32 + pulse
        self.canvas.create_oval(
            cx - r_outer, cy - r_outer, cx + r_outer, cy + r_outer,
            outline=glow, width=3
        )

        # Rotating segmented arc
        start_angle = (self.phase * 35) % 360
        self.canvas.create_arc(
            cx - 26, cy - 26, cx + 26, cy + 26,
            start=start_angle, extent=110, style="arc", outline=color, width=2.5
        )
        self.canvas.create_arc(
            cx - 26, cy - 26, cx + 26, cy + 26,
            start=start_angle + 180, extent=110, style="arc", outline=color, width=2.5
        )

        # Inner core circle
        r_inner = 12 + (pulse * 0.5)
        self.canvas.create_oval(
            cx - r_inner, cy - r_inner, cx + r_inner, cy + r_inner,
            fill=glow, outline=color, width=2
        )

    def run(self):
        """Starts the UI loop on the main thread."""
        self._poll_queue()
        self.root.mainloop()

    def shutdown(self):
        """Cleanly closes the HUD and terminates background audio threads."""
        self.root.destroy()
        os._exit(0)