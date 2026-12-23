import math
import random
import pygame
from logic.config import (
    ACCENT_BLUE,
    BATTERY_POS,
    BG_BOTTOM,
    BG_TOP,
    GROUND_Y,
    HEIGHT,
    HUD_TEXT,
    LEVELS,
    MUTED,
    RADAR_GREEN,
    ROCKET_RED,
    SUCCESS_GREEN,
    WARN_ORANGE,
    WIDTH,
    INTERCEPTOR_GOLD
)


def build_skyline():
    buildings = []
    x = 0
    while x < WIDTH:
        w = random.randint(36, 72)
        h = random.randint(38, 125)
        windows = []
        for wx in range(x + 8, x + w - 10, 12):
            for wy in range(GROUND_Y - h + 10, GROUND_Y - 12, 16):
                if random.random() < 0.45:
                    windows.append((wx, wy))
        buildings.append((pygame.Rect(x, GROUND_Y - h, w, h), windows))
        x += w + random.randint(4, 10)
    return buildings


def build_stars():
    return [
        (random.randint(0, WIDTH), random.randint(0, GROUND_Y - 140), random.randint(1, 2))
        for _ in range(75)
    ]


def draw_background(surface, stars, skyline, radar_angle):
    for y in range(0, GROUND_Y, 4):
        t = y / GROUND_Y
        r = int(BG_TOP[0] + (BG_BOTTOM[0] - BG_TOP[0]) * t)
        g = int(BG_TOP[1] + (BG_BOTTOM[1] - BG_TOP[1]) * t)
        b = int(BG_TOP[2] + (BG_BOTTOM[2] - BG_TOP[2]) * t)
        pygame.draw.rect(surface, (r, g, b), (0, y, WIDTH, 4))

    for sx, sy, sr in stars:
        pygame.draw.circle(surface, (180, 200, 230), (sx, sy), sr)

    for radius in (150, 280, 410):
        rect = pygame.Rect(
            BATTERY_POS[0] - radius,
            BATTERY_POS[1] - radius,
            radius * 2,
            radius * 2,
        )
        pygame.draw.arc(surface, (28, 70, 62), rect, 0, math.pi, 1)

    sweep_len = 430
    sx = BATTERY_POS[0] + math.cos(radar_angle) * sweep_len
    sy = BATTERY_POS[1] - math.sin(radar_angle) * sweep_len
    pygame.draw.line(surface, (45, 165, 110), BATTERY_POS, (sx, sy), 2)

    for rect, windows in skyline:
        pygame.draw.rect(surface, (14, 20, 34), rect)
        pygame.draw.rect(surface, (28, 40, 62), rect, 1)
        for wx, wy in windows:
            pygame.draw.rect(surface, (240, 210, 120), (wx, wy, 5, 7))

    pygame.draw.rect(surface, (10, 16, 26), (0, GROUND_Y, WIDTH, HEIGHT - GROUND_Y))
    pygame.draw.line(surface, (45, 80, 115), (0, GROUND_Y), (WIDTH, GROUND_Y), 2)

    bx, by = BATTERY_POS
    pygame.draw.rect(surface, (70, 88, 110), (bx - 26, by, 52, 14), border_radius=3)
    pygame.draw.polygon(
        surface,
        (95, 120, 145),
        [(bx - 16, by), (bx + 16, by), (bx + 10, by - 16), (bx - 10, by - 16)],
    )
    pygame.draw.circle(surface, RADAR_GREEN, (bx, by - 8), 4)


def draw_hud(surface, state, font_sm, font_md):
    title = font_md.render(f"IRON DOME  |  {state['config']['name']}", True, HUD_TEXT)
    desc = font_sm.render(state["config"]["description"], True, MUTED)
    surface.blit(title, (22, 16))
    surface.blit(desc, (22, 42))

    total_targets = len(state["expected"]) - 1
    stats = font_sm.render(
        f"Intercepted: {state['intercepted_count']}/{total_targets}   "
        f"Hits: {state['impact_count']}   "
        f"Planes Hit: {state['friendly_hit_count']}",
        True,
        ACCENT_BLUE,
    )
    surface.blit(stats, (WIDTH - stats.get_width() - 22, 20))

    if not state["ok"]:
        err = font_sm.render(f"SYSTEM ERROR: {state['error']}", True, ROCKET_RED)
        surface.blit(err, (22, HEIGHT - 42))
    elif not state["header_ok"]:
        err = font_sm.render(
            f"HEADER MISMATCH: Expected '{state['expected'][0]}' as first line.",
            True,
            WARN_ORANGE,
        )
        surface.blit(err, (22, HEIGHT - 42))
    elif state["extra"]:
        preview = ", ".join(state["extra"][:8])
        err = font_sm.render(f"False positives from brain.py: {preview}", True, WARN_ORANGE)
        surface.blit(err, (22, HEIGHT - 42))


def draw_overlay(surface, state, current_level, campaign_complete, font_sm, font_md, font_lg):
    if campaign_complete:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((6, 12, 24, 185))
        surface.blit(overlay, (0, 0))
        t1 = font_lg.render("VICTORY — AIRSPACE SECURE", True, SUCCESS_GREEN)
        t2 = font_md.render("Press SPACE to play again or ESC to quit", True, HUD_TEXT)
        surface.blit(t1, (WIDTH // 2 - t1.get_width() // 2, HEIGHT // 2 - 42))
        surface.blit(t2, (WIDTH // 2 - t2.get_width() // 2, HEIGHT // 2 + 12))
    elif state["done"]:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((6, 12, 24, 165))
        surface.blit(overlay, (0, 0))

        if state["passed"]:
            heading = f"{state['config']['name']} CLEARED!"
            color = SUCCESS_GREEN
            prompt = (
                f"Press SPACE for Level {current_level + 1}"
                if current_level < len(LEVELS)
                else "Press SPACE to finish"
            )
        else:
            heading = f"{state['config']['name']} BREACHED"
            color = ROCKET_RED
            prompt = "Update brain.py, then press SPACE to retry"

        t1 = font_lg.render(heading, True, color)
        t2 = font_md.render(prompt, True, HUD_TEXT)
        surface.blit(t1, (WIDTH // 2 - t1.get_width() // 2, HEIGHT // 2 - 46))
        surface.blit(t2, (WIDTH // 2 - t2.get_width() // 2, HEIGHT // 2 + 8))

        if not state["passed"] and state["missed"]:
            miss_str = "Missed: " + ", ".join(state["missed"][:12])
            t3 = font_sm.render(miss_str, True, WARN_ORANGE)
            surface.blit(t3, (WIDTH // 2 - t3.get_width() // 2, HEIGHT // 2 + 48))

def draw_briefing(surface, config, font_sm, font_md, font_lg):
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((6, 12, 24, 195))
    surface.blit(overlay, (0, 0))

    # Card container
    card = pygame.Rect(WIDTH // 2 - 270, HEIGHT // 2 - 125, 540, 250)
    pygame.draw.rect(surface, (14, 24, 42), card, border_radius=10)
    pygame.draw.rect(surface, ACCENT_BLUE, card, width=2, border_radius=10)

    heading = font_lg.render(f"{config['name']} — Mission Brief", True, ACCENT_BLUE)
    surface.blit(heading, (WIDTH // 2 - heading.get_width() // 2, card.top + 26))

    sub = font_sm.render("Expected output from brain.py:", True, MUTED)
    surface.blit(sub, (WIDTH // 2 - sub.get_width() // 2, card.top + 78))

    y = card.top + 108
    for line in config["brief"]:
        text = font_sm.render(line, True, HUD_TEXT)
        surface.blit(text, (WIDTH // 2 - text.get_width() // 2, y))
        y += 26

    prompt = font_md.render("Press SPACE to continue", True, INTERCEPTOR_GOLD)
    surface.blit(prompt, (WIDTH // 2 - prompt.get_width() // 2, card.bottom - 48))