import pygame

# Import scene loaders and animation modules from the experiment folder
try:
    from landscape import get_window_size_for_aspect, load_backgrounds
    from leaf import create_leaves, draw_leaves, update_leaves
    from rain import create_rain, draw_rain, update_rain
    from spring import create_petals, draw_petals, update_petals
except ImportError:
    from experiment.landscape import get_window_size_for_aspect, load_backgrounds
    from experiment.leaf import create_leaves, draw_leaves, update_leaves
    from experiment.rain import create_rain, draw_rain, update_rain
    from experiment.spring import create_petals, draw_petals, update_petals

# --- Configuration Constants ---
TARGET_WINDOW_HEIGHT = 650
WINDOW_TITLE = "Motion Speed and Aesthetic Judgment"
FPS = 60

# Scene keys mapped from keyboard controls: A -> Autumn, R -> Rain, S -> Spring
SCENE_KEYS: dict[int, tuple[str, str]] = {
    pygame.K_a: ("autumn", "Autumn"),
    pygame.K_r: ("rain", "Rain"),
    pygame.K_s: ("spring", "Spring"),
}

# Speed condition keys mapped from keyboard controls: 1 -> Slow, 2 -> Moderate, 3 -> Fast
SPEED_CONDITIONS: dict[int, tuple[str, float]] = {
    pygame.K_1: ("Slow (0.5x)", 0.5),
    pygame.K_KP1: ("Slow (0.5x)", 0.5),
    pygame.K_2: ("Moderate (1.0x)", 1.0),
    pygame.K_KP2: ("Moderate (1.0x)", 1.0),
    pygame.K_3: ("Fast (2.0x)", 2.0),
    pygame.K_KP3: ("Fast (2.0x)", 2.0),
}

# Testing-only HUD overlay styling
HUD_TEXT_COLOR = (245, 245, 245)
HUD_BG_COLOR = (20, 22, 26, 155)
HUD_POSITION = (14, 12)


def _update_active_scene(scene_key: str, scene_states: dict[str, object], anim_time: float) -> None:
    """Update only the currently displayed nature animation at anim_time."""
    if scene_key == "autumn":
        update_leaves(scene_states["autumn"], anim_time)
    elif scene_key == "rain":
        update_rain(scene_states["rain"], anim_time)
    elif scene_key == "spring":
        update_petals(scene_states["spring"], anim_time)


def _draw_active_scene(screen: pygame.Surface, scene_key: str, scene_states: dict[str, object]) -> None:
    """Draw only the currently displayed nature animation onto the screen."""
    if scene_key == "autumn":
        draw_leaves(screen, scene_states["autumn"])
    elif scene_key == "rain":
        draw_rain(screen, scene_states["rain"])
    elif scene_key == "spring":
        draw_petals(screen, scene_states["spring"])


def _draw_testing_hud(
    screen: pygame.Surface,
    font: pygame.font.Font,
    scene_label: str,
    speed_label: str,
) -> None:
    """Display the current scene and speed condition in the upper-left corner for testing."""
    text = f"Scene: {scene_label}  |  Speed: {speed_label}"
    text_surface = font.render(text, True, HUD_TEXT_COLOR)
    padding_x, padding_y = 10, 6

    pill = pygame.Surface(
        (text_surface.get_width() + padding_x * 2, text_surface.get_height() + padding_y * 2),
        pygame.SRCALPHA,
    )
    pygame.draw.rect(pill, HUD_BG_COLOR, pill.get_rect(), border_radius=6)
    pill.blit(text_surface, (padding_x, padding_y))
    screen.blit(pill, HUD_POSITION)


def main() -> None:
    """Initialize and run the three-scene nature perception experiment prototype."""
    pygame.init()

    # Match the window aspect ratio to the background images so nothing is stretched or cropped
    window_width, window_height = get_window_size_for_aspect(TARGET_WINDOW_HEIGHT)
    screen = pygame.display.set_mode((window_width, window_height))
    pygame.display.set_caption(WINDOW_TITLE)

    clock = pygame.time.Clock()
    hud_font = pygame.font.SysFont(None, 24)

    # Load and pre-scale the three stationary photographic backgrounds once at startup
    backgrounds = load_backgrounds(window_width, window_height)

    # Create deterministic animation states for all three nature scenes
    scene_states: dict[str, object] = {
        "autumn": create_leaves(window_width, window_height),
        "rain": create_rain(window_width, window_height),
        "spring": create_petals(window_width, window_height),
    }

    # Start with Autumn in the Moderate (1.0x) speed condition at anim_time = 0.0
    scene_key, scene_label = SCENE_KEYS[pygame.K_a]
    speed_label, speed_multiplier = SPEED_CONDITIONS[pygame.K_2]
    anim_time = 0.0

    running = True

    # --- Main Loop ---
    while running:
        # Elapsed real time in seconds since the previous frame (clamped to avoid large jumps)
        dt = min(clock.tick(FPS) / 1000.0, 0.05)

        # 1. Event Handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key in SCENE_KEYS:
                    # Switch scene and reset animation to its exact initial state
                    scene_key, scene_label = SCENE_KEYS[event.key]
                    anim_time = 0.0
                    _update_active_scene(scene_key, scene_states, anim_time)
                elif event.key in SPEED_CONDITIONS:
                    # Switch speed condition and reset animation to its exact initial state
                    speed_label, speed_multiplier = SPEED_CONDITIONS[event.key]
                    anim_time = 0.0
                    _update_active_scene(scene_key, scene_states, anim_time)

        # 2. Update: advance animation time at 0.5x, 1.0x, or 2.0x
        anim_time += dt * speed_multiplier
        _update_active_scene(scene_key, scene_states, anim_time)

        # 3. Drawing: blit stationary background, draw active animation, and show testing HUD
        screen.blit(backgrounds[scene_key], (0, 0))
        _draw_active_scene(screen, scene_key, scene_states)
        _draw_testing_hud(screen, hud_font, scene_label, speed_label)

        # 4. Display Update
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
