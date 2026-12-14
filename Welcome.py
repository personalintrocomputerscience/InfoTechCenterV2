import tkinter as tk
from datetime import datetime

# ============================================================
# DRIVE OS - WELCOME
# VERSION 2.0.1
# Standalone Welcome module. Does not modify other modules.
# ============================================================

APP_NAME = "DRIVE OS"
WELCOME_VERSION = "2.0.1"

BG = "#090D14"
PANEL = "#111A27"
PANEL2 = "#19283A"
BLUE = "#36A9FF"
WHITE = "#F2F5FA"
GRAY = "#8492A6"
GREEN = "#42DCA0"


class WelcomeModule(tk.Frame):
    """Responsive Welcome screen for DRIVE OS."""

    DESIGN_WIDTH = 1100
    DESIGN_HEIGHT = 750

    def __init__(self, parent, on_continue=None):
        super().__init__(parent, bg=BG)

        self.parent = parent
        self.on_continue = on_continue
        self.riders = []

        self.weather_connected = False
        self.media_connected = False
        self.bluetooth_connected = False

        self.scale = 1.0
        self.compact = False
        self._resize_job = None
        self._clock_job = None
        self._notice_job = None

        # Keep references to widgets whose fonts/padding change on resize.
        self._font_items = []
        self._button_items = []
        self._frame_padding_items = []
        self._pack_padding_items = []
        self._entry_items = []

        self.pack(fill="both", expand=True)
        self._build_interface()

        # Bind to the toplevel window, but only respond to its own resize.
        self._top = self.winfo_toplevel()
        self._top.bind("<Configure>", self._on_configure, add="+")
        self.after(120, self.apply_responsive_layout)
        self._schedule_clock()

    # --------------------------------------------------------
    # Widget helpers and responsive registration
    # --------------------------------------------------------

    def _label(self, parent, text, size=12, color=WHITE, bold=False):
        widget = tk.Label(
            parent,
            text=text,
            font=("Arial", size, "bold" if bold else "normal"),
            fg=color,
            bg=parent.cget("bg"),
            anchor="w"
        )
        self._font_items.append((widget, size, bold))
        return widget

    def _button(self, parent, text, command, accent=False,
                size=10, padx=16, pady=10):
        widget = tk.Button(
            parent,
            text=text,
            command=command,
            font=("Arial", size, "bold"),
            fg=BG if accent else WHITE,
            bg=BLUE if accent else PANEL2,
            activebackground=BLUE,
            activeforeground=BG,
            relief="flat",
            bd=0,
            padx=padx,
            pady=pady,
            cursor="hand2"
        )
        self._font_items.append((widget, size, True))
        self._button_items.append((widget, padx, pady))
        return widget

    def _register_pack_padding(self, widget, padx=0, pady=0):
        """Register external pack padding in design-size pixels."""
        self._pack_padding_items.append((widget, padx, pady))

    def _register_frame_padding(self, widget, padx, pady):
        """Register internal Frame padding in design-size pixels."""
        self._frame_padding_items.append((widget, padx, pady))

    def _on_configure(self, event):
        if event.widget != self._top:
            return
        if self._resize_job is not None:
            try:
                self.after_cancel(self._resize_job)
            except tk.TclError:
                pass
        self._resize_job = self.after(90, self.apply_responsive_layout)

    def apply_responsive_layout(self):
        self._resize_job = None
        if not self.winfo_exists():
            return

        width = max(self._top.winfo_width(), 1)
        height = max(self._top.winfo_height(), 1)

        # Use both dimensions. The lower bound avoids unreadably tiny text;
        # compact spacing below handles short windows separately.
        raw_scale = min(
            width / self.DESIGN_WIDTH,
            height / self.DESIGN_HEIGHT
        )
        self.scale = max(0.62, min(1.45, raw_scale))
        self.compact = height < 690 or width < 850

        for widget, base_size, bold in self._font_items:
            try:
                widget.configure(
                    font=(
                        "Arial",
                        max(8, round(base_size * self.scale)),
                        "bold" if bold else "normal"
                    )
                )
            except tk.TclError:
                pass

        for widget, base_x, base_y in self._button_items:
            try:
                factor = self.scale * (0.82 if self.compact else 1.0)
                widget.configure(
                    padx=max(7, round(base_x * factor)),
                    pady=max(5, round(base_y * factor))
                )
            except tk.TclError:
                pass

        for widget, base_x, base_y in self._frame_padding_items:
            try:
                factor = self.scale * (0.82 if self.compact else 1.0)
                widget.configure(
                    padx=max(8, round(base_x * factor)),
                    pady=max(7, round(base_y * factor))
                )
            except tk.TclError:
                pass

        for widget, base_x, base_y in self._pack_padding_items:
            try:
                factor = self.scale * (0.70 if self.compact else 1.0)
                widget.pack_configure(
                    padx=max(0, round(base_x * factor)),
                    pady=max(0, round(base_y * factor))
                )
            except tk.TclError:
                pass

        for widget, base_size in self._entry_items:
            try:
                widget.configure(
                    font=("Arial", max(9, round(base_size * self.scale)))
                )
            except tk.TclError:
                pass

        # Clock and greeting margins are reduced on short displays.
        try:
            clock_top = round((12 if self.compact else 35) * self.scale)
            self.clock_section.pack_configure(
                padx=max(14, round(38 * self.scale)),
                pady=(clock_top, 0)
            )
            self.greeting.pack_configure(
                pady=(round((12 if self.compact else 25) * self.scale),
                      round(3 * self.scale))
            )
            self.date.pack_configure(pady=max(1, round(3 * self.scale)))
            self.rider_title.pack_configure(
                pady=(round(6 * self.scale), round(9 * self.scale))
            )
            self.rider_entry.pack_configure(
                ipady=max(4, round(7 * self.scale)),
                pady=max(2, round(3 * self.scale))
            )
            self.rider_controls.pack_configure(
                pady=max(3, round(5 * self.scale))
            )
            self.footer.pack_configure(
                padx=max(12, round(35 * self.scale)),
                pady=max(5, round((7 if self.compact else 14) * self.scale))
            )
        except tk.TclError:
            pass

        # Ensure the status cards retain equal widths and remain visible.
        self.status_container.pack_configure(
            padx=max(12, round(35 * self.scale)),
            pady=(max(2, round(5 * self.scale)), 0)
        )

    # --------------------------------------------------------
    # Main interface
    # --------------------------------------------------------

    def _build_interface(self):
        # Header
        self.header = tk.Frame(self, bg=BG)
        self.header.pack(fill="x", padx=30, pady=(14, 5))
        self._register_pack_padding(self.header, 30, 14)

        self._label(self.header, APP_NAME, 15, BLUE, True).pack(side="left")
        self.connection_label = self._label(
            self.header, f"v{WELCOME_VERSION}  •  ● OFFLINE", 10, GRAY
        )
        self.connection_label.pack(side="right")

        # Clock and greeting
        self.clock_section = tk.Frame(self, bg=BG)
        self.clock_section.pack(fill="x", padx=38, pady=(35, 0))
        self._register_pack_padding(self.clock_section, 38, 35)

        self.clock = self._label(self.clock_section, "--:--", 44, WHITE, True)
        self.clock.pack(anchor="w")

        self.date = self._label(self.clock_section, "", 12, GRAY)
        self.date.pack(anchor="w", pady=4)

        self.greeting = self._label(
            self.clock_section, "WELCOME ABOARD", 27, WHITE, True
        )
        self.greeting.pack(anchor="w", pady=(25, 3))

        self.message = self._label(
            self.clock_section,
            "Welcome aboard. Enjoy the journey.",
            12, GRAY
        )
        self.message.pack(anchor="w")

        # Passenger panel
        self.rider_panel = tk.Frame(self, bg=PANEL, padx=18, pady=15)
        self.rider_panel.pack(fill="x", padx=35, pady=16)
        self._register_frame_padding(self.rider_panel, 18, 15)
        self._register_pack_padding(self.rider_panel, 35, 16)

        self._label(
            self.rider_panel, "PASSENGER PROFILES", 10, BLUE, True
        ).pack(anchor="w")

        self.rider_title = self._label(
            self.rider_panel, "Who's riding today?", 21, WHITE, True
        )
        self.rider_title.pack(anchor="w", pady=(10, 12))

        self.rider_entry = tk.Entry(
            self.rider_panel,
            font=("Arial", 12),
            bg=PANEL2,
            fg=GRAY,
            insertbackground=WHITE,
            relief="flat",
            bd=0
        )
        self.rider_entry.pack(fill="x", ipady=7, pady=3)
        self._entry_items.append((self.rider_entry, 12))
        self._set_placeholder()

        self.rider_controls = tk.Frame(self.rider_panel, bg=PANEL)
        self.rider_controls.pack(fill="x", pady=5)

        self.rider_count = self._label(
            self.rider_controls, "No passengers selected", 10, GRAY
        )
        self.rider_count.pack(side="left")

        self._button(
            self.rider_controls, "+ ADD RIDER", self.add_rider
        ).pack(side="right")

        self.rider_list = tk.Frame(self.rider_panel, bg=PANEL)
        self.rider_list.pack(fill="x")

        # Status cards
        self.status_container = tk.Frame(self, bg=BG)
        self.status_container.pack(fill="x", padx=35, pady=(5, 0))
        self._register_pack_padding(self.status_container, 35, 5)

        self.weather = self._create_status_card(
            self.status_container, "WEATHER",
            "Unavailable", "Connection required"
        )
        self.media = self._create_status_card(
            self.status_container, "MEDIA",
            "Ready", "No device connected"
        )
        self.bluetooth = self._create_status_card(
            self.status_container, "BLUETOOTH",
            "Offline", "No connection"
        )

        # Footer is packed last with side=bottom, keeping it anchored.
        self.footer = tk.Frame(self, bg=BG)
        self.footer.pack(
            side="bottom", fill="x", padx=35, pady=14
        )
        self._register_pack_padding(self.footer, 35, 14)

        self.notification = self._label(
            self.footer, "", 10, BLUE
        )
        self.notification.pack(side="left")

        self._button(
            self.footer, "AMBIENT MODE", self.ambient_mode,
            size=10, padx=14, pady=9
        ).pack(side="left", padx=8)

        self._button(
            self.footer, "START JOURNEY", self.start_journey,
            accent=True, size=10, padx=17, pady=9
        ).pack(side="right")

    # --------------------------------------------------------
    # Passenger input
    # --------------------------------------------------------

    def _set_placeholder(self):
        self.placeholder = "Enter passenger name..."
        self.rider_entry.insert(0, self.placeholder)

        def focus_in(_event):
            if self.rider_entry.get() == self.placeholder:
                self.rider_entry.delete(0, "end")
                self.rider_entry.configure(fg=WHITE)

        def focus_out(_event):
            if not self.rider_entry.get().strip():
                self.rider_entry.delete(0, "end")
                self.rider_entry.insert(0, self.placeholder)
                self.rider_entry.configure(fg=GRAY)

        self.rider_entry.bind("<FocusIn>", focus_in)
        self.rider_entry.bind("<FocusOut>", focus_out)
        self.rider_entry.bind("<Return>", lambda _event: self.add_rider())

    def add_rider(self):
        name = self.rider_entry.get().strip()

        if not name or name == self.placeholder:
            self.notify("Enter a passenger name")
            return

        if name.casefold() in [r.casefold() for r in self.riders]:
            self.notify("Passenger already added")
            return

        self.riders.append(name)
        self.rider_entry.delete(0, "end")
        self.rider_entry.configure(fg=WHITE)
        self.refresh_riders()
        self.notify(f"{name} added")

    def remove_rider(self, name):
        if name in self.riders:
            self.riders.remove(name)
        self.refresh_riders()
        self.notify(f"{name} removed")

    def refresh_riders(self):
        for child in self.rider_list.winfo_children():
            child.destroy()

        if not self.riders:
            self.rider_count.configure(
                text="No passengers selected", fg=GRAY
            )
            return

        self.rider_count.configure(
            text=f"{len(self.riders)} RIDER(S) SELECTED", fg=GREEN
        )

        for name in self.riders:
            row = tk.Frame(self.rider_list, bg=PANEL)
            row.pack(fill="x", pady=2)

            self._label(row, f"● {name}", 11, WHITE).pack(side="left")
            self._button(
                row, "REMOVE",
                lambda rider=name: self.remove_rider(rider),
                size=9, padx=11, pady=6
            ).pack(side="right")

    # --------------------------------------------------------
    # Status cards
    # --------------------------------------------------------

    def _create_status_card(self, parent, title, value, detail):
        card = tk.Frame(parent, bg=PANEL, padx=15, pady=13)
        card.pack(side="left", fill="both", expand=True, padx=4)
        self._register_frame_padding(card, 15, 13)

        self._label(card, title, 10, GRAY, True).pack(anchor="w")

        value_label = self._label(card, value, 17, WHITE, True)
        value_label.pack(anchor="w", pady=(9, 3))

        detail_label = self._label(card, detail, 9, GRAY)
        detail_label.pack(anchor="w")

        return value_label, detail_label

    def set_status(self, service, connected):
        cards = {
            "weather": self.weather,
            "media": self.media,
            "bluetooth": self.bluetooth
        }
        if service not in cards:
            return

        value_label, detail_label = cards[service]
        setattr(self, f"{service}_connected", bool(connected))

        if connected:
            value_label.configure(text="Connected", fg=GREEN)
            detail_label.configure(text="Device available")
        else:
            defaults = {
                "weather": ("Unavailable", "Connection required"),
                "media": ("Ready", "No device connected"),
                "bluetooth": ("Offline", "No connection")
            }
            value, detail = defaults[service]
            value_label.configure(text=value, fg=WHITE)
            detail_label.configure(text=detail)

        count = sum((
            self.weather_connected,
            self.media_connected,
            self.bluetooth_connected
        ))

        status = "OFFLINE" if count == 0 else f"{count} CONNECTION(S) ACTIVE"
        self.connection_label.configure(
            text=f"v{WELCOME_VERSION}  •  ● {status}",
            fg=GREEN if count else GRAY
        )

    # --------------------------------------------------------
    # Clock and greeting
    # --------------------------------------------------------

    def _schedule_clock(self):
        self._update_clock()
        self._clock_job = self.after(1000, self._schedule_clock)

    def _update_clock(self):
        if not self.winfo_exists():
            return

        now = datetime.now()
        self.clock.configure(text=now.strftime("%I:%M %p"))
        self.date.configure(text=now.strftime("%A, %B %d, %Y"))

        if now.hour < 12:
            greeting = "GOOD MORNING"
        elif now.hour < 18:
            greeting = "GOOD AFTERNOON"
        else:
            greeting = "GOOD EVENING"

        self.greeting.configure(text=greeting)

    # --------------------------------------------------------
    # Notifications, ambient mode, and continue callback
    # --------------------------------------------------------

    def notify(self, message):
        self.notification.configure(text=message)

        if self._notice_job is not None:
            try:
                self.after_cancel(self._notice_job)
            except tk.TclError:
                pass

        self._notice_job = self.after(
            2500, lambda: self.notification.configure(text="")
        )

    def ambient_mode(self):
        window = tk.Toplevel(self)
        window.title("DRIVE OS - AMBIENT")
        window.configure(bg=BG)
        window.attributes("-fullscreen", True)

        clock = tk.Label(
            window, text="", font=("Arial", 76, "bold"),
            fg=BLUE, bg=BG
        )
        clock.pack(expand=True)

        date = tk.Label(
            window, text="", font=("Arial", 13),
            fg=GRAY, bg=BG
        )
        date.pack(pady=18)

        def refresh():
            if not window.winfo_exists():
                return
            now = datetime.now()
            clock.configure(text=now.strftime("%I:%M"))
            date.configure(text=now.strftime("%A, %B %d, %Y"))
            window.after(1000, refresh)

        window.bind("<Escape>", lambda _event: window.destroy())
        refresh()

    def start_journey(self):
        if self.on_continue:
            self.on_continue(self.riders.copy())
        else:
            self.notify("Welcome aboard. Drive safely.")

    def destroy(self):
        # Cancel scheduled callbacks cleanly before destroying widgets.
        for job in (self._resize_job, self._clock_job, self._notice_job):
            if job is not None:
                try:
                    self.after_cancel(job)
                except tk.TclError:
                    pass
        super().destroy()


# ============================================================
# Standalone development preview
# ============================================================

if __name__ == "__main__":
    root = tk.Tk()
    root.title(f"{APP_NAME} - WELCOME")
    root.geometry("1100x750")
    root.minsize(600, 450)
    root.configure(bg=BG)

    def journey_started(riders):
        print("Journey started")
        print("Riders:", riders)

    WelcomeModule(root, on_continue=journey_started)
    root.mainloop()