import math
import random
import pygame
from logic.config import BATTERY_POS, GROUND_Y, INTERCEPTOR_GOLD, ROCKET_RED, WIDTH

class Particle:
    def __init__(self, x, y, color, speed_min=40, speed_max=190, life=0.6):
        angle = random.uniform(0, math.tau)
        speed = random.uniform(speed_min, speed_max)
        self.x = x
        self.y = y
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.color = color
        self.life = life
        self.max_life = life
        self.radius = random.uniform(2, 4.5)

    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vy += 120 * dt
        self.life -= dt

    def draw(self, surface):
        if self.life <= 0:
            return
        alpha = max(0, self.life / self.max_life)
        r = max(1, int(self.radius * alpha))
        color = tuple(int(c * alpha) for c in self.color)
        pygame.draw.circle(surface, color, (int(self.x), int(self.y)), r)


class Rocket:
    def __init__(self, label, start_x, target_x, delay, will_intercept):
        self.label = label
        self.start_x = start_x
        self.x = float(start_x)
        self.y = -25.0
        self.target_x = float(target_x)
        self.delay = delay
        self.will_intercept = will_intercept
        self.speed = random.uniform(58, 76)
        self.active = False
        self.alive = True
        self.intercepted = False
        self.impacted = False
        self.interceptor_fired = False
        self.trail = []

    def update(self, dt):
        if not self.alive:
            return
        if self.delay > 0:
            self.delay -= dt
            return
        self.active = True

        dx = self.target_x - self.x
        dy = GROUND_Y - self.y
        dist = math.hypot(dx, dy)
        if dist < 1:
            return

        step = self.speed * dt
        self.x += (dx / dist) * step
        self.y += (dy / dist) * step
        self.trail.append((self.x, self.y))
        if len(self.trail) > 18:
            self.trail.pop(0)

        if self.y >= GROUND_Y:
            self.alive = False
            self.impacted = True

    def draw(self, surface, font):
        if not self.active or not self.alive:
            return
        if len(self.trail) > 1:
            for i in range(1, len(self.trail)):
                alpha = i / len(self.trail)
                color = (int(255 * alpha), int(95 * alpha), int(60 * alpha))
                pygame.draw.line(surface, color, self.trail[i - 1], self.trail[i], 2)

        pygame.draw.circle(surface, ROCKET_RED, (int(self.x), int(self.y)), 6)
        pygame.draw.circle(surface, (255, 220, 200), (int(self.x), int(self.y)), 3)

        tag = font.render(self.label, True, (255, 240, 240))
        surface.blit(tag, (int(self.x) - tag.get_width() // 2, int(self.y) - 24))


class Interceptor:
    def __init__(self, target_rocket: Rocket):
        self.x = float(BATTERY_POS[0])
        self.y = float(BATTERY_POS[1] - 10)
        self.target = target_rocket
        self.speed = 380.0
        self.alive = True
        self.trail = []

    def update(self, dt):
        if not self.alive:
            return None
        if not self.target.alive:
            self.alive = False
            return None

        dx = self.target.x - self.x
        dy = self.target.y - self.y
        dist = math.hypot(dx, dy)
        step = self.speed * dt

        if dist <= max(12, step):
            self.alive = False
            self.target.alive = False
            self.target.intercepted = True
            return (self.target.x, self.target.y)

        self.x += (dx / dist) * step
        self.y += (dy / dist) * step
        self.trail.append((self.x, self.y))
        if len(self.trail) > 16:
            self.trail.pop(0)
        return None

    def draw(self, surface):
        if not self.alive:
            return
        if len(self.trail) > 1:
            for i in range(1, len(self.trail)):
                alpha = i / len(self.trail)
                color = (int(120 * alpha), int(215 * alpha), int(255 * alpha))
                pygame.draw.line(surface, color, self.trail[i - 1], self.trail[i], 2)
        pygame.draw.circle(surface, INTERCEPTOR_GOLD, (int(self.x), int(self.y)), 4)

class Airplane:
    def __init__(self, label, delay, will_intercept):
        self.label = label
        self.direction = random.choice([-1, 1])
        self.x = float(-50 if self.direction == 1 else WIDTH + 50)
        self.y = float(random.uniform(110, 280))
        self.speed = random.uniform(95, 130)
        self.delay = delay
        self.will_intercept = will_intercept
        self.active = False
        self.alive = True
        self.intercepted = False
        self.interceptor_fired = False

    def update(self, dt):
        if not self.alive:
            return
        if self.delay > 0:
            self.delay -= dt
            return
        self.active = True

        self.x += self.direction * self.speed * dt
        if (self.direction == 1 and self.x > WIDTH + 60) or (
            self.direction == -1 and self.x < -60
        ):
            self.alive = False

    def draw(self, surface, font):
        if not self.active or not self.alive:
            return

        cx, cy = int(self.x), int(self.y)
        d = self.direction
        body_color = (180, 225, 255)
        wing_color = (110, 175, 235)

        # Fuselage
        pygame.draw.polygon(
            surface,
            body_color,
            [
                (cx + 16 * d, cy),
                (cx - 14 * d, cy - 4),
                (cx - 18 * d, cy),
                (cx - 14 * d, cy + 4),
            ],
        )
        # Main wing
        pygame.draw.polygon(
            surface,
            wing_color,
            [
                (cx + 2 * d, cy),
                (cx - 8 * d, cy - 11),
                (cx - 12 * d, cy - 10),
                (cx - 4 * d, cy),
            ],
        )
        # Tail fin
        pygame.draw.polygon(
            surface,
            wing_color,
            [
                (cx - 12 * d, cy - 3),
                (cx - 18 * d, cy - 10),
                (cx - 16 * d, cy),
            ],
        )

        # Label
        tag = font.render(self.label, True, (210, 240, 255))
        surface.blit(tag, (cx - tag.get_width() // 2, cy - 28))