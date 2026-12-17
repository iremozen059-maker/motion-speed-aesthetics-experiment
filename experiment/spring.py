from dataclasses import dataclass
import math
import pygame

# --- Cherry Blossom Petal Visual Constants ---
PETAL_BASE_LENGTH = 17.0
PETAL_BASE_WIDTH = 12.0

# Soft sakura pink palettes matching the sunlit cherry blossoms in spring_background.png
PETAL_PALETTES: tuple[dict[str, tuple[int, int, int]], ...] = (
    {   # 0: Sunlit Soft Blush
        "base": (228, 128, 160),
        "tip": (255, 228, 236),
        "edge": (212, 126, 156),
    },
    {   # 1: Warm Sakura Rose
        "base": (214, 104, 142),
        "tip": (253, 210, 224),
        "edge": (198, 102, 138),
    },
    {   # 2: Pale Pearl-Blossom
        "base": (234, 152, 178),
        "tip": (255, 240, 244),
        "edge": (220, 152, 174),
    },
)

# Deterministic trajectories for 16 sakura petals detaching from the cherry blossom branches
# Fields: (origin_x, origin_y, drift_x, ground_y, base_angle, scale, palette_idx,
#          cycle_duration, time_offset, sway_amp, sway_freq, phase)
PETAL_CONFIGS: tuple[
    tuple[float, float, float, float, float, float, int, float, float, float, float, float],
    ...,
] = (
    (0.18, 0.34, 0.14, 0.86, -54.0, 1.05, 0, 17.0, 1.8, 48.0, 0.25, 0.3),
    (0.26, 0.28, 0.16, 0.90, 48.0, 0.92, 1, 18.5, 6.2, 54.0, 0.22, 1.7),
    (0.34, 0.24, 0.15, 0.82, -38.0, 1.10, 2, 16.5, 10.5, 50.0, 0.27, 3.1),
    (0.42, 0.30, 0.17, 0.92, 68.0, 0.88, 0, 19.0, 4.1, 58.0, 0.21, 4.6),
    (0.50, 0.25, 0.15, 0.85, -72.0, 0.98, 1, 17.5, 8.9, 46.0, 0.26, 0.9),
    (0.58, 0.22, 0.14, 0.89, 34.0, 1.06, 2, 18.0, 13.4, 52.0, 0.24, 2.4),
    (0.66, 0.32, 0.12, 0.94, -44.0, 0.90, 0, 16.0, 2.9, 44.0, 0.28, 5.1),
    (0.75, 0.26, 0.10, 0.87, 56.0, 1.02, 1, 17.2, 11.7, 48.0, 0.23, 1.2),
    (0.83, 0.22, 0.08, 0.83, -28.0, 0.94, 2, 16.8, 7.3, 42.0, 0.26, 3.8),
    (0.29, 0.38, 0.18, 0.93, 62.0, 1.00, 1, 18.2, 14.8, 56.0, 0.20, 2.1),
    (0.47, 0.35, 0.14, 0.88, -60.0, 0.86, 2, 16.4, 5.2, 46.0, 0.27, 4.2),
    (0.62, 0.37, 0.13, 0.91, 40.0, 1.08, 0, 17.8, 9.8, 52.0, 0.22, 0.6),
    (0.71, 0.19, 0.11, 0.84, -48.0, 0.96, 1, 19.2, 3.4, 50.0, 0.21, 5.5),
    (0.39, 0.21, 0.16, 0.80, 26.0, 0.92, 0, 17.4, 12.2, 49.0, 0.25, 1.9),
    (0.55, 0.31, 0.15, 0.95, -56.0, 1.04, 2, 18.6, 0.7, 55.0, 0.23, 3.4),
    (0.79, 0.34, 0.09, 0.89, 50.0, 0.90, 0, 16.9, 15.3, 44.0, 0.26, 2.8),
)

MAX_TILT_DEGREES = 28.0
FLUTTER_DEGREES = 11.0


@dataclass
class PetalState:
    """Stores one cherry blossom petal's fixed trajectory and live animation state."""

    origin_x: float
    origin_y: float
    drift_x: float
    ground_y: float
    base_angle: float
    cycle_duration: float
    time_offset: float
    sway_amplitude: float
    sway_frequency: float
    initial_phase: float
    surface: pygame.Surface
    x: float = 0.0
    y: float = 0.0
    angle: float = 0.0
    alpha: int = 245


def _lerp(start: float, end: float, t: float) -> float:
    """Linearly interpolate between start and end using t in [0.0, 1.0]."""
    return start + (end - start) * t


def _smoothstep(edge0: float, edge1: float, x: float) -> float:
    """Return a smooth S-curve transition from 0.0 to 1.0 between edge0 and edge1."""
    if edge1 <= edge0:
        return 1.0
    t = max(0.0, min(1.0, (x - edge0) / (edge1 - edge0)))
    return t * t * (3.0 - 2.0 * t)


def _lerp_color(
    color_a: tuple[int, int, int],
    color_b: tuple[int, int, int],
    t: float,
) -> tuple[int, int, int]:
    """Blend smoothly between two RGB colors using t in [0.0, 1.0]."""
    return (
        int(_lerp(color_a[0], color_b[0], t)),
        int(_lerp(color_a[1], color_b[1], t)),
        int(_lerp(color_a[2], color_b[2], t)),
    )


def _build_sakura_petal_contour(
    cx: float,
    cy: float,
    length: float,
    width: float,
    num_samples: int = 36,
) -> list[tuple[float, float]]:
    """Build a sakura petal silhouette with a tapered base and delicate notched tip."""
    left_edge: list[tuple[float, float]] = []
    right_edge: list[tuple[float, float]] = []

    half_len = length / 2.0
    for i in range(num_samples + 1):
        t = i / num_samples  # 0.0 = narrow base, 1.0 = notched rounded tip
        y = cy + half_len - t * length

        # Smooth teardrop width profile peaking near t ~ 0.68
        w = (width * 0.5) * (math.sin(math.pi * (t ** 0.72)) ** 0.85) * (0.45 + 0.65 * t)
        left_edge.append((cx - w * 1.03, y))
        right_edge.append((cx + w * 0.97, y))

    # Add the characteristic gentle V-notch at the top tip of the cherry blossom petal
    notch_depth = length * 0.14
    top_notch = (cx, cy - half_len + notch_depth)
    return left_edge + [top_notch] + list(reversed(right_edge))


def create_petal_surface(scale: float = 1.0, palette_index: int = 0) -> pygame.Surface:
    """Create a pre-rendered transparent Surface of a delicate pink sakura petal."""
    palette = PETAL_PALETTES[palette_index % len(PETAL_PALETTES)]
    length = PETAL_BASE_LENGTH * scale
    width = PETAL_BASE_WIDTH * scale
    padding = 4

    surf_w = round(width) + padding * 2
    surf_h = round(length) + padding * 2
    surface = pygame.Surface((surf_w, surf_h), pygame.SRCALPHA)

    cx = surf_w / 2.0
    cy = surf_h / 2.0
    contour = _build_sakura_petal_contour(cx, cy, length, width)

    # 1. Base pink petal fill
    pygame.draw.polygon(surface, palette["tip"], contour)

    # 2. Soft shading from deeper rose base to pale translucent tip
    shading = pygame.Surface((surf_w, surf_h), pygame.SRCALPHA)
    for frac, blend in ((0.85, 0.25), (0.62, 0.60), (0.36, 0.92)):
        inner_poly = [(_lerp(cx, px, frac), _lerp(cy + length * 0.32, py, frac)) for px, py in contour]
        col = _lerp_color(palette["tip"], palette["base"], blend)
        pygame.draw.polygon(shading, (*col, 165), inner_poly)
    surface.blit(shading, (0, 0))

    # 3. Delicate semi-transparent anti-aliased petal edge
    edge_layer = pygame.Surface((surf_w, surf_h), pygame.SRCALPHA)
    pygame.draw.aalines(edge_layer, (*palette["edge"], 95), True, contour)
    surface.blit(edge_layer, (0, 0))
    return surface


def create_petals(scene_rect: pygame.Rect) -> list[PetalState]:
    """Create the 16 deterministic cherry blossom petals scaled to scene_rect."""
    size_scale = scene_rect.height / 650.0
    petals: list[PetalState] = []
    for (
        ox_frac, oy_frac, dx_frac, gy_frac, base_angle, scale, palette_idx,
        cycle_duration, time_offset, sway_amp, sway_freq, phase,
    ) in PETAL_CONFIGS:
        petals.append(
            PetalState(
                origin_x=scene_rect.left + ox_frac * scene_rect.width,
                origin_y=scene_rect.top + oy_frac * scene_rect.height,
                drift_x=dx_frac * scene_rect.width,
                ground_y=scene_rect.top + gy_frac * scene_rect.height,
                base_angle=base_angle,
                cycle_duration=cycle_duration,
                time_offset=time_offset,
                sway_amplitude=sway_amp * size_scale,
                sway_frequency=sway_freq,
                initial_phase=phase,
                surface=create_petal_surface(scale=scale * size_scale, palette_index=palette_idx),
            )
        )

    update_petals(petals, 0.0)
    return petals


def update_petals(petals: list[PetalState], anim_time: float) -> None:
    """Update every cherry blossom petal deterministically from anim_time."""
    for petal in petals:
        cycle_t = (anim_time + petal.time_offset) % petal.cycle_duration
        u = cycle_t / petal.cycle_duration

        fall_progress = _smoothstep(0.03, 0.89, u)

        fade_in = _smoothstep(0.00, 0.06, u)
        fade_out = 1.0 - _smoothstep(0.90, 0.99, u)
        petal.alpha = int(242 * fade_in * fade_out)

        motion_envelope = _smoothstep(0.02, 0.14, u) * (1.0 - _smoothstep(0.80, 0.90, u))

        omega1 = 2.0 * math.pi * petal.sway_frequency
        omega2 = omega1 * 0.53
        phase1 = petal.initial_phase + omega1 * cycle_t
        phase2 = petal.initial_phase * 1.5 + omega2 * cycle_t

        sway_x = petal.sway_amplitude * motion_envelope * (0.74 * math.sin(phase1) + 0.26 * math.sin(phase2))
        petal.x = petal.origin_x + petal.drift_x * fall_progress + sway_x

        hover_offset = 5.0 * motion_envelope * math.sin(2.0 * phase1)
        petal.y = _lerp(petal.origin_y, petal.ground_y, fall_progress) + hover_offset

        sway_vel_norm = 0.74 * math.cos(phase1) + (0.26 * 0.53) * math.cos(phase2)
        flutter = FLUTTER_DEGREES * math.sin(2.8 * phase1 + petal.initial_phase)
        petal.angle = petal.base_angle + motion_envelope * (MAX_TILT_DEGREES * sway_vel_norm + flutter)


def draw_petals(screen: pygame.Surface, petals: list[PetalState]) -> None:
    """Draw all active cherry blossom petals without changing their sizes."""
    for petal in petals:
        if petal.alpha <= 2:
            continue
        rotated = pygame.transform.rotozoom(petal.surface, petal.angle, 1.0)
        if petal.alpha < 255:
            rotated.set_alpha(petal.alpha)
        rect = rotated.get_rect(center=(round(petal.x), round(petal.y)))
        screen.blit(rotated, rect)
