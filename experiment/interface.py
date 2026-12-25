import pygame

# --- Minimalist Psychology Experiment Palette ---
BACKGROUND_COLOR = (36, 38, 42)        # Neutral dark gray background
TEXT_PRIMARY = (236, 238, 242)         # Soft off-white for readable text
TEXT_SECONDARY = (165, 170, 178)       # Muted gray for secondary prompts
TEXT_ERROR = (224, 128, 120)           # Understated warning text

INPUT_BG = (26, 28, 32)
INPUT_BORDER = (120, 128, 140)

BUTTON_ACTIVE_BG = (68, 108, 152)
BUTTON_HOVER_BG = (82, 124, 172)
BUTTON_DISABLED_BG = (54, 58, 64)
BUTTON_DISABLED_TEXT = (128, 134, 142)

OPTION_BG = (48, 52, 58)
OPTION_HOVER_BG = (72, 106, 144)
OPTION_BORDER = (128, 136, 148)
FIXATION_COLOR = (240, 240, 240)

# Exact participant instructions required by the experimental protocol
INSTRUCTIONS_PARAGRAPHS = (
    "You will view three animated nature scenes.",
    "After each animation, you will be asked to evaluate its aesthetic appeal and how calm it makes you feel.",
    "Please use the rating scales to indicate your personal experience. There are no right or wrong answers.",
)

END_PARAGRAPHS = (
    "Thank you for your participation!",
    "You have completed the experiment.",
)

# Maps both top-row and numpad keys 1-7 to integer rating values
RATING_KEY_MAP: dict[int, int] = {
    pygame.K_1: 1,
    pygame.K_2: 2,
    pygame.K_3: 3,
    pygame.K_4: 4,
    pygame.K_5: 5,
    pygame.K_6: 6,
    pygame.K_7: 7,
    pygame.K_KP1: 1,
    pygame.K_KP2: 2,
    pygame.K_KP3: 3,
    pygame.K_KP4: 4,
    pygame.K_KP5: 5,
    pygame.K_KP6: 6,
    pygame.K_KP7: 7,
}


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


def _draw_centered_paragraphs(
    screen: pygame.Surface,
    paragraphs: tuple[str, ...],
    font: pygame.font.Font,
    color: tuple[int, int, int],
    max_width: int,
    paragraph_gap: int,
    vertical_offset: int = 0,
) -> None:
    """Render one or more wrapped paragraphs centered horizontally and vertically."""
    screen_width, screen_height = screen.get_size()
    line_height = round(font.get_linesize() * 1.35)
    wrapped = [_wrap_text(text, font, max_width) for text in paragraphs]

    total_height = (
        sum(len(lines) * line_height for lines in wrapped)
        + paragraph_gap * max(0, len(wrapped) - 1)
    )
    y = (screen_height - total_height) // 2 + vertical_offset

    for lines in wrapped:
        for line in lines:
            line_surf = font.render(line, True, color)
            line_rect = line_surf.get_rect(centerx=screen_width // 2, top=y)
            screen.blit(line_surf, line_rect)
            y += line_height
        y += paragraph_gap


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
    pygame.event.clear()

    while True:
        clock.tick(fps)
        mouse_pos = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None
            if event.type == pygame.KEYDOWN:
                if getattr(event, "repeat", 0):
                    continue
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

        screen.fill(BACKGROUND_COLOR)

        title_surf = title_font.render("Visual Perception Experiment", True, TEXT_PRIMARY)
        screen.blit(title_surf, title_surf.get_rect(center=(center_x, center_y - round(150 * scale))))

        label_surf = label_font.render("Participant ID", True, TEXT_PRIMARY)
        screen.blit(label_surf, label_surf.get_rect(center=(center_x, input_rect.top - round(28 * scale))))

        pygame.draw.rect(screen, INPUT_BG, input_rect, border_radius=round(8 * scale))
        pygame.draw.rect(screen, INPUT_BORDER, input_rect, width=max(1, round(2 * scale)), border_radius=round(8 * scale))

        if raw_id:
            id_surf = input_font.render(raw_id, True, TEXT_PRIMARY)
            screen.blit(id_surf, id_surf.get_rect(center=input_rect.center))
        else:
            placeholder_surf = hint_font.render("01-99", True, TEXT_SECONDARY)
            screen.blit(placeholder_surf, placeholder_surf.get_rect(center=input_rect.center))

        if error_message:
            msg_surf = hint_font.render(error_message, True, TEXT_ERROR)
        else:
            msg_surf = hint_font.render("Enter a two-digit ID (1 to 99)", True, TEXT_SECONDARY)
        screen.blit(msg_surf, msg_surf.get_rect(center=(center_x, input_rect.bottom + round(24 * scale))))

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

    Returns True when SPACE is pressed to begin, or False if exited.
    """
    screen_width, screen_height = screen.get_size()
    scale = _get_ui_scale(screen_width, screen_height)

    body_font = _create_font(round(27 * scale))
    prompt_font = _create_font(round(24 * scale), bold=True)
    max_text_width = min(round(screen_width * 0.74), round(940 * scale))

    # Clear leftover input events and wait until SPACE is not held down
    pygame.event.clear()
    ready_for_input = False

    while True:
        clock.tick(fps)

        if not ready_for_input and not pygame.key.get_pressed()[pygame.K_SPACE]:
            ready_for_input = True

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if getattr(event, "repeat", 0):
                    continue
                if event.key == pygame.K_ESCAPE:
                    return False
                if ready_for_input and event.key == pygame.K_SPACE:
                    return True

        screen.fill(BACKGROUND_COLOR)
        _draw_centered_paragraphs(
            screen=screen,
            paragraphs=INSTRUCTIONS_PARAGRAPHS,
            font=body_font,
            color=TEXT_PRIMARY,
            max_width=max_text_width,
            paragraph_gap=round(24 * scale),
            vertical_offset=-round(36 * scale),
        )

        begin_surf = prompt_font.render("Press SPACE to begin.", True, TEXT_SECONDARY)
        screen.blit(begin_surf, begin_surf.get_rect(center=(screen_width // 2, screen_height - round(85 * scale))))

        pygame.display.flip()


def run_fixation_screen(
    screen: pygame.Surface,
    clock: pygame.time.Clock,
    duration_ms: int = 500,
    fps: int = 60,
) -> bool:
    """Display a centered white fixation cross for duration_ms milliseconds.

    Returns True after the duration elapses, or False if the user exits early.
    """
    screen_width, screen_height = screen.get_size()
    scale = _get_ui_scale(screen_width, screen_height)

    center_x = screen_width // 2
    center_y = screen_height // 2
    arm_length = round(18 * scale)
    line_thickness = max(2, round(4 * scale))

    pygame.event.clear()
    start_ticks = pygame.time.get_ticks()

    while True:
        clock.tick(fps)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return False

        if pygame.time.get_ticks() - start_ticks >= duration_ms:
            return True

        screen.fill(BACKGROUND_COLOR)
        pygame.draw.line(
            screen, FIXATION_COLOR,
            (center_x - arm_length, center_y), (center_x + arm_length, center_y),
            line_thickness,
        )
        pygame.draw.line(
            screen, FIXATION_COLOR,
            (center_x, center_y - arm_length), (center_x, center_y + arm_length),
            line_thickness,
        )
        pygame.display.flip()


def _any_rating_input_held() -> bool:
    """Return True if any 1-7 rating key or the left mouse button is currently held down."""
    if pygame.mouse.get_pressed()[0]:
        return True
    pressed_keys = pygame.key.get_pressed()
    return any(pressed_keys[key] for key in RATING_KEY_MAP)


def run_rating_screen(
    screen: pygame.Surface,
    clock: pygame.time.Clock,
    question_text: str,
    fps: int = 60,
) -> int | None:
    """Display a 1-to-7 horizontal rating scale for one question.

    Accepts mouse clicks or number keys 1-7 after all prior inputs are released.
    Returns an integer from 1 to 7, or None if the user exits.
    """
    screen_width, screen_height = screen.get_size()
    scale = _get_ui_scale(screen_width, screen_height)

    question_font = _create_font(round(30 * scale), bold=True)
    number_font = _create_font(round(26 * scale), bold=True)
    anchor_font = _create_font(round(19 * scale))
    hint_font = _create_font(round(18 * scale))

    box_size = round(68 * scale)
    box_gap = round(22 * scale)
    total_scale_width = 7 * box_size + 6 * box_gap
    start_x = (screen_width - total_scale_width) // 2
    boxes_y = screen_height // 2 - round(10 * scale)

    option_rects: list[tuple[int, pygame.Rect]] = []
    for rating in range(1, 8):
        x = start_x + (rating - 1) * (box_size + box_gap)
        option_rects.append((rating, pygame.Rect(x, boxes_y, box_size, box_size)))

    # Discard queued events and require inputs to be released before accepting a new rating
    pygame.event.clear()
    ready_for_input = False

    while True:
        clock.tick(fps)
        mouse_pos = pygame.mouse.get_pos()

        if not ready_for_input and not _any_rating_input_held():
            ready_for_input = True

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None
            if event.type == pygame.KEYDOWN:
                if getattr(event, "repeat", 0):
                    continue
                if event.key == pygame.K_ESCAPE:
                    return None
                if ready_for_input and event.key in RATING_KEY_MAP:
                    return RATING_KEY_MAP[event.key]
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if ready_for_input:
                    for rating, rect in option_rects:
                        if rect.collidepoint(event.pos):
                            return rating

        screen.fill(BACKGROUND_COLOR)

        # Question text centered above the scale
        _draw_centered_paragraphs(
            screen=screen,
            paragraphs=(question_text,),
            font=question_font,
            color=TEXT_PRIMARY,
            max_width=min(round(screen_width * 0.78), round(960 * scale)),
            paragraph_gap=0,
            vertical_offset=-round(125 * scale),
        )

        # Draw 7 response boxes from 1 to 7
        border_radius = round(8 * scale)
        border_width = max(1, round(2 * scale))
        for rating, rect in option_rects:
            is_hovered = ready_for_input and rect.collidepoint(mouse_pos)
            bg_color = OPTION_HOVER_BG if is_hovered else OPTION_BG
            pygame.draw.rect(screen, bg_color, rect, border_radius=border_radius)
            pygame.draw.rect(screen, OPTION_BORDER, rect, width=border_width, border_radius=border_radius)

            num_surf = number_font.render(str(rating), True, TEXT_PRIMARY)
            screen.blit(num_surf, num_surf.get_rect(center=rect.center))

        # Endpoint anchor labels under 1 ("Not at all") and 7 ("Extremely")
        first_rect = option_rects[0][1]
        last_rect = option_rects[-1][1]
        anchor_y = first_rect.bottom + round(22 * scale)

        left_anchor = anchor_font.render("Not at all", True, TEXT_SECONDARY)
        right_anchor = anchor_font.render("Extremely", True, TEXT_SECONDARY)
        screen.blit(left_anchor, left_anchor.get_rect(center=(first_rect.centerx, anchor_y)))
        screen.blit(right_anchor, right_anchor.get_rect(center=(last_rect.centerx, anchor_y)))

        # Subtle response input hint
        hint_surf = hint_font.render("Click a number or press keys 1-7", True, TEXT_SECONDARY)
        screen.blit(hint_surf, hint_surf.get_rect(center=(screen_width // 2, screen_height - round(85 * scale))))

        pygame.display.flip()


def run_transition_screen(
    screen: pygame.Surface,
    clock: pygame.time.Clock,
    fps: int = 60,
) -> bool:
    """Display the between-trial transition screen until SPACE or Continue is used.

    Returns True to start the next trial, or False if the user exits early.
    """
    screen_width, screen_height = screen.get_size()
    scale = _get_ui_scale(screen_width, screen_height)

    title_font = _create_font(round(32 * scale), bold=True)
    prompt_font = _create_font(round(24 * scale))
    button_font = _create_font(round(24 * scale), bold=True)

    button_rect = pygame.Rect(0, 0, round(190 * scale), round(52 * scale))
    button_rect.center = (screen_width // 2, screen_height // 2 + round(75 * scale))

    # Clear queued events and wait until SPACE and the left mouse button are released
    pygame.event.clear()
    ready_for_input = False

    while True:
        clock.tick(fps)
        mouse_pos = pygame.mouse.get_pos()

        if (
            not ready_for_input
            and not pygame.key.get_pressed()[pygame.K_SPACE]
            and not pygame.mouse.get_pressed()[0]
        ):
            ready_for_input = True

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if getattr(event, "repeat", 0):
                    continue
                if event.key == pygame.K_ESCAPE:
                    return False
                if ready_for_input and event.key == pygame.K_SPACE:
                    return True
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if ready_for_input and button_rect.collidepoint(event.pos):
                    return True

        screen.fill(BACKGROUND_COLOR)

        _draw_centered_paragraphs(
            screen=screen,
            paragraphs=("Ready for the next animation?",),
            font=title_font,
            color=TEXT_PRIMARY,
            max_width=min(round(screen_width * 0.74), round(920 * scale)),
            paragraph_gap=0,
            vertical_offset=-round(75 * scale),
        )

        prompt_surf = prompt_font.render("Press SPACE when you are ready.", True, TEXT_SECONDARY)
        screen.blit(
            prompt_surf,
            prompt_surf.get_rect(center=(screen_width // 2, screen_height // 2 - round(5 * scale))),
        )

        btn_bg = BUTTON_HOVER_BG if button_rect.collidepoint(mouse_pos) else BUTTON_ACTIVE_BG
        pygame.draw.rect(screen, btn_bg, button_rect, border_radius=round(8 * scale))
        btn_surf = button_font.render("Continue", True, TEXT_PRIMARY)
        screen.blit(btn_surf, btn_surf.get_rect(center=button_rect.center))

        pygame.display.flip()


def run_end_screen(
    screen: pygame.Surface,
    clock: pygame.time.Clock,
    fps: int = 60,
) -> None:
    """Display the final thank-you screen until the user presses SPACE, ESC, or closes."""
    screen_width, screen_height = screen.get_size()
    scale = _get_ui_scale(screen_width, screen_height)

    body_font = _create_font(round(32 * scale), bold=True)
    prompt_font = _create_font(round(24 * scale))
    max_text_width = min(round(screen_width * 0.74), round(920 * scale))

    pygame.event.clear()
    ready_for_input = False

    while True:
        clock.tick(fps)
        pressed = pygame.key.get_pressed()
        if not ready_for_input and not pressed[pygame.K_SPACE] and not pressed[pygame.K_ESCAPE]:
            ready_for_input = True

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return
            if event.type == pygame.KEYDOWN:
                if getattr(event, "repeat", 0):
                    continue
                if ready_for_input and event.key in (pygame.K_SPACE, pygame.K_ESCAPE):
                    return

        screen.fill(BACKGROUND_COLOR)
        _draw_centered_paragraphs(
            screen=screen,
            paragraphs=END_PARAGRAPHS,
            font=body_font,
            color=TEXT_PRIMARY,
            max_width=max_text_width,
            paragraph_gap=round(24 * scale),
            vertical_offset=-round(30 * scale),
        )

        exit_surf = prompt_font.render("Press SPACE or ESC to exit.", True, TEXT_SECONDARY)
        screen.blit(exit_surf, exit_surf.get_rect(center=(screen_width // 2, screen_height - round(85 * scale))))

        pygame.display.flip()
