# Programming Language: Python 3 (Tkinter GUI)
# Forward and Inverse Position Kinematics - all angles are in degrees

import math
import tkinter as tk

BG, PANEL, INK, MUTED, BLUE = "#EAF0F6", "#FFFFFF", "#14304A", "#5B7288", "#1565C0"

FIELDS = {
    ("Cartesian", "Forward"): ["px", "py", "pz"],
    ("Cylindrical", "Forward"): ["r", "alpha (deg)", "l"],
    ("Spherical", "Forward"): ["r", "beta (deg)", "gamma (deg)"],
}


def fmt(v):
    return f"{0.0 if abs(v) < 0.0005 else v:.3f}"


def matrix_text(T):
    return "\n".join("[" + "".join(f"{fmt(v):>10}" for v in row) + " ]" for row in T)


def forward(system, a, b, c):
    if system == "Cartesian":
        x, y, z = a, b, c
        R = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
    else:
        if a < 0:
            raise ValueError("r cannot be negative.")
        if system == "Cylindrical":
            ca, sa = math.cos(math.radians(b)), math.sin(math.radians(b))
            x, y, z = a * ca, a * sa, c
            R = [[ca, -sa, 0], [sa, ca, 0], [0, 0, 1]]
        else:
            cb, sb = math.cos(math.radians(b)), math.sin(math.radians(b))
            cg, sg = math.cos(math.radians(c)), math.sin(math.radians(c))
            x, y, z = a * sb * cg, a * sb * sg, a * cb
            R = [[cb * cg, -sg, sb * cg], [cb * sg, cg, sb * sg], [-sb, 0, cb]]
    T = [R[0] + [x], R[1] + [y], R[2] + [z], [0, 0, 0, 1]]
    return (f"Location\npx = {fmt(x)}\npy = {fmt(y)}\npz = {fmt(z)}\n\n"
            f"Transformation matrix\n{matrix_text(T)}")


def inverse(system, x, y, z):
    if system == "Cartesian":
        return f"Parameters\npx = {fmt(x)}\npy = {fmt(y)}\npz = {fmt(z)}"
    flat = math.hypot(x, y)
    if system == "Cylindrical":
        text = (f"Parameters\nr = {fmt(flat)}\n"
                f"alpha = {fmt(math.degrees(math.atan2(y, x)))} deg\nl = {fmt(z)}")
        return text + ("\n\nAny value of alpha works." if flat == 0 else "")
    r = math.hypot(flat, z)
    if r == 0:
        return "r = 0.000\nAny values of beta and gamma work."
    beta = math.degrees(math.atan2(flat, z))
    gamma = math.degrees(math.atan2(y, x)) % 360
    text = (f"Solution 1\nr = {fmt(r)}\nbeta = {fmt(beta)} deg\ngamma = {fmt(gamma)} deg\n\n"
            f"Solution 2\nr = {fmt(r)}\nbeta = {fmt(-beta)} deg\n"
            f"gamma = {fmt((gamma + 180) % 360)} deg")
    return text + ("\n\nAny value of gamma works." if flat == 0 else "")


root = tk.Tk()
root.title("Robot Kinematics")
root.configure(bg=BG)
root.resizable(False, False)

system = tk.StringVar(value="Cartesian")
kind = tk.StringVar(value="Forward")

tk.Label(root, text="Robot Kinematics Calculator", font=("Segoe UI", 18, "bold"),
         bg=INK, fg="white", pady=14).grid(row=0, column=0, columnspan=2, sticky="ew")

left = tk.Frame(root, bg=BG, padx=18, pady=14)
left.grid(row=1, column=0, sticky="n")


def heading(text):
    tk.Label(left, text=text, font=("Segoe UI", 11, "bold"), bg=BG, fg=INK).pack(anchor="w", pady=(8, 4))


def selector(variable, options):
    row = tk.Frame(left, bg=BG)
    row.pack(fill="x")
    for option in options:
        tk.Radiobutton(row, text=option, value=option, variable=variable, indicatoron=False,
                       command=lambda: refresh(), font=("Segoe UI", 10), width=11, pady=6,
                       bg=PANEL, fg=INK, selectcolor="#BBDEFB", relief="flat",
                       cursor="hand2").pack(side="left", expand=True, fill="x", padx=2)


heading("Coordinate system")
selector(system, ["Cartesian", "Cylindrical", "Spherical"])
heading("Analysis")
selector(kind, ["Forward", "Inverse"])

input_title = tk.Label(left, font=("Segoe UI", 11, "bold"), bg=BG, fg=INK)
input_title.pack(anchor="w", pady=(14, 4))

labels, entries = [], []
for _ in range(3):
    row = tk.Frame(left, bg=BG)
    row.pack(fill="x", pady=3)
    label = tk.Label(row, width=13, anchor="w", font=("Segoe UI", 10), bg=BG, fg=MUTED)
    label.pack(side="left")
    entry = tk.Entry(row, font=("Segoe UI", 12), relief="solid", bd=1)
    entry.pack(side="left", fill="x", expand=True, ipady=3)
    labels.append(label)
    entries.append(entry)

output = tk.Text(root, width=48, height=20, font=("Consolas", 11), bg=PANEL, fg=INK,
                 relief="flat", padx=14, pady=12)
output.grid(row=1, column=1, padx=(0, 18), pady=18)


def show(text):
    output.config(state="normal")
    output.delete("1.0", "end")
    output.insert("end", text)
    output.config(state="disabled")


def refresh():
    is_forward = kind.get() == "Forward"
    names = FIELDS[(system.get(), "Forward")] if is_forward else ["x", "y", "z"]
    input_title.config(text="Enter the parameters" if is_forward else "Enter the location")
    for label, entry, name in zip(labels, entries, names):
        label.config(text=name)
        entry.delete(0, "end")
    entries[0].focus()
    show("Fill in the three values, then press Calculate.")


def calculate(event=None):
    try:
        values = [float(e.get()) for e in entries]
        if not all(math.isfinite(v) for v in values):
            raise ValueError
    except ValueError:
        show("Please enter a valid number in all three boxes.")
        return
    try:
        solve = forward if kind.get() == "Forward" else inverse
        show(solve(system.get(), *values))
    except ValueError as error:
        show(str(error))


buttons = tk.Frame(left, bg=BG)
buttons.pack(fill="x", pady=(14, 0))
tk.Button(buttons, text="Calculate", command=calculate, font=("Segoe UI", 11, "bold"),
          bg=BLUE, fg="white", relief="flat", pady=6, cursor="hand2").pack(side="left", expand=True, fill="x", padx=2)
tk.Button(buttons, text="Clear", command=refresh, font=("Segoe UI", 11),
          bg=PANEL, fg=INK, relief="flat", pady=6, cursor="hand2").pack(side="left", padx=2, ipadx=12)

root.bind("<Return>", calculate)
refresh()
root.mainloop()
