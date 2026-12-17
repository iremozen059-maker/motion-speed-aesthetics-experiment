import pygame

# --- Minimalist Psychology Experiment Palette ---
BACKGROUND_COLOR = (36, 38, 42)        # Calm neutral dark gray
TEXT_PRIMARY = (236, 238, 242)         # Soft off-white for readable text
TEXT_SECONDARY = (165, 170, 178)       # Muted gray for secondary prompts
TEXT_ERROR = (224, 128, 120)           # Understated warning text

INPUT_BG = (26, 28, 32)
INPUT_BORDER = (120, 128, 140)

BUTTON_ACTIVE_BG = (68, 108, 152)
BUTTON_HOVER_BG = (82, 124, 172)
BUTTON_DISABLED_BG = (54, 58, 64)
BUTTON_DISABLED_TEXT = (128, 134, 142)

INSTRUCTIONS_PARAGRAPHS = (
    "You will view three animated nature scenes. After each animation, you will be "
    "asked to evaluate its aesthetic appeal and how calm it makes you feel.",
    "There are no right or wrong answers. Please respond based on your personal experience.",
)


def _get_ui_scale(screen_width: int, screen_height: int) -> float:
    """Compute a proportional UI scale factor relative to a 1280x720 baseline."""
    raw_scale = min(screen_width / 1280.0, screen_height / 720.0)
    return max(0.75, min(2.2, raw_scale))


def _create_font(size: int, bold: bool = False) -> pygame.font.Font:
    """Create a clean sans-serif font scaled to the current display."""
    return pygame.font.SysFont("segoeui,arial,helvetica,sans", max(14, size), bold=bold)


def is_valid_participant_id(raw_text: str) -> bool:
    """Return True only if raw_text is 1 or 2 ASCII digits representing 1..99."""
    if not (1 <= len(raw_text) <= 2):
        return False
    if not all("0" <= ch <= "9" for ch in raw_text):
        return False
    return 1 <= int(raw_text) <= 99


def format_participant_id(raw_text: str) -> str:
    """Format a valid 1- or 2-digit participant ID as two digits (e.g., '5' -> '05')."""
    return f"{int(raw_text):02d}"


def _wrap_text(text: str, font: pygame.font.Font, max_width: int) -> list[str]:
    """Wrap a paragraph into lines that fit within max_width pixels."""
    words = text.split()
    lines: list[str] = []
    current_line = ""

    for word in words:
        candidate = word if not current_line else f"{current_line} {word}"
        if font.size(candidate)[0] <= max_width:
            current_line = candidate
        else:
            if current_line:
                lines.append(current_line)
            current_line = word

    if current_line:
        lines.append(current_line)
    return lines


def run_welcome_screen(
    screen: pygame.Surface,
    clock: pygame.time.Clock,
    fps: int = 60,
) -> str | None:
    """Display the Welcome and Participant ID screen.

    Returns the formatted 2-digit participant ID ('01'..'99'), or None if exited.
    """
    screen_width, screen_height = screen.get_size()
    scale = _get_ui_scale(screen_width, screen_height)

    title_font = _create_font(round(42 * scale), bold=True)
    label_font = _create_font(round(24 * scale))
    input_font = _create_font(round(34 * scale), bold=True)
    hint_font = _create_font(round(18 * scale))
    button_font = _create_font(round(24 * scale), bold=True)

    center_x = screen_width // 2
    center_y = screen_height // 2

    input_rect = pygame.Rect(0, 0, round(150 * scale), round(62 * scale))
    input_rect.center = (center_x, center_y + round(10 * scale))

    button_rect = pygame.Rect(0, 0, round(190 * scale), round(52 * scale))
    button_rect.center = (center_x, center_y + round(135 * scale))

    raw_id = ""
    error_message = ""

    while True:
        clock.tick(fps)
        mouse_pos = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return None
                if event.key == pygame.K_BACKSPACE:
                    raw_id = raw_id[:-1]
                    error_message = ""
                elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    if is_valid_participant_id(raw_id):
                        return format_participant_id(raw_id)
                    error_message = "Please enter a Participant ID from 01 to 99."
                elif len(event.unicode) == 1 and "0" <= event.unicode <= "9":
                    if len(raw_id) < 2:
                        raw_id += event.unicode
                        error_message = ""
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if button_rect.collidepoint(event.pos):
                    if is_valid_participant_id(raw_id):
                        return format_participant_id(raw_id)
                    error_message = "Please enter a Participant ID from 01 to 99."

        valid_id = is_valid_participant_id(raw_id)

        # --- Draw Static Welcome Interface ---
        screen.fill(BACKGROUND_COLOR)

        # Title
        title_surf = title_font.render("Visual Perception Experiment", True, TEXT_PRIMARY)
        title_rect = title_surf.get_rect(center=(center_x, center_y - round(150 * scale)))
        screen.blit(title_surf, title_rect)

        # Participant ID prompt
        label_surf = label_font.render("Participant ID", True, TEXT_PRIMARY)
        label_rect = label_surf.get_rect(center=(center_x, input_rect.top - round(28 * scale)))
        screen.blit(label_surf, label_rect)

        # Input field
        pygame.draw.rect(screen, INPUT_BG, input_rect, border_radius=round(8 * scale))
        pygame.draw.rect(screen, INPUT_BORDER, input_rect, width=max(1, round(2 * scale)), border_radius=round(8 * scale))

        if raw_id:
            id_surf = input_font.render(raw_id, True, TEXT_PRIMARY)
            screen.blit(id_surf, id_surf.get_rect(center=input_rect.center))
        else:
            placeholder_surf = hint_font.render("01-99", True, TEXT_SECONDARY)
            screen.blit(placeholder_surf, placeholder_surf.get_rect(center=input_rect.center))

        # Helper or validation message
        if error_message:
            msg_surf = hint_font.render(error_message, True, TEXT_ERROR)
        else:
            msg_surf = hint_font.render("Enter a two-digit ID (1 to 99)", True, TEXT_SECONDARY)
        msg_rect = msg_surf.get_rect(center=(center_x, input_rect.bottom + round(24 * scale)))
        screen.blit(msg_surf, msg_rect)

        # Continue button
        if valid_id:
            btn_bg = BUTTON_HOVER_BG if button_rect.collidepoint(mouse_pos) else BUTTON_ACTIVE_BG
            btn_fg = TEXT_PRIMARY
        else:
            btn_bg = BUTTON_DISABLED_BG
            btn_fg = BUTTON_DISABLED_TEXT

        pygame.draw.rect(screen, btn_bg, button_rect, border_radius=round(8 * scale))
        btn_surf = button_font.render("Continue", True, btn_fg)
        screen.blit(btn_surf, btn_surf.get_rect(center=button_rect.center))

        pygame.display.flip()


def run_instructions_screen(
    screen: pygame.Surface,
    clock: pygame.time.Clock,
    fps: int = 60,
) -> bool:
    """Display the participant instructions screen.

    Returns True when the user presses SPACE to begin, or False if exited.
    """
    screen_width, screen_height = screen.get_size()
    scale = _get_ui_scale(screen_width, screen_height)

    body_font = _create_font(round(28 * scale))
    prompt_font = _create_font(round(24 * scale), bold=True)

    max_text_width = min(round(screen_width * 0.72), round(920 * scale))
    line_height = round(body_font.get_linesize() * 1.35)
    paragraph_gap = round(28 * scale)

    wrapped_paragraphs = [
        _wrap_text(paragraph, body_font, max_text_width)
        for paragraph in INSTRUCTIONS_PARAGRAPHS
    ]

    total_text_height = (
        sum(len(lines) * line_height for lines in wrapped_paragraphs)
        + paragraph_gap * (len(wrapped_paragraphs) - 1)
    )
    start_y = (screen_height - total_text_height) // 2 - round(30 * scale)

    while True:
        clock.tick(fps)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
                if event.key == pygame.K_SPACE:
                    return True

        screen.fill(BACKGROUND_COLOR)

        y = start_y
        for lines in wrapped_paragraphs:
            for line in lines:
                line_surf = body_font.render(line, True, TEXT_PRIMARY)
                line_rect = line_surf.get_rect(centerx=screen_width // 2, top=y)
                screen.blit(line_surf, line_rect)
                y += line_height
            y += paragraph_gap

        begin_surf = prompt_font.render("Press SPACE to begin", True, TEXT_SECONDARY)
        begin_rect = begin_surf.get_rect(center=(screen_width // 2, screen_height - round(85 * scale)))
        screen.blit(begin_surf, begin_rect)

        pygame.display.flip()
