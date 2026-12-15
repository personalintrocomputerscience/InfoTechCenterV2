
import tkinter as tk
import subprocess
import sys
import os


# ---------------- CONFIGURATION ----------------

BG = "#030609"
PANEL = "#0b1420"
TEXT = "#e8f1f5"
MUTED = "#687586"
CYAN = "#36e9e5"


# ---------------- MAIN APPLICATION ----------------

class HomeDashboard:

    def __init__(self, root):

        self.root = root
        self.root.title("Fuel Dashboard")
        self.root.geometry("850x750")
        self.root.minsize(400, 500)
        self.root.configure(bg=BG)

        self.current_page = "Welcome"

        # ---------------- NAVIGATION BAR ----------------

        self.navbar = tk.Frame(
            root,
            bg=PANEL,
            height=65
        )

        self.navbar.pack_propagate(False)

        self.buttons = {}

        for name in ["Music", "Bluetooth", "Weather", "Fuel"]:

            button = tk.Button(
                self.navbar,
                text=name,
                command=lambda page=name: self.navigate(page),
                bg=PANEL,
                fg=CYAN,
                activebackground="#17283a",
                activeforeground="white",
                relief="flat",
                bd=0,
                font=("Arial", 11, "bold"),
                cursor="hand2"
            )

            button.pack(
                side="left",
                expand=True,
                fill="both",
                padx=3,
                pady=8
            )

            self.buttons[name] = button

        # ---------------- MAIN PAGE CONTAINER ----------------

        self.container = tk.Frame(
            root,
            bg=BG
        )

        self.container.pack(
            fill="both",
            expand=True
        )

        # Start with Welcome page
        self.show_welcome()

    # ---------------- CLEAR PAGE ----------------

    def clear_page(self):

        for widget in self.container.winfo_children():
            widget.destroy()

    # ---------------- WELCOME PAGE ----------------

    def show_welcome(self):

        self.current_page = "Welcome"

        self.navbar.pack_forget()
        self.clear_page()

        page = tk.Frame(
            self.container,
            bg=BG
        )

        page.pack(
            fill="both",
            expand=True
        )

        # Main title

        title = tk.Label(
            page,
            text="FUEL DASHBOARD",
            bg=BG,
            fg=CYAN,
            font=("Arial", 32, "bold")
        )

        title.pack(pady=(150, 15))

        # Subtitle

        subtitle = tk.Label(
            page,
            text="WELCOME TO YOUR JOURNEY",
            bg=BG,
            fg=TEXT,
            font=("Arial", 15, "bold")
        )

        subtitle.pack(pady=10)

        # Description

        description = tk.Label(
            page,
            text="Your personal dashboard for the road ahead.",
            bg=BG,
            fg=MUTED,
            font=("Arial", 11)
        )

        description.pack(pady=15)

        # Start button

        start_button = tk.Button(
            page,
            text="START JOURNEY",
            command=self.start_journey,
            bg="#102333",
            fg=CYAN,
            activebackground="#173344",
            activeforeground="white",
            relief="flat",
            bd=0,
            font=("Arial", 14, "bold"),
            cursor="hand2",
            padx=35,
            pady=15
        )

        start_button.pack(pady=35)

    # ---------------- START JOURNEY ----------------

    def start_journey(self):

        self.navbar.pack(
            fill="x",
            before=self.container
        )

        self.show_page("Home")

    # ---------------- NAVIGATION ----------------

    def navigate(self, page):

        # Fuel opens a separate Python file

        if page == "Fuel":

            fuel_file = os.path.join(
                os.path.dirname(os.path.abspath(__file__)),
                "Fuel.py"
            )

            if os.path.exists(fuel_file):

                try:
                    subprocess.Popen(
                        [sys.executable, fuel_file]
                    )

                except Exception as error:
                    print("Could not open Fuel.py:", error)

            else:
                print("Fuel.py was not found!")

            return

        # Other pages stay in this window

        self.show_page(page)

    # ---------------- PAGE NAVIGATION ----------------

    def show_page(self, page):

        self.current_page = page

        self.clear_page()

        # Update navigation button appearance

        for name, button in self.buttons.items():

            if name == page:

                button.configure(
                    bg="#173344",
                    fg="white"
                )

            else:

                button.configure(
                    bg=PANEL,
                    fg=CYAN
                )

        # Display selected page

        if page == "Home":
            self.create_home()

        elif page == "Music":

            self.create_placeholder(
                "MUSIC",
                "Music Player",
                "Your music controls will appear here."
            )

        elif page == "Bluetooth":

            self.create_placeholder(
                "BLUETOOTH",
                "Bluetooth Connections",
                "Your Bluetooth connection controls will appear here."
            )

        elif page == "Weather":

            self.create_placeholder(
                "WEATHER",
                "Weather Dashboard",
                "Weather information will appear here."
            )

    # ---------------- HOME PAGE ----------------

    def create_home(self):

        page = tk.Frame(
            self.container,
            bg=BG
        )

        page.pack(
            fill="both",
            expand=True
        )

        # Heading

        title = tk.Label(
            page,
            text="FUEL DASHBOARD",
            bg=BG,
            fg=CYAN,
            font=("Arial", 27, "bold")
        )

        title.pack(pady=(70, 10))

        # Subtitle

        subtitle = tk.Label(
            page,
            text="WELCOME HOME",
            bg=BG,
            fg=MUTED,
            font=("Arial", 12, "bold")
        )

        subtitle.pack(pady=5)

        # Description

        description = tk.Label(
            page,
            text="Select an option to get started.",
            bg=BG,
            fg=TEXT,
            font=("Arial", 11)
        )

        description.pack(pady=20)

        # Home shortcut buttons

        shortcuts = tk.Frame(
            page,
            bg=BG
        )

        shortcuts.pack(
            fill="x",
            padx=30,
            pady=30
        )

        for name in ["Music", "Bluetooth", "Weather", "Fuel"]:

            button = tk.Button(
                shortcuts,
                text=name,
                command=lambda selected=name: self.navigate(selected),
                bg="#102333",
                fg=CYAN,
                activebackground="#173344",
                activeforeground="white",
                relief="flat",
                bd=0,
                font=("Arial", 13, "bold"),
                cursor="hand2",
                height=2
            )

            button.pack(
                fill="x",
                pady=7
            )

    # ---------------- PLACEHOLDER PAGES ----------------

    def create_placeholder(self, heading, title, description):

        page = tk.Frame(
            self.container,
            bg=BG
        )

        page.pack(
            fill="both",
            expand=True
        )

        # Page heading

        tk.Label(
            page,
            text=heading,
            bg=BG,
            fg=CYAN,
            font=("Arial", 25, "bold")
        ).pack(pady=(70, 25))

        # Page title

        tk.Label(
            page,
            text=title,
            bg=BG,
            fg=TEXT,
            font=("Arial", 17, "bold")
        ).pack(pady=10)

        # Description

        tk.Label(
            page,
            text=description,
            bg=BG,
            fg=MUTED,
            font=("Arial", 11),
            wraplength=500
        ).pack(pady=10)

        # Home button

        tk.Button(
            page,
            text="HOME",
            command=lambda: self.show_page("Home"),
            bg="#102333",
            fg=CYAN,
            activebackground="#173344",
            activeforeground="white",
            relief="flat",
            font=("Arial", 11, "bold"),
            cursor="hand2",
            padx=25,
            pady=8
        ).pack(pady=30)


# ---------------- START APPLICATION ----------------

if __name__ == "__main__":

    root = tk.Tk()

    app = HomeDashboard(root)

    root.mainloop()
