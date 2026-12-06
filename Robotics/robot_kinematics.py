# Programming Language: Python 3
# Forward and Inverse Position Kinematics
# (Cartesian, Cylindrical, Spherical) - all angles are in degrees

import math


def read_number(name):
    while True:
        try:
            value = float(input(f"  Enter {name}: "))
            if math.isfinite(value):
                return value
        except ValueError:
            pass
        print("  Invalid number, try again.")


def read_length(name):
    while True:
        value = read_number(name)
        if value >= 0:
            return value
        print("  This length cannot be negative.")


def read_choice(message, options):
    while True:
        choice = input(message).strip()
        if choice in options:
            return choice
        print("Invalid choice, try again.")


def clean(value):
    # avoid printing -0.000
    return 0.0 if abs(value) < 0.0005 else value


def print_matrix(T):
    print("\nTransformation matrix:")
    for row in T:
        print("  [" + "".join(f"{clean(v):10.3f}" for v in row) + " ]")


def print_location(x, y, z):
    print(f"\nLocation: px = {clean(x):.3f}, py = {clean(y):.3f}, pz = {clean(z):.3f}")


# ---------------- Cartesian ----------------
def cartesian_forward():
    print("\nEnter the parameters:")
    px = read_number("px")
    py = read_number("py")
    pz = read_number("pz")
    print_matrix([[1, 0, 0, px],
                  [0, 1, 0, py],
                  [0, 0, 1, pz],
                  [0, 0, 0, 1]])
    print_location(px, py, pz)


def cartesian_inverse():
    print("\nEnter the location:")
    x = read_number("x")
    y = read_number("y")
    z = read_number("z")
    print(f"\nParameters: px = {x:.3f}, py = {y:.3f}, pz = {z:.3f}")


# ---------------- Cylindrical ----------------
def cylindrical_forward():
    print("\nEnter the parameters:")
    r = read_length("r")
    alpha = math.radians(read_number("alpha (degrees)"))
    length = read_number("l")
    c, s = math.cos(alpha), math.sin(alpha)
    print_matrix([[c, -s, 0, r * c],
                  [s, c, 0, r * s],
                  [0, 0, 1, length],
                  [0, 0, 0, 1]])
    print_location(r * c, r * s, length)


def cylindrical_inverse():
    print("\nEnter the location:")
    x = read_number("x")
    y = read_number("y")
    z = read_number("z")
    r = math.hypot(x, y)
    alpha = math.degrees(math.atan2(y, x))
    print(f"\nParameters: r = {r:.3f}, alpha = {clean(alpha):.3f} deg, l = {clean(z):.3f}")
    if r == 0:
        print("Note: the point is on the z-axis, so any value of alpha works.")


# ---------------- Spherical ----------------
def spherical_forward():
    print("\nEnter the parameters:")
    r = read_length("r")
    beta = math.radians(read_number("beta (degrees)"))
    gamma = math.radians(read_number("gamma (degrees)"))
    cb, sb = math.cos(beta), math.sin(beta)
    cg, sg = math.cos(gamma), math.sin(gamma)
    x, y, z = r * sb * cg, r * sb * sg, r * cb
    print_matrix([[cb * cg, -sg, sb * cg, x],
                  [cb * sg, cg, sb * sg, y],
                  [-sb, 0, cb, z],
                  [0, 0, 0, 1]])
    print_location(x, y, z)


def spherical_inverse():
    print("\nEnter the location:")
    x = read_number("x")
    y = read_number("y")
    z = read_number("z")
    r = math.sqrt(x**2 + y**2 + z**2)
    if r == 0:
        print("\nr = 0. Note: beta and gamma can have any value.")
        return
    beta = math.degrees(math.atan2(math.hypot(x, y), z))
    gamma = math.degrees(math.atan2(y, x)) % 360
    print(f"\nSolution 1: r = {r:.3f}, beta = {clean(beta):.3f} deg, gamma = {clean(gamma):.3f} deg")
    print(f"Solution 2: r = {r:.3f}, beta = {clean(-beta):.3f} deg, gamma = {clean((gamma + 180) % 360):.3f} deg")
    if x == 0 and y == 0:
        print("Note: the point is on the z-axis, so any value of gamma works.")


# ---------------- Main program ----------------
def main():
    functions = {
        "1": ("Cartesian", cartesian_forward, cartesian_inverse),
        "2": ("Cylindrical", cylindrical_forward, cylindrical_inverse),
        "3": ("Spherical", spherical_forward, spherical_inverse),
    }
    while True:
        print("\n========== Robot Kinematics ==========")
        print("1) Cartesian")
        print("2) Cylindrical")
        print("3) Spherical")
        print("0) Exit")
        system = read_choice("Choose the coordinate system: ", ["0", "1", "2", "3"])
        if system == "0":
            break

        name, forward, inverse = functions[system]
        print(f"\n--- {name} ---")
        print("1) Forward  (parameters -> location)")
        print("2) Inverse  (location -> parameters)")
        kind = read_choice("Choose the analysis: ", ["1", "2"])

        if kind == "1":
            forward()
        else:
            inverse()


if __name__ == "__main__":
    main()
