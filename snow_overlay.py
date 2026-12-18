import ctypes
from ctypes import wintypes
import math
import random
import threading
import tkinter as tk
from PIL import Image, ImageDraw
import pystray


CONFIG = {
    "flake_count": 95,          # Total snowflakes on screen
    "crystal_ratio": 0.35,      # 0.35 = 35% star crystals, 65% round flakes
    "pile_growth": 1.4,         # Height added per hit (was 0.35 -> 4x faster!)
    "max_pile_height": 55,      # Max snow height at bottom (in pixels)
    "bin_width": 6,             # Width of each snowdrift segment (smaller = smoother)
}

SNOW_COLORS = ["#94A3B8", "#CBD5E1", "#E2E8F0", "#FFFFFF"]
CRYSTAL_CHARS = ["❄", "❅", "✻"]

GWL_EXSTYLE = -20
WS_EX_LAYERED = 0x00080000
WS_EX_TRANSPARENT = 0x00000020

VK_CONTROL = 0x11
VK_MENU = 0x12


class SYSTEM_POWER_STATUS(ctypes.Structure):
    _fields_ = [
        ("ACLineStatus", wintypes.BYTE),
        ("BatteryFlag", wintypes.BYTE),
        ("BatteryLifePercent", wintypes.BYTE),
        ("SystemStatusFlag", wintypes.BYTE),
        ("BatteryLifeTime", wintypes.DWORD),
        ("BatteryFullLifeTime", wintypes.DWORD),
    ]


def is_on_battery():
    status = SYSTEM_POWER_STATUS()
    if ctypes.windll.kernel32.GetSystemPowerStatus(ctypes.byref(status)):
        return status.ACLineStatus == 0
    return False


def setup_window(root, width, height):
    root.overrideredirect(True)
    root.attributes("-topmost", True)
    root.attributes("-transparentcolor", "#000001")
    root.geometry(f"{width}x{height}+0+0")

    root.update_idletasks()
    hwnd = ctypes.windll.user32.GetParent(root.winfo_id())
    style = ctypes.windll.user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
    ctypes.windll.user32.SetWindowLongW(
        hwnd, GWL_EXSTYLE, style | WS_EX_LAYERED | WS_EX_TRANSPARENT
    )


def create_snowflakes(canvas, width, height):
    flakes = []
    for _ in range(CONFIG["flake_count"]):
        depth = random.randint(0, 3)
        r = depth + 1
        speed = 1.4 + depth * 1.1 + random.uniform(0.0, 0.5)
        color = SNOW_COLORS[depth]
        x = random.randint(0, width)
        y = random.randint(0, height)
        sway = random.uniform(0.4, 1.3)
        phase = random.uniform(0, math.tau)
        phase_speed = random.uniform(0.03, 0.08)

        is_crystal = random.random() < CONFIG["crystal_ratio"]
        if is_crystal:
            font_size = 8 + depth * 3  # Scales crystal size by depth (8pt to 17pt)
            flake_id = canvas.create_text(
                x,
                y,
                text=random.choice(CRYSTAL_CHARS),
                fill=color,
                font=("Segoe UI Symbol", font_size),
            )
        else:
            flake_id = canvas.create_oval(
                x - r, y - r, x + r, y + r, fill=color, outline=""
            )

        flakes.append({
            "id": flake_id,
            "is_crystal": is_crystal,
            "x": x,
            "y": y,
            "r": r,
            "speed": speed,
            "sway": sway,
            "phase": phase,
            "phase_speed": phase_speed,
        })
    return flakes


def update_snow_pile(canvas, pile, pile_id, bin_width, width, height):
    for i in range(1, len(pile) - 1):
        avg = (pile[i - 1] + pile[i] + pile[i + 1]) / 3.0
        pile[i] = pile[i] * 0.85 + avg * 0.15

    points = [0, height]
    for i, h in enumerate(pile):
        points.extend([i * bin_width, height - h])
    points.extend([width, height - pile[-1], width, height])
    canvas.coords(pile_id, *points)


def animate_snow(root, canvas, state):
    on_batt = is_on_battery()
    delay = 50 if on_batt else 33
    speed_scale = 1.4 if on_batt else 1.0

    if state["running"]:
        width = state["width"]
        height = state["height"]
        bin_width = CONFIG["bin_width"]
        max_h = CONFIG["max_pile_height"]
        growth = CONFIG["pile_growth"]
        pile = state["pile"]
        pile_changed = False

        for flake in state["flakes"]:
            flake["phase"] += flake["phase_speed"] * speed_scale
            dx = math.sin(flake["phase"]) * flake["sway"]
            dy = flake["speed"] * speed_scale

            flake["x"] = (flake["x"] + dx) % width
            flake["y"] += dy

            bin_idx = min(int(flake["x"] // bin_width), len(pile) - 1)
            ground_y = height - pile[bin_idx]

            if flake["y"] >= ground_y:
                # Deposit snow on center bin + slight spillover to neighbors
                if pile[bin_idx] < max_h:
                    pile[bin_idx] = min(max_h, pile[bin_idx] + growth)
                    if bin_idx > 0:
                        pile[bin_idx - 1] = min(max_h, pile[bin_idx - 1] + growth * 0.5)
                    if bin_idx < len(pile) - 1:
                        pile[bin_idx + 1] = min(max_h, pile[bin_idx + 1] + growth * 0.5)
                    pile_changed = True

                flake["y"] = random.uniform(-15, 0)
                flake["x"] = random.randint(0, width)

            if flake["is_crystal"]:
                canvas.coords(flake["id"], flake["x"], flake["y"])
            else:
                r = flake["r"]
                canvas.coords(
                    flake["id"],
                    flake["x"] - r,
                    flake["y"] - r,
                    flake["x"] + r,
                    flake["y"] + r,
                )

        if pile_changed:
            update_snow_pile(
                canvas, pile, state["pile_id"], bin_width, width, height
            )

    root.after(delay, animate_snow, root, canvas, state)


def toggle_snow(root, state):
    state["running"] = not state["running"]
    if state["running"]:
        root.deiconify()
    else:
        root.withdraw()


def clear_pile(canvas, state):
    for i in range(len(state["pile"])):
        state["pile"][i] = 0.0
    update_snow_pile(
        canvas,
        state["pile"],
        state["pile_id"],
        CONFIG["bin_width"],
        state["width"],
        state["height"],
    )


def quit_app(root, tray_icon):
    tray_icon.stop()
    root.destroy()


def poll_hotkeys(root, state, tray_icon):
    user32 = ctypes.windll.user32
    ctrl_down = user32.GetAsyncKeyState(VK_CONTROL) & 0x8000
    alt_down = user32.GetAsyncKeyState(VK_MENU) & 0x8000
    s_down = user32.GetAsyncKeyState(ord("S")) & 0x8000
    q_down = user32.GetAsyncKeyState(ord("Q")) & 0x8000

    if ctrl_down and alt_down and q_down:
        quit_app(root, tray_icon)
        return

    toggle_combo = bool(ctrl_down and alt_down and s_down)
    if toggle_combo and not state["toggle_held"]:
        toggle_snow(root, state)
    state["toggle_held"] = toggle_combo

    root.after(100, poll_hotkeys, root, state, tray_icon)


def make_tray_image():
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.ellipse((6, 6, 58, 58), fill=(14, 165, 233, 255))
    draw.line((32, 14, 32, 50), fill=(255, 255, 255, 255), width=4)
    draw.line((14, 32, 50, 32), fill=(255, 255, 255, 255), width=4)
    draw.line((19, 19, 45, 45), fill=(255, 255, 255, 255), width=3)
    draw.line((45, 19, 19, 45), fill=(255, 255, 255, 255), width=3)
    return img


def start_tray(root, canvas, state):
    menu = pystray.Menu(
        pystray.MenuItem(
            "Pause / Resume (Ctrl+Alt+S)",
            lambda: root.after(0, toggle_snow, root, state),
        ),
        pystray.MenuItem(
            "Clear Bottom Snow",
            lambda: root.after(0, clear_pile, canvas, state),
        ),
        pystray.MenuItem(
            "Quit (Ctrl+Alt+Q)",
            lambda: root.after(0, quit_app, root, icon),
        ),
    )
    icon = pystray.Icon("DesktopSnow", make_tray_image(), "Desktop Snow", menu)
    threading.Thread(target=icon.run, daemon=True).start()
    return icon


def main():
    root = tk.Tk()
    width = root.winfo_screenwidth()
    height = root.winfo_screenheight()

    setup_window(root, width, height)

    canvas = tk.Canvas(
        root, width=width, height=height, bg="#000001", highlightthickness=0
    )
    canvas.pack()

    bin_width = CONFIG["bin_width"]
    num_bins = (width // bin_width) + 2
    pile = [0.0] * num_bins
    pile_id = canvas.create_polygon(
        0, height, width, height, fill="#F8FAFC", outline=""
    )

    flakes = create_snowflakes(canvas, width, height)

    state = {
        "running": True,
        "toggle_held": False,
        "width": width,
        "height": height,
        "pile": pile,
        "pile_id": pile_id,
        "flakes": flakes,
    }

    tray_icon = start_tray(root, canvas, state)
    animate_snow(root, canvas, state)
    poll_hotkeys(root, state, tray_icon)
    root.mainloop()


if __name__ == "__main__":
    main()
