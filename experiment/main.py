import pygame

# --- Configuration Constants ---
# Window dimensions in pixels
WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 700

# Title shown at the top of the window
WINDOW_TITLE = "Motion Speed and Aesthetic Judgment"

# Neutral gray color using RGB (Red, Green, Blue) values from 0 to 255
BACKGROUND_COLOR = (128, 128, 128)

# Target frame rate (frames per second)
FPS = 60


def main() -> None:
    """Initialize and run the basic Pygame window."""
    # Start all Pygame modules so we can create a window and handle events
    pygame.init()

    # Create the display window with the specified width and height
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption(WINDOW_TITLE)

    # Create a Clock object to help control how fast the loop runs
    clock = pygame.time.Clock()

    # This variable keeps the main loop running until the user decides to quit
    running = True

    # --- Main Loop ---
    # Every frame, we check for user input, draw the screen, and wait for the next frame
    while running:
        # 1. Event Handling: check everything the user did since the last frame
        for event in pygame.event.get():
            # Close if the user clicks the window's 'X' button
            if event.type == pygame.QUIT:
                running = False
            # Close if the user presses the Escape key
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False

        # 2. Drawing: fill the entire window with the neutral gray background color
        screen.fill(BACKGROUND_COLOR)

        # 3. Display Update: show everything we just drew on the screen
        pygame.display.flip()

        # 4. Frame Rate Control: pause briefly if needed to stay at 60 FPS
        clock.tick(FPS)

    # Cleanly shut down Pygame when the loop ends
    pygame.quit()


# Run main() only when this file is executed directly
if __name__ == "__main__":
    main()
