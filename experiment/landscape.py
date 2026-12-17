from pathlib import Path
import pygame

# Resolve the assets folder relative to this file so paths work on any computer
ASSETS_DIR = Path(__file__).resolve().parent / "assets"

SCENE_IMAGE_FILES: dict[str, str] = {
    "autumn": "autumn_background.png.png",
    "rain": "rain_background.png.png",
    "spring": "spring_background.png.png",
}


def get_window_size_for_aspect(target_height: int = 650) -> tuple[int, int]:
    """Compute window (width, height) matching the background images' aspect ratio."""
    sample_path = ASSETS_DIR / SCENE_IMAGE_FILES["autumn"]
    sample_image = pygame.image.load(str(sample_path))
    img_width, img_height = sample_image.get_size()
    scaled_width = round(target_height * (img_width / img_height))
    return scaled_width, target_height


def _scale_preserving_aspect(
    image: pygame.Surface,
    target_width: int,
    target_height: int,
) -> pygame.Surface:
    """Scale an image smoothly while preserving its original aspect ratio."""
    img_width, img_height = image.get_size()
    scale = min(target_width / img_width, target_height / img_height)
    new_size = (round(img_width * scale), round(img_height * scale))

    scaled = pygame.transform.smoothscale(image, new_size).convert()
    if new_size == (target_width, target_height):
        return scaled

    # If the window differs from the image aspect ratio, center without stretching
    canvas = pygame.Surface((target_width, target_height)).convert()
    canvas.fill((0, 0, 0))
    rect = scaled.get_rect(center=(target_width // 2, target_height // 2))
    canvas.blit(scaled, rect)
    return canvas


def load_backgrounds(window_width: int, window_height: int) -> dict[str, pygame.Surface]:
    """Load and pre-scale all three stationary scene backgrounds once at startup."""
    backgrounds: dict[str, pygame.Surface] = {}
    for scene_key, filename in SCENE_IMAGE_FILES.items():
        image_path = ASSETS_DIR / filename
        raw_image = pygame.image.load(str(image_path))
        backgrounds[scene_key] = _scale_preserving_aspect(raw_image, window_width, window_height)
    return backgrounds
