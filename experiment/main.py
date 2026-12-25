import csv
from datetime import datetime
from pathlib import Path
import random
import pygame

# Import participant screens, background loader, and nature animation modules
try:
    from interface import (
        run_end_screen,
        run_fixation_screen,
        run_instructions_screen,
        run_rating_screen,
        run_transition_screen,
        run_welcome_screen,
    )
    from landscape import load_backgrounds
    from leaf import create_leaves, draw_leaves, update_leaves
    from rain import create_rain, draw_rain, update_rain
    from spring import create_petals, draw_petals, update_petals
except ImportError:
    from experiment.interface import (
        run_end_screen,
        run_fixation_screen,
        run_instructions_screen,
        run_rating_screen,
        run_transition_screen,
        run_welcome_screen,
    )
    from experiment.landscape import load_backgrounds
    from experiment.leaf import create_leaves, draw_leaves, update_leaves
    from experiment.rain import create_rain, draw_rain, update_rain
    from experiment.spring import create_petals, draw_petals, update_petals

# --- Experiment Settings ---
WINDOW_TITLE = "Motion Speed and Aesthetic Judgment"
FPS = 60

FIXATION_DURATION_MS = 500
ANIMATION_DURATION_MS = 6000

# Fixed random seed ensures balanced, reproducible speed assignment for IDs 01-99
ASSIGNMENT_SEED = 42

SPEED_MULTIPLIERS = {
    "slow": 0.5,
    "moderate": 1.0,
    "fast": 2.0,
}

# Within-subjects scene types and their corresponding background keys
SCENES = ["autumn", "rainfall", "spring"]
BACKGROUND_KEYS = {
    "autumn": "autumn",
    "rainfall": "rain",
    "spring": "spring",
}

AESTHETIC_QUESTION = "How aesthetically pleasing did you find the animation?"
CALMNESS_QUESTION = "How calm did the animation make you feel?"

CSV_COLUMNS = [
    "participant_id",
    "speed_condition",
    "speed_multiplier",
    "trial_number",
    "scene_type",
    "aesthetic_rating",
    "calmness_rating",
]

DEFAULT_RAW_DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"


def create_speed_assignment_table(seed: int = ASSIGNMENT_SEED) -> dict[str, str]:
    """Assign participant IDs 01-99 evenly across slow, moderate, and fast (33 each)."""
    conditions = ["slow"] * 33 + ["moderate"] * 33 + ["fast"] * 33
    rng = random.Random(seed)
    rng.shuffle(conditions)

    assignment: dict[str, str] = {}
    for index in range(1, 100):
        participant_id = f"{index:02d}"
        assignment[participant_id] = conditions[index - 1]
    return assignment


def get_assigned_speed(
    participant_id: str,
    assignment_table: dict[str, str],
) -> tuple[str, float]:
    """Return (speed_condition, speed_multiplier) for a formatted participant ID."""
    speed_condition = assignment_table[participant_id]
    speed_multiplier = SPEED_MULTIPLIERS[speed_condition]
    return speed_condition, speed_multiplier


def create_trial_order() -> list[str]:
    """Return the three nature scenes in a fresh random order for one session."""
    order = list(SCENES)
    random.shuffle(order)
    return order


def _update_scene_state(scene_type: str, scene_states: dict[str, object], anim_time: float) -> None:
    """Update the particle positions for the given scene at animation time anim_time."""
    if scene_type == "autumn":
        update_leaves(scene_states["autumn"], anim_time)
    elif scene_type == "rainfall":
        update_rain(scene_states["rainfall"], anim_time)
    elif scene_type == "spring":
        update_petals(scene_states["spring"], anim_time)


def _draw_scene_state(
    screen: pygame.Surface,
    scene_type: str,
    scene_states: dict[str, object],
    scene_rect: pygame.Rect,
) -> None:
    """Draw the active scene animation clipped inside the background image rectangle."""
    screen.set_clip(scene_rect)
    if scene_type == "autumn":
        draw_leaves(screen, scene_states["autumn"])
    elif scene_type == "rainfall":
        draw_rain(screen, scene_states["rainfall"])
    elif scene_type == "spring":
        draw_petals(screen, scene_states["spring"])
    screen.set_clip(None)


def run_scene_animation(
    screen: pygame.Surface,
    clock: pygame.time.Clock,
    scene_type: str,
    speed_multiplier: float,
    background: pygame.Surface,
    scene_states: dict[str, object],
    scene_rect: pygame.Rect,
    duration_ms: int = ANIMATION_DURATION_MS,
) -> bool:
    """Play one nature animation for duration_ms milliseconds at speed_multiplier.

    Returns True when the duration finishes normally, or False if exited early.
    """
    # Reset animation to its initial state and clear leftover key/mouse events
    anim_time = 0.0
    _update_scene_state(scene_type, scene_states, anim_time)
    pygame.event.clear()

    # Reset the clock tick so the elapsed-time measurement starts cleanly
    clock.tick(FPS)
    start_ticks = pygame.time.get_ticks()

    while True:
        dt = min(clock.tick(FPS) / 1000.0, 0.05)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return False

        # Stop automatically after the fixed real-world duration regardless of speed
        if pygame.time.get_ticks() - start_ticks >= duration_ms:
            return True

        anim_time += dt * speed_multiplier
        _update_scene_state(scene_type, scene_states, anim_time)

        screen.blit(background, (0, 0))
        _draw_scene_state(screen, scene_type, scene_states, scene_rect)
        pygame.display.flip()


def save_results_csv(
    participant_id: str,
    trial_rows: list[dict[str, object]],
    output_dir: Path | None = None,
) -> Path:
    """Save completed trial rows to a timestamped CSV file inside data/raw/."""
    target_dir = output_dir if output_dir is not None else DEFAULT_RAW_DATA_DIR
    target_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    file_path = target_dir / f"participant_{participant_id}_{timestamp}.csv"

    with open(file_path, mode="w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        writer.writerows(trial_rows)

    return file_path


def main() -> None:
    """Run the complete visual perception experiment from welcome screen to CSV export."""
    pygame.init()

    # Open in fullscreen mode using the native display resolution
    screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
    pygame.display.set_caption(WINDOW_TITLE)
    clock = pygame.time.Clock()

    assignment_table = create_speed_assignment_table()

    # 1. Welcome and Participant ID Screen
    participant_id = run_welcome_screen(screen, clock, FPS)
    if participant_id is None:
        pygame.quit()
        return

    speed_condition, speed_multiplier = get_assigned_speed(participant_id, assignment_table)

    # 2. Instructions Screen
    should_begin = run_instructions_screen(screen, clock, FPS)
    if not should_begin:
        pygame.quit()
        return

    # Load stationary backgrounds and initialize deterministic particle states
    window_width, window_height = screen.get_size()
    backgrounds, scene_rect = load_backgrounds(window_width, window_height)
    scene_states: dict[str, object] = {
        "autumn": create_leaves(scene_rect),
        "rainfall": create_rain(scene_rect),
        "spring": create_petals(scene_rect),
    }

    # Randomize the order of the three scenes for this participant session
    trial_order = create_trial_order()
    trial_rows: list[dict[str, object]] = []

    # 3. Run the three automated trials (no data saved if participant exits early)
    for trial_number, scene_type in enumerate(trial_order, start=1):
        # Step 1: Fixation cross (500 ms)
        if not run_fixation_screen(screen, clock, FIXATION_DURATION_MS, FPS):
            pygame.quit()
            return

        # Step 2: Nature animation (6 seconds at assigned speed)
        bg_surface = backgrounds[BACKGROUND_KEYS[scene_type]]
        if not run_scene_animation(
            screen=screen,
            clock=clock,
            scene_type=scene_type,
            speed_multiplier=speed_multiplier,
            background=bg_surface,
            scene_states=scene_states,
            scene_rect=scene_rect,
            duration_ms=ANIMATION_DURATION_MS,
        ):
            pygame.quit()
            return

        # Step 3: Aesthetic judgment (1-7)
        aesthetic_rating = run_rating_screen(screen, clock, AESTHETIC_QUESTION, FPS)
        if aesthetic_rating is None:
            pygame.quit()
            return

        # Step 4: Perceived calmness (1-7)
        calmness_rating = run_rating_screen(screen, clock, CALMNESS_QUESTION, FPS)
        if calmness_rating is None:
            pygame.quit()
            return

        trial_rows.append(
            {
                "participant_id": participant_id,
                "speed_condition": speed_condition,
                "speed_multiplier": speed_multiplier,
                "trial_number": trial_number,
                "scene_type": scene_type,
                "aesthetic_rating": aesthetic_rating,
                "calmness_rating": calmness_rating,
            }
        )

        # Show transition screen after trials 1 and 2, but not after the final trial
        if trial_number < len(trial_order):
            if not run_transition_screen(screen, clock, FPS):
                pygame.quit()
                return

    # 4. Save completed session data and show end screen
    save_results_csv(participant_id, trial_rows)
    run_end_screen(screen, clock, FPS)
    pygame.quit()


if __name__ == "__main__":
    main()
