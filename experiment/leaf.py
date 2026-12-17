from dataclasses import dataclass
import math
import pygame

# --- Autumn Maple Leaf Visual Constants ---
LEAF_BASE_SIZE = 34  # Nominal pixel span of a 1.0x maple leaf

# Golden, amber, and burnt-orange palettes matching the sunlit maple tree
MAPLE_PALETTES: tuple[dict[str, tuple[int, int, int]], ...] = (
    {   # 0: Sunlit Golden Amber
        "stem": (122, 68, 30),
        "center": (244, 186, 54),
        "outer": (222, 114, 28),
        "edge": (158, 66, 20),
        "vein": (252, 214, 112),
    },
    {   # 1: Fiery Autumn Orange
        "stem": (110, 52, 26),
        "center": (236, 134, 34),
        "outer": (204, 66, 22),
        "edge": (132, 38, 16),
        "vein": (248, 178, 82),
    },
    {   # 2: Warm Honey-Gold
        "stem": (124, 78, 34),
        "center": (250, 204, 72),
        "outer": (228, 146, 36),
        "edge": (166, 92, 22),
        "vein": (255, 228, 132),
    },
    {   # 3: Deep Vermilion-Orange
        "stem": (98, 44, 24),
        "center": (224, 102, 28),
        "outer": (184, 48, 20),
        "edge": (116, 30, 14),
        "vein": (242, 152, 68),
    },
)

# Deterministic trajectories for 11 leaves detaching from the maple tree branches
# Coordinates are normalized [0.0..1.0] fractions of (window_width, window_height)
# Fields: (origin_x, origin_y, drift_x, ground_y, base_angle, scale, palette_idx,
#          cycle_duration, time_offset, sway_amp, sway_freq, phase)
LEAF_CONFIGS: tuple[
    tuple[float, float, float, float, float, float, int, float, float, float, float, float],
    ...,
] = (
    (0.26, 0.42, 0.08, 0.85, -18.0, 1.05, 0, 15.5, 2.2, 36.0, 0.28, 0.4),
    (0.35, 0.34, 0.11, 0.89, 14.0, 0.92, 1, 17.0, 6.8, 42.0, 0.25, 1.9),
    (0.45, 0.30, 0.13, 0.83, -12.0, 1.10, 2, 16.0, 11.4, 40.0, 0.29, 3.5),
    (0.54, 0.36, 0.12, 0.91, 22.0, 0.88, 3, 18.0, 4.5, 45.0, 0.23, 1.1),
    (0.64, 0.32, 0.10, 0.86, -24.0, 0.98, 1, 16.5, 9.2, 38.0, 0.27, 4.4),
    (0.74, 0.24, 0.09, 0.88, 10.0, 1.04, 0, 17.5, 13.8, 44.0, 0.24, 2.7),
    (0.84, 0.19, 0.07, 0.84, -15.0, 0.86, 2, 15.0, 0.9, 36.0, 0.30, 5.2),
    (0.39, 0.44, 0.10, 0.93, 18.0, 0.96, 3, 16.8, 14.6, 39.0, 0.26, 0.8),
    (0.58, 0.22, 0.14, 0.87, -8.0, 1.00, 0, 18.5, 7.9, 46.0, 0.22, 3.0),
    (0.70, 0.38, 0.09, 0.92, 25.0, 0.90, 1, 15.8, 5.4, 41.0, 0.27, 4.9),
    (0.49, 0.41, 0.11, 0.81, -20.0, 1.06, 2, 17.2, 12.1, 43.0, 0.24, 1.6),
)

MAX_TILT_DEGREES = 22.0
FLUTTER_DEGREES = 7.0


@dataclass
class LeafState:
    """Stores one autumn maple leaf's fixed trajectory and live animation state."""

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
    alpha: int = 255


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


def _build_maple_contour(
    cx: float,
    cy: float,
    radius: float,
) -> tuple[list[tuple[float, float]], list[tuple[float, float]]]:
    """Build a realistic 5-lobed maple leaf silhouette and its 5 palmate vein tips.

    Angle 0 points straight up toward the main central lobe; lobes fan symmetrically
    at 0 deg, +/-56 deg, and +/-108 deg, with subtle serrated notches along each lobe.
    """
    lobe_specs = [
        (0.0, 1.05, 0.34),          # Top central lobe
        (-0.98, 0.90, 0.34),        # Left upper-side lobe
        (0.98, 0.90, 0.34),         # Right upper-side lobe
        (-1.86, 0.62, 0.30),        # Left lower-side lobe
        (1.86, 0.62, 0.30),         # Right lower-side lobe
    ]

    outline: list[tuple[float, float]] = []
    num_points = 96
    for i in range(num_points):
        # Sweep angle around the leaf from -145 deg to +145 deg, closing at the stem notch
        theta = _lerp(-2.52, 2.52, i / (num_points - 1))

        # Base inner palm radius
        r = 0.32
        for lobe_angle, lobe_height, lobe_width in lobe_specs:
            diff = abs(theta - lobe_angle)
            if diff < lobe_width * 1.55:
                # Full, natural maple lobe with gently pointed tip
                peak = max(0.0, 1.0 - (diff / (lobe_width * 1.45)) ** 1.45)
                serration = 0.055 * math.sin(diff * 16.0) * (1.0 - peak * 0.6)
                r = max(r, 0.32 + (lobe_height - 0.32) * peak + serration)

        px = cx + math.sin(theta) * (radius * r)
        py = cy - math.cos(theta) * (radius * r)
        outline.append((px, py))

    # Vein endpoints at each of the 5 lobe tips
    vein_tips = [
        (cx + math.sin(a) * (radius * h * 0.84), cy - math.cos(a) * (radius * h * 0.84))
        for a, h, _ in lobe_specs
    ]
    return outline, vein_tips


def create_maple_leaf_surface(scale: float = 1.0, palette_index: int = 0) -> pygame.Surface:
    """Create a pre-rendered transparent Surface of a shaded 5-lobed maple leaf."""
    palette = MAPLE_PALETTES[palette_index % len(MAPLE_PALETTES)]
    radius = (LEAF_BASE_SIZE * 0.54) * scale
    stem_len = 8.0 * scale
    padding = 6.0

    size = round(radius * 2.2 + stem_len + padding * 2)
    surface = pygame.Surface((size, size), pygame.SRCALPHA)

    cx = size / 2.0
    cy = size * 0.54

    outline, vein_tips = _build_maple_contour(cx, cy, radius)

    # 1. Slender curved stem extending downward from the palm base
    stem_base = (cx, cy + radius * 0.16)
    stem_end = (cx + 1.5 * scale, cy + radius * 0.16 + stem_len)
    pygame.draw.line(surface, palette["stem"], stem_base, stem_end, max(1, round(1.8 * scale)))

    # 2. Fill outer silhouette and smooth translucent inner shading (no hard rings)
    pygame.draw.polygon(surface, palette["outer"], outline)

    shading_layer = pygame.Surface((size, size), pygame.SRCALPHA)
    for frac in (0.86, 0.72, 0.58, 0.44, 0.30):
        inner_poly = [(_lerp(cx, px, frac), _lerp(cy, py, frac)) for px, py in outline]
        pygame.draw.polygon(shading_layer, (*palette["center"], 52), inner_poly)
    pygame.draw.circle(shading_layer, (*palette["vein"], 46), (round(cx - radius * 0.16), round(cy - radius * 0.22)), round(radius * 0.46))
    surface.blit(shading_layer, (0, 0))

    # 3. Palmate veins radiating from the stem base toward all 5 lobe tips
    vein_layer = pygame.Surface((size, size), pygame.SRCALPHA)
    for vx, vy in vein_tips:
        pygame.draw.line(vein_layer, (*palette["vein"], 125), stem_base, (vx, vy), 1)
    # Soft semi-transparent edge so the leaf blends naturally into the photo lighting
    pygame.draw.aalines(vein_layer, (*palette["edge"], 115), True, outline)
    surface.blit(vein_layer, (0, 0))
    return surface


def create_leaves(window_width: int, window_height: int) -> list[LeafState]:
    """Create the 11 deterministic autumn maple leaves scaled to the window dimensions."""
    leaves: list[LeafState] = []
    for (
        ox_frac, oy_frac, dx_frac, gy_frac, base_angle, scale, palette_idx,
        cycle_duration, time_offset, sway_amp, sway_freq, phase,
    ) in LEAF_CONFIGS:
        leaves.append(
            LeafState(
                origin_x=ox_frac * window_width,
                origin_y=oy_frac * window_height,
                drift_x=dx_frac * window_width,
                ground_y=gy_frac * window_height,
                base_angle=base_angle,
                cycle_duration=cycle_duration,
                time_offset=time_offset,
                sway_amplitude=sway_amp,
                sway_frequency=sway_freq,
                initial_phase=phase,
                surface=create_maple_leaf_surface(scale=scale, palette_index=palette_idx),
            )
        )

    update_leaves(leaves, 0.0)
    return leaves


def update_leaves(leaves: list[LeafState], anim_time: float) -> None:
    """Update every maple leaf deterministically from anim_time (in scaled seconds)."""
    for leaf in leaves:
        cycle_t = (anim_time + leaf.time_offset) % leaf.cycle_duration
        u = cycle_t / leaf.cycle_duration

        # Smooth ease-out from the branch and gentle settling onto the grass
        fall_progress = _smoothstep(0.03, 0.88, u)

        # Smooth opacity fade-in upon detaching and fade-out after resting on the ground
        fade_in = _smoothstep(0.00, 0.06, u)
        fade_out = 1.0 - _smoothstep(0.90, 0.99, u)
        leaf.alpha = int(255 * fade_in * fade_out)

        # Sway & flutter grow smoothly after release and quiet down on landing
        motion_envelope = _smoothstep(0.02, 0.14, u) * (1.0 - _smoothstep(0.80, 0.90, u))

        omega1 = 2.0 * math.pi * leaf.sway_frequency
        omega2 = omega1 * 0.47
        phase1 = leaf.initial_phase + omega1 * cycle_t
        phase2 = leaf.initial_phase * 1.6 + omega2 * cycle_t

        sway_x = leaf.sway_amplitude * motion_envelope * (0.76 * math.sin(phase1) + 0.24 * math.sin(phase2))
        leaf.x = leaf.origin_x + leaf.drift_x * fall_progress + sway_x

        hover_offset = 4.0 * motion_envelope * math.sin(2.0 * phase1)
        leaf.y = _lerp(leaf.origin_y, leaf.ground_y, fall_progress) + hover_offset

        sway_vel_norm = 0.76 * math.cos(phase1) + (0.24 * 0.47) * math.cos(phase2)
        flutter = FLUTTER_DEGREES * math.sin(3.0 * phase1 + leaf.initial_phase)
        leaf.angle = leaf.base_angle + motion_envelope * (MAX_TILT_DEGREES * sway_vel_norm + flutter)


def draw_leaves(screen: pygame.Surface, leaves: list[LeafState]) -> None:
    """Draw all active autumn maple leaves without changing their sizes."""
    for leaf in leaves:
        if leaf.alpha <= 2:
            continue
        rotated = pygame.transform.rotozoom(leaf.surface, leaf.angle, 1.0)
        if leaf.alpha < 255:
            rotated.set_alpha(leaf.alpha)
        rect = rotated.get_rect(center=(round(leaf.x), round(leaf.y)))
        screen.blit(rotated, rect)
