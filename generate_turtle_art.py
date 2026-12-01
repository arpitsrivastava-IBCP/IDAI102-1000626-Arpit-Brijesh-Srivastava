"""
ShopImpact — Python Turtle Graphics Generator
Year 1 Python Programming Summative Assessment

This script uses real Python Turtle graphics to draw the "Eco Saver / Conscious Shopper"
reward badge. It creates an intricate eco leaf with branching veins, a circular
golden border, and a conscious shopping banner.

Deployment & Runtime Architecture:
- In a desktop environment with a graphical display (Tkinter / X11), running this
  script opens a real-time Turtle window and draws the badge step by step.
- In headless cloud environments (e.g. Streamlit Cloud, Linux Docker containers without
  an X server), Python's Tkinter window raises `_tkinter.TclError: no display name`.
- To ensure full compatibility across both local desktops and Streamlit Cloud,
  this script also includes a Turtle-to-SVG vector recorder that compiles the exact
  same turtle commands into 'turtle_eco_leaf.svg'.
"""

import math
import os
import sys

# ---------------------------------------------------------------------------
# 1. HEADLESS TURTLE VECTOR ENGINE
#    Translates Turtle primitives (forward, left, right, circle, fill) into SVG
# ---------------------------------------------------------------------------
class HeadlessTurtle:
    """
    Simulates Python Turtle geometry headlessly without requiring Tkinter / X11.
    Translates standard Turtle commands into pure SVG vector graphics.
    """
    def __init__(self, width=400, height=400):
        self.width = width
        self.height = height
        self.x = 0.0
        self.y = 0.0
        self.heading = 0.0  # 0 = East, 90 = North, 180 = West, 270 = South
        self.is_down = True
        self.current_pen_color = "#2D5A27"
        self.current_fill_color = "#4CAF50"
        self.current_pen_size = 2.0
        self.in_fill = False
        self.fill_points = []
        self.elements = []
        self.current_path = []

    def penup(self):
        self._flush_path()
        self.is_down = False

    def pendown(self):
        self.is_down = True

    def pensize(self, size):
        self._flush_path()
        self.current_pen_size = float(size)

    def pencolor(self, color):
        self._flush_path()
        self.current_pen_color = color

    def fillcolor(self, color):
        self.current_fill_color = color

    def color(self, pen, fill=None):
        self.pencolor(pen)
        if fill is not None:
            self.fillcolor(fill)
        else:
            self.fillcolor(pen)

    def setheading(self, angle):
        self.heading = float(angle) % 360.0

    def left(self, angle):
        self.heading = (self.heading + angle) % 360.0

    def right(self, angle):
        self.heading = (self.heading - angle) % 360.0

    def goto(self, new_x, new_y):
        new_x = float(new_x)
        new_y = float(new_y)
        if self.in_fill:
            self.fill_points.append((new_x, new_y))

        if self.is_down:
            if not self.current_path:
                self.current_path.append((self.x, self.y))
            self.current_path.append((new_x, new_y))
        else:
            self._flush_path()

        self.x = new_x
        self.y = new_y

    def forward(self, distance):
        rad = math.radians(self.heading)
        nx = self.x + distance * math.cos(rad)
        ny = self.y + distance * math.sin(rad)
        self.goto(nx, ny)

    def backward(self, distance):
        self.forward(-distance)

    def circle(self, radius, extent=360, steps=36):
        """Approximate Turtle circle using linear step segments."""
        step_len = 2.0 * math.pi * radius * (extent / 360.0) / steps
        step_ang = extent / steps
        for _ in range(steps):
            self.left(step_ang / 2.0)
            self.forward(step_len)
            self.left(step_ang / 2.0)

    def begin_fill(self):
        self._flush_path()
        self.in_fill = True
        self.fill_points = [(self.x, self.y)]

    def end_fill(self):
        self._flush_path()
        self.in_fill = False
        if len(self.fill_points) > 2:
            # Map Cartesian (0,0 center, +Y up) to SVG (0,0 top-left, +Y down)
            svg_pts = []
            cx = self.width / 2.0
            cy = self.height / 2.0
            for px, py in self.fill_points:
                sx = cx + px
                sy = cy - py
                svg_pts.append(f"{sx:.1f},{sy:.1f}")
            points_str = " ".join(svg_pts)
            elem = (
                f'<polygon points="{points_str}" fill="{self.current_fill_color}" '
                f'stroke="{self.current_pen_color}" stroke-width="{self.current_pen_size}" '
                f'stroke-linejoin="round"/>'
            )
            self.elements.append(elem)
        self.fill_points = []

    def _flush_path(self):
        if len(self.current_path) > 1:
            cx = self.width / 2.0
            cy = self.height / 2.0
            d_parts = []
            for i, (px, py) in enumerate(self.current_path):
                sx = cx + px
                sy = cy - py
                if i == 0:
                    d_parts.append(f"M {sx:.1f} {sy:.1f}")
                else:
                    d_parts.append(f"L {sx:.1f} {sy:.1f}")
            path_str = " ".join(d_parts)
            elem = (
                f'<path d="{path_str}" fill="none" stroke="{self.current_pen_color}" '
                f'stroke-width="{self.current_pen_size}" stroke-linecap="round" stroke-linejoin="round"/>'
            )
            self.elements.append(elem)
        self.current_path = []

    def write_text(self, text, font_size=12, fill="#2D5A27", bold=True):
        cx = self.width / 2.0 + self.x
        cy = self.height / 2.0 - self.y
        weight = "bold" if bold else "normal"
        elem = (
            f'<text x="{cx:.1f}" y="{cy:.1f}" font-family="Segoe UI, Arial, sans-serif" '
            f'font-size="{font_size}" font-weight="{weight}" fill="{fill}" '
            f'text-anchor="middle" dominant-baseline="middle">{text}</text>'
        )
        self.elements.append(elem)

    def to_svg(self):
        self._flush_path()
        body = "\n  ".join(self.elements)
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.width} {self.height}" '
            f'width="{self.width}" height="{self.height}">\n'
            f'  <defs>\n'
            f'    <radialGradient id="badgeGlow" cx="50%" cy="50%" r="50%">\n'
            f'      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.9"/>\n'
            f'      <stop offset="100%" stop-color="#F4EEDB" stop-opacity="0.3"/>\n'
            f'    </radialGradient>\n'
            f'  </defs>\n'
            f'  <!-- ShopImpact Turtle Eco Badge Canvas -->\n'
            f'  {body}\n'
            f'</svg>'
        )


# ---------------------------------------------------------------------------
# 2. TURTLE DRAWING ALGORITHM (Standard turtle commands)
# ---------------------------------------------------------------------------
def draw_eco_leaf(t):
    """
    Executes the Turtle drawing algorithm for the Eco Saver badge:
    1. Outer badge medal background with decorative gold ring.
    2. Deep green inner circular frame.
    3. Curved central stem.
    4. Lush green organic leaf with natural arc curves.
    5. Intricate leaf veins branching from the main stem.
    6. Fresh morning dewdrop.
    7. Conscious Shopper award banner text.
    """
    # --- 1. Outer Medal & Golden Decorative Ring ---
    t.penup()
    t.goto(0, -170)
    t.setheading(0)
    t.color("#C29D38", "#FAF7EE")
    t.pensize(5)
    t.pendown()
    t.begin_fill()
    t.circle(170)
    t.end_fill()

    # Inner Green Border Ring
    t.penup()
    t.goto(0, -155)
    t.setheading(0)
    t.color("#2D5A27", "#F0F6EE")
    t.pensize(4)
    t.pendown()
    t.begin_fill()
    t.circle(155)
    t.end_fill()

    # Decorative border ticks (turtle loop)
    t.pensize(2)
    t.pencolor("#8FAF82")
    for angle in range(0, 360, 30):
        t.penup()
        t.goto(0, 0)
        t.setheading(angle)
        t.forward(145)
        t.pendown()
        t.forward(8)
    t.penup()

    # --- 2. Curved Stem of the Eco Leaf ---
    t.goto(-10, -110)
    t.setheading(65)
    t.color("#3E6B27")
    t.pensize(6)
    t.pendown()
    # Gentle curve for stem
    for _ in range(12):
        t.forward(6)
        t.left(2)
    t.penup()

    # --- 3. The Eco Leaf Body ---
    t.goto(-15, -45)
    t.setheading(40)
    t.color("#1E4620", "#3E8E41")
    t.pensize(3)
    t.pendown()
    t.begin_fill()

    # Right side of leaf
    for _ in range(18):
        t.forward(7)
        t.left(3)

    # Leaf Tip Turn
    t.left(126)

    # Left side of leaf returning to base
    for _ in range(18):
        t.forward(7)
        t.left(3)

    t.end_fill()
    t.penup()

    # Inner lighter leaf overlay for depth and elegance
    t.goto(-12, -38)
    t.setheading(42)
    t.color("#5CB85C", "#66BB6A")
    t.pensize(1)
    t.pendown()
    t.begin_fill()
    for _ in range(15):
        t.forward(5.5)
        t.left(3)
    t.left(135)
    for _ in range(15):
        t.forward(5.5)
        t.left(3)
    t.end_fill()
    t.penup()

    # --- 4. Intricate Leaf Veins ---
    t.goto(-10, -35)
    t.setheading(68)
    t.color("#C8E6C9")
    t.pensize(3)
    t.pendown()
    # Central vein
    t.forward(80)
    t.penup()

    # Lateral Branching Veins (Right side)
    vein_branches_right = [
        ((-4, -12), 40, 22),
        ((3, 10), 45, 20),
        ((10, 30), 50, 16),
        ((16, 48), 55, 12),
    ]
    t.pensize(2)
    for pos, heading, length in vein_branches_right:
        t.goto(pos[0], pos[1])
        t.setheading(heading)
        t.pendown()
        t.forward(length)
        t.penup()

    # Lateral Branching Veins (Left side)
    vein_branches_left = [
        ((-6, -8), 95, 20),
        ((-1, 14), 100, 18),
        ((5, 33), 105, 15),
        ((12, 50), 110, 11),
    ]
    for pos, heading, length in vein_branches_left:
        t.goto(pos[0], pos[1])
        t.setheading(heading)
        t.pendown()
        t.forward(length)
        t.penup()

    # --- 5. Fresh Morning Water Droplet ---
    t.goto(15, 5)
    t.setheading(0)
    t.color("#29B6F6", "#81D4FA")
    t.pensize(2)
    t.pendown()
    t.begin_fill()
    t.circle(7)
    t.end_fill()
    t.penup()

    # Droplet shine highlight
    t.goto(13, 10)
    t.color("#FFFFFF")
    t.pensize(2)
    t.pendown()
    t.forward(2)
    t.penup()

    # --- 6. Banner & Award Text ---
    # Banner background bar
    t.goto(-110, -135)
    t.setheading(0)
    t.color("#C29D38", "#2D5A27")
    t.pensize(2)
    t.pendown()
    t.begin_fill()
    for _ in range(2):
        t.forward(220)
        t.left(90)
        t.forward(28)
        t.left(90)
    t.end_fill()
    t.penup()

    # Banner Text
    if hasattr(t, "write_text"):
        t.goto(0, -121)
        t.write_text("★ ECO SAVER BADGE ★", font_size=12, fill="#FFFFFF", bold=True)
        t.goto(0, 138)
        t.write_text("SHOPIMPACT", font_size=13, fill="#2D5A27", bold=True)
        t.goto(0, 120)
        t.write_text("CONSCIOUS SHOPPING", font_size=9, fill="#5B7A54", bold=False)


# ---------------------------------------------------------------------------
# 3. GENERATION RUNNER
# ---------------------------------------------------------------------------
def generate_assets(output_dir=None):
    """
    Renders the Turtle artwork into 'turtle_eco_leaf.svg'.
    If a desktop display is available and user requests it, will also display
    using the standard Python turtle GUI.
    """
    if output_dir is None:
        output_dir = os.path.dirname(os.path.abspath(__file__))

    svg_path = os.path.join(output_dir, "turtle_eco_leaf.svg")

    print(f"[ShopImpact Turtle] Generating vector Turtle graphics: {svg_path}")
    headless = HeadlessTurtle(width=380, height=380)
    draw_eco_leaf(headless)
    svg_content = headless.to_svg()

    with open(svg_path, "w", encoding="utf-8") as f:
        f.write(svg_content)

    print(f"[ShopImpact Turtle] Successfully created Turtle artwork: {svg_path} ({len(svg_content)} bytes)")
    return svg_path


def run_desktop_turtle():
    """
    Opens a real-time Turtle GUI window if running on a desktop with Tkinter.
    Raises RuntimeError if run in a headless environment.
    """
    try:
        import turtle
    except ImportError as e:
        raise RuntimeError("Python standard library 'turtle' is not available.") from e

    screen = turtle.Screen()
    screen.setup(450, 450)
    screen.title("ShopImpact — Real Python Turtle Eco Badge")
    screen.bgcolor("#FAF8F2")

    t = turtle.Turtle()
    t.speed(6)
    draw_eco_leaf(t)
    t.hideturtle()
    screen.mainloop()


if __name__ == "__main__":
    # When executed from terminal: generate the SVG and offer GUI preview if display exists
    generated_file = generate_assets()
    if "--gui" in sys.argv:
        print("Launching desktop Turtle window...")
        run_desktop_turtle()
