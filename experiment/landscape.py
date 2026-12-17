from pathlib import Path
import pygame

# Resolve the assets folder relative to this file so paths work on any computer
ASSETS_DIR = Path(__file__).resolve().parent / "assets"

SCENE_IMAGE_FILES: dict[str, str] = {
    "autumn": "autumn_background.png",
    "rain": "rain_background.png",
    "spring": "spring_background.png",
}

LETTERBOX_COLOR = (36, 38, 42)


def get_scene_rect(window_width: int, window_height: int) -> pygame.Rect:
    """Compute the centered rectangle that preserves the background image aspect ratio."""
    sample_path = ASSETS_DIR / SCENE_IMAGE_FILES["autumn"]
    sample_image = pygame.image.load(str(sample_path))
    img_width, img_height = sample_image.get_size()

    scale = min(window_width / img_width, window_height / img_height)
    scaled_w = round(img_width * scale)
    scaled_h = round(img_height * scale)

    rect = pygame.Rect(0, 0, scaled_w, scaled_h)
    rect.center = (window_width // 2, window_height // 2)
    return rect


def _scale_preserving_aspect(
    image: pygame.Surface,
    window_width: int,
    window_height: int,
    scene_rect: pygame.Rect,
) -> pygame.Surface:
    """Scale an image smoothly into scene_rect without stretching or cropping."""
    scaled = pygame.transform.smoothscale(image, scene_rect.size).convert()
    if scene_rect.size == (window_width, window_height) and scene_rect.topleft == (0, 0):
        return scaled

    canvas = pygame.Surface((window_width, window_height)).convert()
    canvas.fill(LETTERBOX_COLOR)
    canvas.blit(scaled, scene_rect.topleft)
    return canvas


def load_backgrounds(window_width: int, window_height: int) -> tuple[dict[str, pygame.Surface], pygame.Rect]:
    """Load and pre-scale all three stationary scene backgrounds once at startup."""
    scene_rect = get_scene_rect(window_width, window_height)
    backgrounds: dict[str, pygame.Surface] = {}
    for scene_key, filename in SCENE_IMAGE_FILES.items():
        image_path = ASSETS_DIR / filename
        raw_image = pygame.image.load(str(image_path))
        backgrounds[scene_key] = _scale_preserving_aspect(raw_image, window_width, window_height, scene_rect)
    return backgrounds, scene_rect
