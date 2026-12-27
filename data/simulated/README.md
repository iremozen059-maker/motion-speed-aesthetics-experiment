# Simulated Participant Data (Synthetic Test Dataset)

> **WARNING: SYNTHETIC DATA ONLY**
> All observations in this directory are **100% hypothetical and computer-generated** by [`simulate_data.py`](../../simulate_data.py).
> They do **not** represent real human participants, must **never** be mixed into `data/raw/`, and must **never** be presented or reported as real empirical findings.

---

## Purpose

This dataset exists solely to demonstrate, develop, and test the project's data-cleaning and statistical-analysis pipeline for the 3 × 3 mixed factorial experimental design.

---

## Experimental Design & Sample Structure

- **Design:** 3 × 3 mixed factorial design
  - **Between-subjects factor (`speed_condition`):** `slow` (`0.5`), `moderate` (`1.0`), `fast` (`2.0`)
  - **Within-subjects factor (`scene_type`):** `autumn`, `rainfall`, `spring`
  - **Dependent variables:** `aesthetic_rating` (integer `1`–`7`), `calmness_rating` (integer `1`–`7`)
- **Total sample size:** `N = 99` hypothetical participants (IDs `"01"`–`"99"`), assigned **33 participants per speed condition** using the exact `ASSIGNMENT_SEED = 42` assignment logic from [`experiment/main.py`](../../experiment/main.py).
- **Total observations:** `297` rows (`99` participants × `3` scenes; each participant sees each scene exactly once).
- **Scene order balancing:** All `6` permutations of `(autumn, rainfall, spring)` are balanced as evenly as possible:
  - Within each speed condition (`n = 33`): 3 orders appear 6 times and 3 orders appear 5 times.
  - Across all 99 participants: 3 orders appear 17 times and 3 orders appear 16 times.

---

## Reproducibility & Generation Method

- **Generator script:** [`simulate_data.py`](../../simulate_data.py)
- **Random seeds:**
  - `ASSIGNMENT_SEED = 42` (participant-to-speed assignment, matching `experiment/main.py`)
  - `SIMULATION_SEED = 20261227` (scene-order randomization, synthetic timestamps, and rating draws)
- **Latent continuous model:**
  1. Each participant receives correlated random intercepts for aesthetics and calmness (`SD = 0.55`, correlation `r = 0.30`) to induce realistic within-subject correlation across the three scenes.
  2. Each trial adds correlated Gaussian noise (`SD = 0.85`, correlation `r = 0.30`).
  3. Latent values are rounded to the nearest integer and clipped to `[1, 7]`.

### Target Latent Parameters (Illustrative Only)

- **Calmness (`calmness_rating`, illustrating H1):**
  - Speed base means: `slow = 5.50`, `moderate = 4.70`, `fast = 3.20`
  - Zero-sum scene offsets: `autumn = -0.15`, `rainfall = +0.10`, `spring = +0.05`
  - Mild zero-sum `speed × scene` offsets within `[-0.15, +0.10]`
- **Aesthetic appreciation (`aesthetic_rating`, illustrating H2):**
  - Speed base means: `slow = 4.70`, `moderate = 5.60`, `fast = 3.90`
  - Zero-sum scene offsets: `autumn = +0.05`, `rainfall = -0.15`, `spring = +0.10`
  - Mild zero-sum `speed × scene` offsets within `[-0.05, +0.10]`

---

## File Structure & CSV Schema

```text
data/
  simulated/
    README.md
    raw/
      sim_participant_01_<YYYYMMDD_HHMMSS>.csv
      ...
      sim_participant_99_<YYYYMMDD_HHMMSS>.csv
```

Every CSV preserves the exact seven `CSV_COLUMNS` defined in [`experiment/main.py`](../../experiment/main.py):

1. `participant_id` (`"01"`–`"99"`)
2. `speed_condition` (`"slow"`, `"moderate"`, `"fast"`)
3. `speed_multiplier` (`0.5`, `1.0`, `2.0`)
4. `trial_number` (`1`, `2`, `3`)
5. `scene_type` (`"autumn"`, `"rainfall"`, `"spring"`)
6. `aesthetic_rating` (integer `1`–`7`)
7. `calmness_rating` (integer `1`–`7`)
