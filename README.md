# The Effect of Motion Speed on Aesthetic Judgment and Perceived Calmness

## Project Overview

This project aims to investigate the effect of motion speed on aesthetic judgment and perceived calmness through a visual perception experiment developed in Python.

## Research Question

How does motion speed affect aesthetic judgment and perceived calmness?

## Hypotheses

H1: Slower movements will be perceived as more calming than faster movements.

H2: Moderate-speed movements will receive higher aesthetic ratings than slow and fast movements.

## Experimental Design

The experiment uses a 3 × 3 mixed factorial design.

- **Between-subjects variable:** Motion speed (slow, moderate, fast).
- **Within-subjects variable:** Scene type (autumn, rainfall, spring).
- **Dependent variables:** Aesthetic judgment and perceived calmness.

Each participant will view all three nature scenes once at a single assigned motion speed. The presentation order of the scenes will be randomized.

Both dependent variables will be measured using a 7-point rating scale.

Simulated participant data will be used to demonstrate the statistical analysis.

## Team Roles

- İrem Özen: Experimental design and programming.
- Esmanur Usluoğlu: Data analysis and visualization.

Both team members will contribute to the development and evaluation of the project.
## Requirements

- Python 3.10.11
- Pygame 2.6.1

## Installation

1. Create a virtual environment:

   ```bash
   python -m venv .venv
   ```

2. Activate the virtual environment (Windows PowerShell):

   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

3. Install the required dependencies:

   ```bash
   python -m pip install -r requirements.txt
   ```
   ## Visual Stimuli

The experiment uses three nature-based animated scenes:

- Autumn: Falling leaves in an autumn landscape.
- Rainfall: Rain falling in a forest landscape.
- Spring: Cherry blossom petals falling in a spring garden.

The background images were generated using ChatGPT, while the animations were implemented in Python using Pygame with AI-assisted programming.

Each scene includes three motion speed conditions:

- Slow (0.5x)
- Moderate (1.0x)
- Fast (2.0x)

The background and visual properties are intended to remain consistent across speed conditions within each scene.

## Current Testing Controls

- A: Autumn scene
- R: Rainfall scene
- S: Spring scene
- 1: Slow
- 2: Moderate
- 3: Fast
- Escape: Exit

## Participant Interface

The participant-facing interface has been implemented using Python and Pygame.

- Automatic fullscreen mode.
- Anonymous numeric participant IDs ranging from 01 to 99.
- Input validation to prevent invalid participant IDs.
- A welcome screen and an instructions screen.
- A minimalist interface with a neutral dark gray background.
- Escape key support to exit the program.

The welcome screen and instructions screen have been successfully tested.

The animation presentation currently operates in a temporary manual testing mode. Automated trial presentation and rating screens will be implemented in the next development stage.