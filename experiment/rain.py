from dataclasses import dataclass
import math
import random
import pygame

# Subtle wind slant in radians (~6 degrees from vertical, left-to-right)
RAIN_SLANT_RADIANS = math.radians(6.0)
RAIN_COLOR = (224, 236, 238)
RIPPLE_COLOR = (228, 240, 242)


@dataclass
class RaindropState:
    """Stores one raindrop streak's fixed depth trajectory and live coordinates."""

    start_x: float
    start_y: float
    speed: float
    streak_surface: pygame.Surface
    x: float = 0.0
    y: float = 0.0


@dataclass
class RippleState:
    """Stores one subtle puddle ripple on the wet forest path."""

    cx: float
    cy: float
    max_radius_x: float
    cycle_duration: float
    time_offset: float
    radius_x: float = 2.0
    alpha: int = 0


@dataclass
class RainSystem:
    """Container holding all deterministic rain streaks and puddle ripples."""

    drops: list[RaindropState]
    ripples: list[RippleState]
    window_width: int
    window_height: int


def _create_streak_surface(length: int, width: int, max_alpha: int) -> pygame.Surface:
    """Pre-render a soft, tapered raindrop streak tilted at RAIN_SLANT_RADIANS."""
    dx = math.sin(RAIN_SLANT_RADIANS) * length
    dy = math.cos(RAIN_SLANT_RADIANS) * length
    surf_w = max(4, math.ceil(abs(dx)) + width + 4)
    surf_h = max(6, math.ceil(dy) + 4)

    surface = pygame.Surface((surf_w, surf_h), pygame.SRCALPHA)
    start_x = 2.0
    start_y = 2.0

    # Draw segment-by-segment so the streak fades smoothly at the tail and peaks near the tip
    segments = max(8, length // 2)
    for i in range(segments):
        t0 = i / segments
        t1 = (i + 1) / segments
        t_mid = (t0 + t1) * 0.5

        # Gentle fade-in over first 75%, smooth tip taper over last 25%
        if t_mid < 0.78:
            intensity = (t_mid / 0.78) ** 1.4
        else:
            intensity = max(0.0, 1.0 - (t_mid - 0.78) / 0.22)

        alpha = int(max_alpha * intensity)
        if alpha <= 0:
            continue

        p0 = (start_x + dx * t0, start_y + dy * t0)
        p1 = (start_x + dx * t1, start_y + dy * t1)
        pygame.draw.line(surface, (*RAIN_COLOR, alpha), p0, p1, width)

    return surface


def create_rain(window_width: int, window_height: int) -> RainSystem:
    """Create deterministic multi-layered rainfall streaks and puddle ripples."""
    rng = random.Random(707)

    # Pre-render 3 depth tiers (far mist rain, midground rain, near foreground rain)
    tier_specs = [
        # (count, length_range, width, max_alpha, speed_range)
        (72, (15, 22), 1, 50, (340.0, 410.0)),
        (60, (24, 34), 1, 82, (490.0, 580.0)),
        (34, (36, 48), 2, 110, (650.0, 760.0)),
    ]

    drops: list[RaindropState] = []
    for count, len_range, width, max_alpha, speed_range in tier_specs:
        # Share a few pre-rendered streak variants per tier for efficiency
        variants = [
            _create_streak_surface(rng.randint(*len_range), width, max_alpha)
            for _ in range(4)
        ]
        for _ in range(count):
            drops.append(
                RaindropState(
                    start_x=rng.uniform(-40.0, window_width + 40.0),
                    start_y=rng.uniform(-60.0, window_height + 60.0),
                    speed=rng.uniform(*speed_range),
                    streak_surface=rng.choice(variants),
                )
            )

    # Deterministic puddle ripple locations along the wet path in rain_background.png.png
    ripple_spots = [
        (0.50, 0.87), (0.55, 0.91), (0.60, 0.94), (0.52, 0.95),
        (0.46, 0.84), (0.58, 0.89), (0.63, 0.96), (0.42, 0.81),
        (0.67, 0.93), (0.54, 0.86),
    ]
    ripples: list[RippleState] = []
    for idx, (fx, fy) in enumerate(ripple_spots):
        ripples.append(
            RippleState(
                cx=fx * window_width,
                cy=fy * window_height,
                max_radius_x=rng.uniform(9.0, 15.0),
                cycle_duration=rng.uniform(1.1, 1.7),
                time_offset=idx * 0.37,
            )
        )

    system = RainSystem(
        drops=drops,
        ripples=ripples,
        window_width=window_width,
        window_height=window_height,
    )
    update_rain(system, 0.0)
    return system


def update_rain(system: RainSystem, anim_time: float) -> None:
    """Update all raindrops and puddle ripples deterministically from anim_time."""
    wrap_w = system.window_width + 80.0
    wrap_h = system.window_height + 120.0
    sin_slant = math.sin(RAIN_SLANT_RADIANS)
    cos_slant = math.cos(RAIN_SLANT_RADIANS)

    for drop in system.drops:
        distance = drop.speed * anim_time
        drop.x = ((drop.start_x + 40.0 + distance * sin_slant) % wrap_w) - 40.0
        drop.y = ((drop.start_y + 60.0 + distance * cos_slant) % wrap_h) - 60.0

    for ripple in system.ripples:
        u = ((anim_time + ripple.time_offset) % ripple.cycle_duration) / ripple.cycle_duration
        # Expand rapidly at first, then gently slow down and fade out
        ease = 1.0 - (1.0 - u) ** 2
        ripple.radius_x = 2.0 + (ripple.max_radius_x - 2.0) * ease
        ripple.alpha = int(72 * (1.0 - u) ** 1.4)


def draw_rain(screen: pygame.Surface, system: RainSystem) -> None:
    """Draw the subtle puddle ripples and multi-depth rain streaks."""
    # Draw wet-path puddle ripples first so rain streaks remain crisp in front
    ripple_layer = pygame.Surface((system.window_width, system.window_height), pygame.SRCALPHA)
    for ripple in system.ripples:
        if ripple.alpha <= 2:
            continue
        rx = round(ripple.radius_x)
        ry = max(2, round(rx * 0.30))
        rect = pygame.Rect(round(ripple.cx - rx), round(ripple.cy - ry), rx * 2, ry * 2)
        pygame.draw.ellipse(ripple_layer, (*RIPPLE_COLOR, ripple.alpha), rect, 1)
    screen.blit(ripple_layer, (0, 0))

    for drop in system.drops:
        screen.blit(drop.streak_surface, (round(drop.x), round(drop.y)))
