import math
import os
import random
import pygame
from logic.brain_runner import run_brain
from logic.config import (
    FPS,
    GROUND_Y,
    HEIGHT,
    INTERCEPTOR_GOLD,
    LEVELS,
    WARN_ORANGE,
    WIDTH,
)
from logic.entities import Airplane, Interceptor, Particle, Rocket
from logic.scene import (
    build_skyline,
    build_stars,
    draw_background,
    draw_briefing,
    draw_hud,
    draw_overlay,
)

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))


def extract_level_lines(lines: list[str], level_num: int) -> list[str]:
    """Return only the output section belonging to `level_num`."""
    header = LEVELS[level_num]["name"]
    other_headers = {
        cfg["name"] for num, cfg in LEVELS.items() if num != level_num
    }

    if header not in lines:
        return lines

    start = lines.index(header)
    section = [lines[start]]
    for line in lines[start + 1 :]:
        if line in other_headers:
            break
        section.append(line)
    return section


def setup_level(level_num: int):
    config = LEVELS[level_num]
    ok, raw_actual, error = run_brain(level_num, ROOT_DIR)
    actual = extract_level_lines(raw_actual, level_num) if ok else []
    expected = config["expected"]

    header_ok = False
    expected_nums = expected[1:]
    actual_nums = []
    actual_set = set()
    extra = []
    missed = []

    if ok:
        header_ok = len(actual) > 0 and actual[0] == expected[0]
        actual_nums = actual[1:] if header_ok else actual
        expected_set = set(expected_nums)
        actual_set = set(actual_nums)
        missed = [n for n in expected_nums if n not in actual_set]
        extra = [n for n in actual_nums if n not in expected_set]
    else:
        missed = list(expected_nums)

    rockets = []
    count = len(expected_nums)
    spacing = (WIDTH - 140) / max(1, count - 1)
    for i, num in enumerate(expected_nums):
        start_x = 70 + i * spacing + random.uniform(-18, 18)
        start_x = max(50, min(WIDTH - 50, start_x))
        target_x = max(60, min(WIDTH - 60, start_x + random.uniform(-50, 50)))
        delay = 0.4 + i * (0.45 if count <= 12 else 0.28)
        will_intercept = ok and header_ok and (num in actual_set)
        rockets.append(Rocket(num, start_x, target_x, delay, will_intercept))

    friendly_nums = config.get("friendly", [])
    airplanes = []
    for i, num in enumerate(friendly_nums):
        delay = 0.6 + i * 0.55
        will_intercept = ok and header_ok and (num in actual_set)
        airplanes.append(Airplane(num, delay, will_intercept))

    return {
        "level": level_num,
        "config": config,
        "ok": ok,
        "error": error,
        "header_ok": header_ok,
        "expected": expected,
        "actual": actual,
        "missed": missed,
        "extra": extra,
        "passed": ok and (actual == expected),
        "rockets": rockets,
        "airplanes": airplanes,
        "interceptors": [],
        "particles": [],
        "intercepted_count": 0,
        "impact_count": 0,
        "friendly_hit_count": 0,
        "done": False,
    }


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Iron Dome - Targeting Simulator")
    clock = pygame.time.Clock()

    font_sm = pygame.font.SysFont("consolas", 15)
    font_md = pygame.font.SysFont("consolas", 20, bold=True)
    font_lg = pygame.font.SysFont("consolas", 34, bold=True)

    skyline = build_skyline()
    stars = build_stars()

    current_level = 1
    phase = "briefing"  # "briefing" | "playing" | "victory"
    state = None
    radar_angle = 0.2
    shake = 0.0

    running = True
    while running:
        dt = clock.tick(FPS) / 1000.0
        radar_angle += dt * 1.1
        if radar_angle > math.pi - 0.1:
            radar_angle = 0.1
        shake = max(0.0, shake - dt * 18)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key in (pygame.K_SPACE, pygame.K_RETURN):
                    if phase == "briefing":
                        state = setup_level(current_level)
                        phase = "playing"
                    elif phase == "victory":
                        current_level = 1
                        state = None
                        phase = "briefing"
                    elif phase == "playing" and state["done"]:
                        if state["passed"] and current_level < len(LEVELS):
                            current_level += 1
                            state = None
                            phase = "briefing"
                        elif state["passed"] and current_level == len(LEVELS):
                            phase = "victory"
                        else:
                            state = setup_level(current_level)

        if phase == "playing":
            for rocket in state["rockets"]:
                rocket.update(dt)
                if (
                    rocket.active
                    and rocket.alive
                    and rocket.will_intercept
                    and not rocket.interceptor_fired
                    and rocket.y >= 40
                ):
                    rocket.interceptor_fired = True
                    state["interceptors"].append(Interceptor(rocket))

                if rocket.impacted:
                    rocket.impacted = False
                    state["impact_count"] += 1
                    shake = 8.0
                    for _ in range(28):
                        state["particles"].append(
                            Particle(rocket.x, GROUND_Y, WARN_ORANGE, 60, 230, 0.75)
                        )

            for plane in state["airplanes"]:
                plane.update(dt)
                if (
                    plane.active
                    and plane.alive
                    and plane.will_intercept
                    and not plane.interceptor_fired
                    and 40 <= plane.x <= WIDTH - 40
                ):
                    plane.interceptor_fired = True
                    state["interceptors"].append(Interceptor(plane))

            for interceptor in state["interceptors"]:
                hit = interceptor.update(dt)
                if hit:
                    if isinstance(interceptor.target, Airplane):
                        state["friendly_hit_count"] += 1
                    else:
                        state["intercepted_count"] += 1
                    hx, hy = hit
                    for _ in range(24):
                        color = random.choice(
                            [INTERCEPTOR_GOLD, (255, 140, 60), (255, 250, 220)]
                        )
                        state["particles"].append(Particle(hx, hy, color, 50, 200, 0.55))

            state["interceptors"] = [i for i in state["interceptors"] if i.alive]

            for p in state["particles"]:
                p.update(dt)
            state["particles"] = [p for p in state["particles"] if p.life > 0]

            if (
                not state["done"]
                and all(not r.alive for r in state["rockets"])
                and all(not a.alive or not a.will_intercept for a in state["airplanes"])
            ):
                state["done"] = True

        ox = random.randint(-int(shake), int(shake)) if shake > 0.5 else 0
        oy = random.randint(-int(shake), int(shake)) if shake > 0.5 else 0

        frame = pygame.Surface((WIDTH, HEIGHT))
        draw_background(frame, stars, skyline, radar_angle)

        if phase == "briefing":
            draw_briefing(frame, LEVELS[current_level], font_sm, font_md, font_lg)
        else:
            for rocket in state["rockets"]:
                rocket.draw(frame, font_sm)
            for plane in state["airplanes"]:
                plane.draw(frame, font_sm)
            for interceptor in state["interceptors"]:
                interceptor.draw(frame)
            for p in state["particles"]:
                p.draw(frame)

            draw_hud(frame, state, font_sm, font_md)
            draw_overlay(
                frame,
                state,
                current_level,
                phase == "victory",
                font_sm,
                font_md,
                font_lg,
            )

        screen.blit(frame, (ox, oy))
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()