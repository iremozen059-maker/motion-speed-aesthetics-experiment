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
   ## How to Run the Experiment

After installing the required dependencies, run the following command from the project root directory:

```bash
python experiment/main.py
```

The experiment will launch in fullscreen mode.

## How to Run the Data Analysis

Run the following scripts in order from the project root directory:

```bash
python simulate_data.py
python validate_data.py
python descriptive_analysis.py
python inferential_analysis.py
python plot_results.py
```

The generated data are entirely synthetic and are used to demonstrate the statistical analysis workflow. Statistical tables and figures are saved in `data/simulated/analysis/`.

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

## Experiment Procedure

The experiment automatically launches in fullscreen mode. Participants enter an anonymous numeric ID between 01 and 99 and read the instructions before starting.

Each participant is assigned to one of three motion speed conditions and views all three nature scenes in a randomized order. After the first and second trials, a transition screen allows participants to continue when they feel ready. Participants can press SPACE or click the Continue button to proceed to the next trial. After the third trial, the data is saved and the thank-you screen is displayed.

Each trial consists of:

1. Fixation cross (500 ms).
2. Nature animation (6 seconds).
3. Aesthetic judgment rating (1–7).
4. Perceived calmness rating (1–7).

After completing all three trials, participants see a thank-you screen.

## Participant Controls

- Enter or Continue: Confirm participant ID.
- Space: Start the experiment or proceed to the next trial.
- Continue button: Proceed to the next trial when ready.
- Number keys 1–7 or mouse clicks: Submit ratings.
- Escape: Exit the experiment.

## Data Collection

Participant responses are saved as individual CSV files in the `data/raw/` folder after completing all three trials.

Each file contains the participant ID, assigned speed condition, speed multiplier, trial number, scene type, aesthetic rating, and calmness rating.

Incomplete sessions are not saved as completed datasets. Raw participant data is excluded from GitHub.

## Implementation Status

The automated experimental procedure has been implemented and manually tested. The existing nature animations and their three motion speed conditions have been preserved.

## Data Validation and Cleaning

The synthetic dataset was generated with predefined data quality constraints to ensure structural consistency and compatibility with the planned statistical analysis pipeline.

Specifically:

All 99 participants have complete records with exactly three observations each.

Each participant is assigned to one speed condition and experiences all three scene types exactly once.

All rating responses are valid integer values within the 1–7 Likert scale.

No missing values, duplicate participant records, or invalid condition assignments were intentionally introduced.

The dataset was subjected to automated validation checks after generation, and all checks were passed.

Since the dataset was generated as clean synthetic data, no separate data cleaning procedure was necessary at this stage. The original simulated CSV files were preserved without modification.

## Descriptive Statistics

Descriptive statistics were calculated for aesthetic appreciation and calmness ratings, including means, standard deviations, minimums, and maximums. Summaries were generated overall, by speed condition, by scene type, and by speed condition and scene type.

## Inferential Statistics

Two-way mixed ANOVAs were conducted separately for aesthetic appreciation and calmness ratings. Speed condition was treated as a between-subjects factor, while scene type was treated as a within-subjects factor.

### Assumption Checks

Before interpreting the Mixed ANOVA results, assumption checks were conducted for both dependent variables (aesthetic appreciation and calmness).

The following procedures were implemented:

- **Normality:** Shapiro-Wilk tests were conducted for each speed condition and scene combination. Q-Q plots were also generated for visual inspection.
- **Homogeneity of variance:** Levene's tests were conducted across speed conditions separately for each scene.
- **Sphericity:** Mauchly's test was used to assess the sphericity assumption for the within-subject factor (scene type). Greenhouse-Geisser epsilon values were also calculated.
- **Outlier screening:** Potential outliers were identified using the IQR method. No observations were automatically removed; the original dataset was preserved.

All assumption-check results and Q-Q plots are automatically exported to `data/simulated/analysis/assumption_checks/`.

### Statistical Analysis

Mixed ANOVA was conducted separately for aesthetic appreciation and calmness, with speed condition as the between-subjects factor and scene type as the within-subjects factor.

### Post-hoc Comparisons

Post-hoc comparisons were conducted to examine pairwise differences between experimental conditions.

- **Speed condition:** Tukey's HSD test was used to compare slow, moderate, and fast conditions using participant-level mean scores.
- **Scene type:** Pairwise repeated-measures comparisons were conducted using paired tests with Bonferroni correction.

Post-hoc results were exported automatically to `data/simulated/analysis/posthoc/`.

These analyses were conducted separately for aesthetic appreciation and calmness.

## Data Visualization

Four figures were generated to visualize the descriptive results of the simulated dataset:

- **Aesthetic Appreciation by Speed Condition:** Displays mean aesthetic appreciation ratings across slow, moderate, and fast motion conditions.
- **Calmness by Speed Condition:** Displays mean calmness ratings across the three speed conditions.
- **Aesthetic Appreciation Interaction Plot:** Illustrates aesthetic appreciation ratings across scene types for each speed condition.
- **Calmness Interaction Plot:** Illustrates calmness ratings across scene types for each speed condition.

Bar charts display participant-level mean ratings, while interaction plots illustrate the relationship between speed condition and scene type. Error bars represent the standard error of the mean (SEM).

All figures were generated using Python and saved in `data/simulated/analysis/figures/` at 300 DPI.

### Randomization and Counterbalancing

Both randomization and counterbalancing procedures were incorporated into the experimental design to reduce potential sources of systematic bias.

**Speed Condition Assignment (Between-Subjects):**

Participants were assigned to one of three motion-speed conditions: slow (0.5), moderate (1.0), or fast (2.0). A balanced assignment procedure was used to ensure an equal number of participants in each condition. In the simulated dataset, 99 participants were equally distributed across the three conditions, with 33 participants per group.

**Scene Order (Within-Subjects):**

Each participant experienced all three scene types: autumn, rainfall, and spring. The presentation order was randomized across participants. Since three scenes allow six possible presentation orders, these six sequences were distributed as evenly as possible across participants.

In the simulated dataset, each sequence appeared 16 or 17 times overall and 5 or 6 times within each speed condition.

This approach combines randomization with counterbalancing to reduce potential order effects and prevent a single scene sequence from systematically influencing the results.

**Note:** The reported distributions describe the simulated dataset used to test the analysis pipeline. They should not be presented as actual participant distributions until real experimental data have been collected.

## Analysis Outputs

All statistical tables and figures are automatically exported to:

data/simulated/analysis/

The figures are saved in PNG format in the figures/ subdirectory.

Note: The simulated dataset is intended for testing and demonstrating the analysis workflow. It does not represent actual participant findings.