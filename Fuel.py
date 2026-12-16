
import tkinter as tk
import math


# ---------------- CONFIGURATION ----------------

BG = "#030609"
CYAN = (54, 239, 235)
BLUE = (34, 48, 91)

TEXT = "#e8f1f5"
MUTED = "#687586"


# ---------------- COLOR BLENDING ----------------

def blend(start_color, end_color, amount):

    values = [
        round(
            start_color[i] +
            (end_color[i] - start_color[i]) * amount
        )
        for i in range(3)
    ]

    return "#{:02x}{:02x}{:02x}".format(*values)


# ---------------- MAIN APPLICATION ----------------

class FuelGauge:

    def __init__(self, root):

        self.root = root
        self.root.title("Fuel Dashboard")

        # Open maximized every time
        self.root.state("zoomed")

        self.root.minsize(550, 550)
        self.root.configure(bg=BG)

        self.level = 72.0
        self.resize_job = None

        # ---------------- HEADER ----------------

        self.header = tk.Label(
            root,
            text="FUEL DASHBOARD",
            bg=BG,
            fg="#36e9e5",
            font=("Arial", 20, "bold")
        )

        self.header.pack(pady=(15, 8))

        # ---------------- MAIN CANVAS ----------------

        self.canvas = tk.Canvas(
            root,
            bg=BG,
            highlightthickness=0
        )

        self.canvas.pack(
            fill="both",
            expand=True
        )

        # ---------------- BOTTOM CONTROLS ----------------

        self.controls = tk.Frame(
            root,
            bg=BG
        )

        self.controls.pack(
            fill="x",
            padx=60,
            pady=(5, 25)
        )

        self.fuel_label = tk.Label(
            self.controls,
            text="FUEL LEVEL",
            bg=BG,
            fg=MUTED,
            font=("Arial", 11, "bold")
        )

        self.fuel_label.pack(anchor="w")

        self.slider = tk.Scale(
            self.controls,
            from_=0,
            to=100,
            orient="horizontal",
            showvalue=False,
            command=self.change_level,
            bg=BG,
            fg=TEXT,
            troughcolor="#172238",
            activebackground="#42e9e5",
            highlightthickness=0,
            bd=0,
            sliderlength=25,
            resolution=1
        )

        self.slider.set(self.level)

        self.slider.pack(fill="x")

        # ---------------- RESIZE EVENT ----------------

        self.canvas.bind(
            "<Configure>",
            self.on_resize
        )

        # Initial drawing
        self.root.after(100, self.draw)

    # ---------------- RESIZING ----------------

    def on_resize(self, event):

        if self.resize_job is not None:

            self.root.after_cancel(
                self.resize_job
            )

        self.resize_job = self.root.after(
            30,
            self.draw
        )

    # ---------------- FUEL CONTROL ----------------

    def change_level(self, value):

        self.level = float(value)

        self.draw()

    # ---------------- POSITION ----------------

    def point(self, cx, cy, radius, angle):

        radians = math.radians(angle)

        return (
            cx + radius * math.cos(radians),
            cy - radius * math.sin(radians)
        )

    # ---------------- DRAW ARC ----------------

    def draw_arc(
        self,
        cx,
        cy,
        radius,
        start_angle,
        end_angle,
        line_width,
        color_function
    ):

        steps = 180
        points = []

        for i in range(steps + 1):

            fraction = i / steps

            angle = (
                start_angle +
                (end_angle - start_angle) * fraction
            )

            points.append(
                self.point(
                    cx,
                    cy,
                    radius,
                    angle
                )
            )

        for i in range(steps):

            fraction = i / steps

            self.canvas.create_line(
                *points[i],
                *points[i + 1],
                fill=color_function(fraction),
                width=max(1, int(line_width)),
                capstyle=tk.ROUND
            )

    # ---------------- DRAW DASHBOARD ----------------

    def draw(self):

        self.resize_job = None

        canvas = self.canvas
        canvas.delete("all")

        width = canvas.winfo_width()
        height = canvas.winfo_height()

        if width < 50 or height < 50:
            return

        center_x = width / 2

        # Scale gauge to available canvas space

        radius = min(
            width * 0.29,
            height * 0.32
        )

        radius = max(25, radius)

        center_y = height * 0.42

        # Scale text and line sizes

        scale = min(
            width / 680,
            height / 570
        )

        scale = max(0.45, scale)

        arc_width = max(
            8,
            int(30 * scale)
        )

        # ---------------- BACKGROUND DOTS ----------------

        dot_gap = max(
            8,
            int(12 * scale)
        )

        for y in range(5, height, dot_gap):

            for x in range(5, width, dot_gap):

                canvas.create_oval(
                    x,
                    y,
                    x + 1,
                    y + 1,
                    fill="#101722",
                    outline=""
                )

        # ---------------- MAIN NEON ARC ----------------

        self.draw_arc(
            center_x,
            center_y,
            radius,
            222,
            -42,
            arc_width,
            lambda fraction: blend(
                CYAN,
                BLUE,
                fraction
            )
        )

        # ---------------- INNER ACCENT ARC ----------------

        self.draw_arc(
            center_x,
            center_y,
            radius - max(8, 24 * scale),
            222,
            -42,
            max(1, int(2 * scale)),
            lambda fraction: "#193044"
        )

        # ---------------- GAUGE TICK MARKS ----------------

        for value in range(0, 101, 10):

            angle = 222 - (264 * value / 100)

            x1, y1 = self.point(
                center_x,
                center_y,
                radius + 15 * scale,
                angle
            )

            x2, y2 = self.point(
                center_x,
                center_y,
                radius + 28 * scale,
                angle
            )

            canvas.create_line(
                x1,
                y1,
                x2,
                y2,
                fill="#36e9e5",
                width=max(1, int(3 * scale))
            )

            tx, ty = self.point(
                center_x,
                center_y,
                radius + 43 * scale,
                angle
            )

            canvas.create_text(
                tx,
                ty,
                text=str(value),
                fill=MUTED,
                font=(
                    "Arial",
                    max(7, int(10 * scale)),
                    "bold"
                )
            )

        # ---------------- NEEDLE ----------------

        needle_angle = (
            222 - (264 * self.level / 100)
        )

        needle_x, needle_y = self.point(
            center_x,
            center_y,
            radius * 0.73,
            needle_angle
        )

        canvas.create_line(
            center_x,
            center_y,
            needle_x,
            needle_y,
            fill="#ffffff",
            width=max(2, int(5 * scale)),
            capstyle=tk.ROUND
        )

        # ---------------- NEEDLE CENTER ----------------

        hub_size = max(
            6,
            13 * scale
        )

        canvas.create_oval(
            center_x - hub_size,
            center_y - hub_size,
            center_x + hub_size,
            center_y + hub_size,
            fill="#36e9e5",
            outline="#ffffff",
            width=max(1, int(2 * scale))
        )

        inner_size = hub_size * 0.38

        canvas.create_oval(
            center_x - inner_size,
            center_y - inner_size,
            center_x + inner_size,
            center_y + inner_size,
            fill="#ffffff",
            outline=""
        )

        # ---------------- PERCENTAGE ----------------

        percent_y = height * 0.78

        canvas.create_text(
            center_x,
            percent_y,
            text=f"{self.level:.0f}%",
            fill=TEXT,
            font=(
                "Arial",
                max(20, int(48 * scale)),
                "bold"
            )
        )

        # ---------------- FUEL LEVEL LABEL ----------------

        canvas.create_text(
            center_x,
            height * 0.88,
            text="FUEL LEVEL",
            fill="#36e9e5",
            font=(
                "Arial",
                max(8, int(12 * scale)),
                "bold"
            )
        )

        # ---------------- FUEL STATUS ----------------

        if self.level <= 20:

            status = "LOW FUEL"
            status_color = "#ff4545"

        elif self.level <= 50:

            status = "REFUEL SOON"
            status_color = "#ffbd45"

        else:

            status = "FUEL OK"
            status_color = "#36e9e5"

        canvas.create_text(
            center_x,
            height * 0.95,
            text=status,
            fill=status_color,
            font=(
                "Arial",
                max(10, int(17 * scale)),
                "bold"
            )
        )


# ---------------- START APPLICATION ----------------

if __name__ == "__main__":

    root = tk.Tk()

    app = FuelGauge(root)

    root.mainloop()
