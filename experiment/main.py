import pygame

# Import interface screens, background loader, and nature animation modules
try:
    from interface import run_instructions_screen, run_welcome_screen
    from landscape import load_backgrounds
    from leaf import create_leaves, draw_leaves, update_leaves
    from rain import create_rain, draw_rain, update_rain
    from spring import create_petals, draw_petals, update_petals
except ImportError:
    from experiment.interface import run_instructions_screen, run_welcome_screen
    from experiment.landscape import load_backgrounds
    from experiment.leaf import create_leaves, draw_leaves, update_leaves
    from experiment.rain import create_rain, draw_rain, update_rain
    from experiment.spring import create_petals, draw_petals, update_petals

# --- Configuration Constants ---
WINDOW_TITLE = "Motion Speed and Aesthetic Judgment"
FPS = 60

# Scene keys mapped from testing keyboard controls: A -> Autumn, R -> Rain, S -> Spring
SCENE_KEYS: dict[int, tuple[str, str]] = {
    pygame.K_a: ("autumn", "Autumn"),
    pygame.K_r: ("rain", "Rain"),
    pygame.K_s: ("spring", "Spring"),
}

# Speed condition keys mapped from testing keyboard controls: 1 -> Slow, 2 -> Moderate, 3 -> Fast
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


def _draw_active_scene(
    screen: pygame.Surface,
    scene_key: str,
    scene_states: dict[str, object],
    scene_rect: pygame.Rect,
) -> None:
    """Draw the active animation clipped cleanly to the background image bounds."""
    screen.set_clip(scene_rect)
    if scene_key == "autumn":
        draw_leaves(screen, scene_states["autumn"])
    elif scene_key == "rain":
        draw_rain(screen, scene_states["rain"])
    elif scene_key == "spring":
        draw_petals(screen, scene_states["spring"])
    screen.set_clip(None)


def _draw_testing_hud(
    screen: pygame.Surface,
    font: pygame.font.Font,
    participant_id: str,
    scene_label: str,
    speed_label: str,
) -> None:
    """Display participant ID, active scene, and speed condition in the corner for testing."""
    text = f"ID: {participant_id}  |  Scene: {scene_label}  |  Speed: {speed_label}"
    text_surface = font.render(text, True, HUD_TEXT_COLOR)
    padding_x, padding_y = 10, 6

    pill = pygame.Surface(
        (text_surface.get_width() + padding_x * 2, text_surface.get_height() + padding_y * 2),
        pygame.SRCALPHA,
    )
    pygame.draw.rect(pill, HUD_BG_COLOR, pill.get_rect(), border_radius=6)
    pill.blit(text_surface, (padding_x, padding_y))
    screen.blit(pill, HUD_POSITION)


def _run_animation_prototype(
    screen: pygame.Surface,
    clock: pygame.time.Clock,
    participant_id: str,
) -> None:
    """Temporarily launch the three-scene testing prototype after the instructions screen."""
    window_width, window_height = screen.get_size()
    hud_font = pygame.font.SysFont(None, max(20, round(24 * (window_height / 720.0))))

    # Load stationary backgrounds preserving original aspect ratio inside fullscreen
    backgrounds, scene_rect = load_backgrounds(window_width, window_height)

    scene_states: dict[str, object] = {
        "autumn": create_leaves(scene_rect),
        "rain": create_rain(scene_rect),
        "spring": create_petals(scene_rect),
    }

    scene_key, scene_label = SCENE_KEYS[pygame.K_a]
    speed_label, speed_multiplier = SPEED_CONDITIONS[pygame.K_2]
    anim_time = 0.0

    running = True
    while running:
        dt = min(clock.tick(FPS) / 1000.0, 0.05)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key in SCENE_KEYS:
                    scene_key, scene_label = SCENE_KEYS[event.key]
                    anim_time = 0.0
                    _update_active_scene(scene_key, scene_states, anim_time)
                elif event.key in SPEED_CONDITIONS:
                    speed_label, speed_multiplier = SPEED_CONDITIONS[event.key]
                    anim_time = 0.0
                    _update_active_scene(scene_key, scene_states, anim_time)

        anim_time += dt * speed_multiplier
        _update_active_scene(scene_key, scene_states, anim_time)

        screen.blit(backgrounds[scene_key], (0, 0))
        _draw_active_scene(screen, scene_key, scene_states, scene_rect)
        _draw_testing_hud(screen, hud_font, participant_id, scene_label, speed_label)

        pygame.display.flip()


def main() -> None:
    """Launch fullscreen mode, run welcome and instructions, then launch the prototype."""
    pygame.init()

    # Automatically launch in fullscreen mode using the native display resolution
    screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
    pygame.display.set_caption(WINDOW_TITLE)
    clock = pygame.time.Clock()

    # 1. Welcome & Participant ID Screen
    participant_id = run_welcome_screen(screen, clock, FPS)
    if participant_id is None:
        pygame.quit()
        return

    # 2. Instructions Screen
    should_begin = run_instructions_screen(screen, clock, FPS)
    if not should_begin:
        pygame.quit()
        return

    # 3. Temporary Testing Prototype (three scenes + speed testing controls)
    _run_animation_prototype(screen, clock, participant_id)

    pygame.quit()


if __name__ == "__main__":
    main()
