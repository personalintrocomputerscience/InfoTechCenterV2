
import tkinter as tk
import subprocess
import sys
import os
from datetime import datetime


# ---------------- CONFIGURATION ----------------

BG = "#030609"
PANEL = "#0b1420"
PANEL_LIGHT = "#102333"
TEXT = "#e8f1f5"
MUTED = "#8997a5"
CYAN = "#36e9e5"
WARNING = "#ffcc55"

APP_FOLDER = os.path.dirname(os.path.abspath(__file__))


# ---------------- MAIN APPLICATION ----------------

class HomeDashboard:

    def __init__(self, root):

        self.root = root
        self.root.title("Fuel Dashboard")
        self.root.geometry("900x700")
        self.root.minsize(550, 550)
        self.root.configure(bg=BG)

        self.current_page = "Welcome"
        self.clock_job = None
        self.fuel_process = None

        self.container = tk.Frame(root, bg=BG)
        self.container.pack(fill="both", expand=True)

        self.root.protocol("WM_DELETE_WINDOW", self.close_application)

        self.show_welcome()

    # ---------------- CLEAR PAGE ----------------

    def clear_page(self):

        if self.clock_job:
            self.root.after_cancel(self.clock_job)
            self.clock_job = None

        for widget in self.container.winfo_children():
            widget.destroy()

    # ---------------- LIVE CLOCK ----------------

    def update_clock(self, label):

        if not label.winfo_exists():
            return

        current_time = datetime.now().strftime("%I:%M %p")

        label.config(text=current_time)

        self.clock_job = self.root.after(
            1000,
            lambda: self.update_clock(label)
        )

    # ---------------- BUTTON STYLE ----------------

    def make_button(
        self,
        parent,
        text,
        command,
        bg=PANEL_LIGHT,
        fg=CYAN,
        font=("Arial", 13, "bold")
    ):

        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=bg,
            fg=fg,
            activebackground="#1b3a4c",
            activeforeground="white",
            relief="flat",
            bd=0,
            font=font,
            cursor="hand2",
            padx=15,
            pady=12
        )

    # ---------------- WELCOME PAGE ----------------

    def show_welcome(self):

        self.current_page = "Welcome"
        self.clear_page()

        page = tk.Frame(self.container, bg=BG)
        page.pack(fill="both", expand=True, padx=25, pady=25)

        border = tk.Frame(
            page,
            bg=BG,
            highlightbackground=CYAN,
            highlightthickness=2
        )
        border.pack(fill="both", expand=True)

        tk.Label(
            border,
            text="WELCOME",
            bg=BG,
            fg=TEXT,
            font=("Arial", 30, "bold")
        ).pack(pady=(65, 20))

        # Live clock

        time_box = tk.Frame(
            border,
            bg=PANEL,
            highlightbackground=CYAN,
            highlightthickness=2
        )
        time_box.pack(pady=5)

        clock_label = tk.Label(
            time_box,
            text="",
            bg=PANEL,
            fg=CYAN,
            font=("Arial", 32, "bold"),
            padx=35,
            pady=20
        )
        clock_label.pack()

        self.update_clock(clock_label)

        tk.Label(
            border,
            text="Your personal dashboard for the road ahead.",
            bg=BG,
            fg=MUTED,
            font=("Arial", 11)
        ).pack(pady=(45, 15))

        self.make_button(
            border,
            "START YOUR JOURNEY",
            self.show_warning,
            font=("Arial", 15, "bold")
        ).pack(pady=30)

    # ---------------- WARNING PAGE ----------------

    def show_warning(self):

        self.current_page = "Warning"
        self.clear_page()

        page = tk.Frame(self.container, bg=BG)
        page.pack(fill="both", expand=True, padx=25, pady=25)

        border = tk.Frame(
            page,
            bg=BG,
            highlightbackground=WARNING,
            highlightthickness=2
        )
        border.pack(fill="both", expand=True)

        tk.Label(
            border,
            text="WARNING",
            bg=BG,
            fg=WARNING,
            font=("Arial", 34, "bold")
        ).pack(pady=(75, 20))

        tk.Label(
            border,
            text="⚠",
            bg=BG,
            fg=WARNING,
            font=("Arial", 75, "bold")
        ).pack(pady=5)

        tk.Label(
            border,
            text="Drive safely and wear your\nseatbelt.",
            bg=BG,
            fg=TEXT,
            font=("Arial", 20),
            justify="center"
        ).pack(pady=25)

        self.make_button(
            border,
            "I UNDERSTAND - CONTINUE",
            self.show_home,
            bg="#173344"
        ).pack(pady=30)

    # ---------------- HOME PAGE ----------------

    def show_home(self):

        self.current_page = "Home"
        self.clear_page()

        page = tk.Frame(self.container, bg=BG)
        page.pack(fill="both", expand=True, padx=20, pady=20)

        # Navigation buttons

        navigation = tk.Frame(page, bg=BG)
        navigation.pack(fill="x", pady=(5, 25))

        shortcuts = [
            ("♫  Music", "Music"),
            ("ᛒ  Bluetooth", "Bluetooth"),
            ("☀  Weather", "Weather"),
            ("⛽  Fuel", "Fuel")
        ]

        for text, name in shortcuts:

            self.make_button(
                navigation,
                text,
                lambda selected=name: self.navigate(selected),
                font=("Arial", 11, "bold")
            ).pack(
                side="left",
                expand=True,
                fill="x",
                padx=4,
                pady=5
            )

        # Clock panel

        clock_panel = tk.Frame(
            page,
            bg=PANEL,
            highlightbackground=CYAN,
            highlightthickness=2
        )
        clock_panel.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=15
        )

        tk.Label(
            clock_panel,
            text="TIME",
            bg=PANEL,
            fg=CYAN,
            font=("Arial", 20, "bold")
        ).pack(pady=(65, 10))

        clock_label = tk.Label(
            clock_panel,
            text="",
            bg=PANEL,
            fg=TEXT,
            font=("Arial", 48, "bold")
        )
        clock_label.pack(pady=10)

        self.update_clock(clock_label)

        tk.Label(
            clock_panel,
            text="YOUR JOURNEY STARTS HERE",
            bg=PANEL,
            fg=MUTED,
            font=("Arial", 11, "bold")
        ).pack(pady=20)

        # Music panel

        music_panel = tk.Frame(page, bg=BG)
        music_panel.pack(fill="x", pady=(10, 15))

        tk.Label(
            music_panel,
            text="♫  MUSIC PLAYING",
            bg=BG,
            fg=CYAN,
            font=("Arial", 15, "bold")
        ).pack(pady=8)

        tk.Label(
            music_panel,
            text="Open Music to choose a song",
            bg=BG,
            fg=MUTED,
            font=("Arial", 10)
        ).pack(pady=5)

        controls = tk.Frame(music_panel, bg=BG)
        controls.pack(pady=8)

        for symbol, action in [
            ("◀", "previous"),
            ("▶", "play"),
            ("Ⅱ", "pause"),
            ("▶▶", "next")
        ]:

            self.make_button(
                controls,
                symbol,
                lambda selected=action: self.music_control(selected),
                font=("Arial", 13, "bold")
            ).pack(side="left", padx=5)

    # ---------------- NAVIGATION ----------------

    def navigate(self, page):

        filenames = {
            "Music": "Music.py",
            "Bluetooth": "Bluetooth.py",
            "Weather": "Weather.py",
            "Fuel": "Fuel.py"
        }

        filename = filenames.get(page)

        if not filename:
            return

        file_path = os.path.join(APP_FOLDER, filename)

        if not os.path.exists(file_path):
            self.show_message(f"{filename} was not found.")
            return

        # Fuel temporarily replaces the visible Home window

        if page == "Fuel":

            if self.fuel_process and self.fuel_process.poll() is None:
                self.show_message("Fuel is already open.")
                return

            try:
                self.fuel_process = subprocess.Popen(
                    [sys.executable, file_path],
                    cwd=APP_FOLDER
                )

                self.root.withdraw()

                self.check_fuel_closed()

            except Exception as error:
                self.root.deiconify()
                self.show_message(
                    f"Could not open Fuel.py:\n{error}"
                )

            return

        # Other modules open separately

        try:
            subprocess.Popen(
                [sys.executable, file_path],
                cwd=APP_FOLDER
            )

        except Exception as error:
            self.show_message(
                f"Could not open {filename}:\n{error}"
            )

    # ---------------- CHECK FUEL WINDOW ----------------

    def check_fuel_closed(self):

        if self.fuel_process is None:
            return

        if self.fuel_process.poll() is None:

            self.root.after(
                500,
                self.check_fuel_closed
            )

        else:

            self.fuel_process = None

            self.root.deiconify()
            self.root.lift()

    # ---------------- MUSIC CONTROLS ----------------

    def music_control(self, action):

        self.show_message(
            "The dashboard music controls are not connected yet.\n"
            "Open Music to control playback."
        )

    # ---------------- MESSAGE ----------------

    def show_message(self, message):

        popup = tk.Toplevel(self.root)
        popup.title("Fuel Dashboard")
        popup.configure(bg=PANEL)
        popup.geometry("350x160")
        popup.transient(self.root)
        popup.grab_set()

        tk.Label(
            popup,
            text=message,
            bg=PANEL,
            fg=TEXT,
            font=("Arial", 11),
            wraplength=300,
            justify="center"
        ).pack(expand=True, padx=15, pady=15)

        self.make_button(
            popup,
            "OK",
            popup.destroy
        ).pack(pady=(0, 15))

    # ---------------- CLOSE APPLICATION ----------------

    def close_application(self):

        if self.fuel_process and self.fuel_process.poll() is None:
            self.fuel_process.terminate()

        self.root.destroy()


# ---------------- START APPLICATION ----------------

if __name__ == "__main__":

    root = tk.Tk()

    app = HomeDashboard(root)

    root.mainloop()
