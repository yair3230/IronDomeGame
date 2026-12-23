# Window & timing
WIDTH, HEIGHT = 960, 620
FPS = 60
GROUND_Y = HEIGHT - 70
BATTERY_POS = (WIDTH // 2, GROUND_Y - 12)

# Colors
BG_TOP = (8, 14, 28)
BG_BOTTOM = (18, 30, 52)
RADAR_GREEN = (45, 220, 120)
HUD_TEXT = (220, 235, 250)
MUTED = (120, 145, 175)
ACCENT_BLUE = (70, 170, 255)
ROCKET_RED = (255, 85, 85)
INTERCEPTOR_GOLD = (255, 220, 90)
SUCCESS_GREEN = (70, 235, 130)
WARN_ORANGE = (255, 165, 60)

# Level definitions
LEVELS = {
    1: {
        "name": "Level 1",
        "description": "Output 'Level 1' and numbers 0 to 9",
        "brief": [
            "Print \"Level 1\" on the first line.",
            "Then print every number from 0 to 9 (one per line).",
        ],
        "expected": ["Level 1"] + [str(n) for n in range(10)],
        "friendly": [],
    },
    2: {
        "name": "Level 2",
        "description": "Output 'Level 2' and numbers 0 to 29 (skip 10–20)",
        "brief": [
            "Print \"Level 2\" on the first line.",
            "Then print numbers from 0 to 29 (one per line),",
            "skipping all numbers from 10 to 20 (friendly airplanes).",
        ],
        "expected": ["Level 2"]
        + [str(n) for n in range(30) if not (10 <= n <= 20)],
        "friendly": [str(n) for n in range(10, 21)],
    },
    3: {
        "name": "Level 3",
        "description": "Output 'Level 3' and codes 00–05, 10–15, 20–25",
        "brief": [
            "Print \"Level 3\" on the first line.",
            "Then print 00 to 05, 10 to 15, and 20 to 25",
            "(one per line, in order).",
        ],
        "expected": ["Level 3"]
        + [f"{row}{col}" for row in range(3) for col in range(0, 6)],
        "friendly": [],
    },
}