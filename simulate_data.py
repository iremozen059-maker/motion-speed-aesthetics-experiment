"""Generate a reproducible synthetic dataset for testing the cleaning and analysis pipeline.

All generated observations are 100% hypothetical and synthetic. This script mirrors
the experimental design and CSV schema defined in `experiment/main.py` without
modifying any experiment application files or touching `data/raw/`.
"""

from __future__ import annotations

from collections import Counter
import csv
from datetime import datetime, timedelta
from itertools import permutations
import math
from pathlib import Path
import random

# --- Constants mirrored from experiment/main.py ---
ASSIGNMENT_SEED = 42
SIMULATION_SEED = 20261227

SPEED_CONDITIONS = ("slow", "moderate", "fast")
SPEED_MULTIPLIERS: dict[str, float] = {
    "slow": 0.5,
    "moderate": 1.0,
    "fast": 2.0,
}

SCENES = ("autumn", "rainfall", "spring")

CSV_COLUMNS = [
    "participant_id",
    "speed_condition",
    "speed_multiplier",
    "trial_number",
    "scene_type",
    "aesthetic_rating",
    "calmness_rating",
]

PROJECT_ROOT = Path(__file__).resolve().parent
SIMULATED_DIR = PROJECT_ROOT / "data" / "simulated"
SIMULATED_RAW_DIR = SIMULATED_DIR / "raw"
REAL_RAW_DIR = PROJECT_ROOT / "data" / "raw"

# Deterministic synthetic base timestamp so filenames are realistic and reproducible
SYNTHETIC_START_TIME = datetime(2026, 12, 27, 9, 0, 0)

# --- Latent Continuous Model Parameters (Hypothetical, Illustrative Only) ---
PARTICIPANT_INTERCEPT_SD = 0.55
TRIAL_NOISE_SD = 0.85
DV_CORRELATION = 0.30

# Base target latent means per speed condition
CALMNESS_SPEED_MEANS: dict[str, float] = {
    "slow": 5.50,
    "moderate": 4.70,
    "fast": 3.20,
}
AESTHETIC_SPEED_MEANS: dict[str, float] = {
    "slow": 4.70,
    "moderate": 5.60,
    "fast": 3.90,
}

# Subtle zero-sum scene offsets
CALMNESS_SCENE_OFFSETS: dict[str, float] = {
    "autumn": -0.15,
    "rainfall": 0.10,
    "spring": 0.05,
}
AESTHETIC_SCENE_OFFSETS: dict[str, float] = {
    "autumn": 0.05,
    "rainfall": -0.15,
    "spring": 0.10,
}

# Mild zero-sum speed x scene interaction offsets
CALMNESS_INTERACTION_OFFSETS: dict[tuple[str, str], float] = {
    ("slow", "autumn"): -0.05,
    ("slow", "rainfall"): 0.10,
    ("slow", "spring"): -0.05,
    ("moderate", "autumn"): 0.00,
    ("moderate", "rainfall"): 0.05,
    ("moderate", "spring"): -0.05,
    ("fast", "autumn"): 0.05,
    ("fast", "rainfall"): -0.15,
    ("fast", "spring"): 0.10,
}

AESTHETIC_INTERACTION_OFFSETS: dict[tuple[str, str], float] = {
    ("slow", "autumn"): 0.10,
    ("slow", "rainfall"): -0.05,
    ("slow", "spring"): -0.05,
    ("moderate", "autumn"): -0.05,
    ("moderate", "rainfall"): 0.10,
    ("moderate", "spring"): -0.05,
    ("fast", "autumn"): -0.05,
    ("fast", "rainfall"): -0.05,
    ("fast", "spring"): 0.10,
}


def create_speed_assignment_table(seed: int = ASSIGNMENT_SEED) -> dict[str, str]:
    """Mirror `experiment/main.py`: assign IDs '01'..'99' evenly (33 per speed)."""
    conditions = ["slow"] * 33 + ["moderate"] * 33 + ["fast"] * 33
    rng = random.Random(seed)
    rng.shuffle(conditions)

    assignment: dict[str, str] = {}
    for index in range(1, 100):
        participant_id = f"{index:02d}"
        assignment[participant_id] = conditions[index - 1]
    return assignment


def assign_balanced_scene_orders(
    assignment_table: dict[str, str],
    rng: random.Random,
) -> dict[str, tuple[str, str, str]]:
    """Assign each of the 99 participants one of the 6 scene orders.

    Guarantees:
    - Within each speed condition (n=33): 3 orders occur 6 times and 3 orders occur 5 times.
    - Across all 99 participants: 3 orders occur 17 times and 3 orders occur 16 times.
    - Assignment is randomized under these exact balance constraints.
    """
    all_orders = list(permutations(SCENES))
    rng.shuffle(all_orders)

    speed_list = list(SPEED_CONDITIONS)
    rng.shuffle(speed_list)

    # 3x6 balanced count matrix: rows have three 6s and three 5s; columns sum to 17 or 16.
    count_matrix = [
        [6, 6, 5, 6, 5, 5],
        [6, 5, 6, 5, 6, 5],
        [5, 6, 6, 5, 5, 6],
    ]

    participants_by_speed: dict[str, list[str]] = {cond: [] for cond in SPEED_CONDITIONS}
    for pid in sorted(assignment_table):
        participants_by_speed[assignment_table[pid]].append(pid)

    participant_orders: dict[str, tuple[str, str, str]] = {}
    for row_idx, speed_cond in enumerate(speed_list):
        order_pool: list[tuple[str, str, str]] = []
        for col_idx, order in enumerate(all_orders):
            order_pool.extend([order] * count_matrix[row_idx][col_idx])

        rng.shuffle(order_pool)
        pids = list(participants_by_speed[speed_cond])
        rng.shuffle(pids)

        for pid, order in zip(pids, order_pool):
            participant_orders[pid] = order

    return participant_orders


def _draw_correlated_pair(
    rng: random.Random,
    sd: float,
    rho: float,
) -> tuple[float, float]:
    """Draw two zero-mean normal variates with standard deviation `sd` and correlation `rho`."""
    z1 = rng.gauss(0.0, 1.0)
    z2 = rng.gauss(0.0, 1.0)
    x1 = sd * z1
    x2 = sd * (rho * z1 + math.sqrt(1.0 - rho * rho) * z2)
    return x1, x2


def _discretize_likert(value: float) -> int:
    """Round a continuous latent value to an integer in [1, 7]."""
    return max(1, min(7, int(round(value))))


def generate_simulated_dataset(
    output_raw_dir: Path = SIMULATED_RAW_DIR,
    assignment_seed: int = ASSIGNMENT_SEED,
    simulation_seed: int = SIMULATION_SEED,
) -> list[Path]:
    """Generate 99 synthetic participant CSV files in `data/simulated/raw/`."""
    output_raw_dir.mkdir(parents=True, exist_ok=True)

    # Clear previously generated synthetic CSVs so re-runs stay cleanly at 99 files
    for existing_file in output_raw_dir.glob("sim_participant_*.csv"):
        existing_file.unlink()

    assignment_table = create_speed_assignment_table(seed=assignment_seed)
    rng = random.Random(simulation_seed)
    participant_orders = assign_balanced_scene_orders(assignment_table, rng)

    written_files: list[Path] = []

    for idx, participant_id in enumerate(sorted(assignment_table)):
        speed_condition = assignment_table[participant_id]
        speed_multiplier = SPEED_MULTIPLIERS[speed_condition]
        trial_order = participant_orders[participant_id]

        # Participant-level random intercepts induce positive within-subject correlation
        aes_intercept, calm_intercept = _draw_correlated_pair(
            rng, PARTICIPANT_INTERCEPT_SD, DV_CORRELATION
        )

        trial_rows: list[dict[str, object]] = []
        for trial_number, scene_type in enumerate(trial_order, start=1):
            aes_mean = (
                AESTHETIC_SPEED_MEANS[speed_condition]
                + AESTHETIC_SCENE_OFFSETS[scene_type]
                + AESTHETIC_INTERACTION_OFFSETS[(speed_condition, scene_type)]
            )
            calm_mean = (
                CALMNESS_SPEED_MEANS[speed_condition]
                + CALMNESS_SCENE_OFFSETS[scene_type]
                + CALMNESS_INTERACTION_OFFSETS[(speed_condition, scene_type)]
            )

            aes_noise, calm_noise = _draw_correlated_pair(
                rng, TRIAL_NOISE_SD, DV_CORRELATION
            )

            aesthetic_rating = _discretize_likert(aes_mean + aes_intercept + aes_noise)
            calmness_rating = _discretize_likert(calm_mean + calm_intercept + calm_noise)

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

        # Deterministic synthetic timestamp staggered by ~4-6 minutes per participant
        offset_seconds = idx * 300 + rng.randint(10, 90)
        sim_dt = SYNTHETIC_START_TIME + timedelta(seconds=offset_seconds)
        timestamp = sim_dt.strftime("%Y%m%d_%H%M%S")
        file_path = output_raw_dir / f"sim_participant_{participant_id}_{timestamp}.csv"

        with open(file_path, mode="w", newline="", encoding="utf-8") as csv_file:
            writer = csv.DictWriter(csv_file, fieldnames=CSV_COLUMNS)
            writer.writeheader()
            writer.writerows(trial_rows)

        written_files.append(file_path)

    return written_files


def validate_simulated_dataset(
    raw_dir: Path = SIMULATED_RAW_DIR,
    real_raw_dir: Path = REAL_RAW_DIR,
) -> dict[str, object]:
    """Run all structural and content validation checks on the generated CSV files."""
    if real_raw_dir.exists() and list(real_raw_dir.glob("*")):
        raise AssertionError(f"Unexpected files found in real data directory: {real_raw_dir}")

    csv_files = sorted(raw_dir.glob("*.csv"))
    assert len(csv_files) == 99, f"Expected 99 CSV files, found {len(csv_files)}"

    all_rows: list[dict[str, str]] = []
    rows_by_participant: dict[str, list[dict[str, str]]] = {}

    for csv_path in csv_files:
        assert csv_path.name.startswith("sim_participant_"), (
            f"Unexpected filename prefix: {csv_path.name}"
        )
        with open(csv_path, mode="r", newline="", encoding="utf-8") as handle:
            reader = csv.DictReader(handle)
            assert reader.fieldnames == CSV_COLUMNS, (
                f"Header mismatch in {csv_path.name}: {reader.fieldnames}"
            )
            file_rows = list(reader)
            assert len(file_rows) == 3, (
                f"Expected 3 rows in {csv_path.name}, found {len(file_rows)}"
            )
            pids_in_file = {row["participant_id"] for row in file_rows}
            assert len(pids_in_file) == 1, f"Multiple IDs in {csv_path.name}: {pids_in_file}"
            pid = next(iter(pids_in_file))
            assert pid not in rows_by_participant, f"Duplicate participant_id {pid}"
            rows_by_participant[pid] = file_rows
            all_rows.extend(file_rows)

    expected_pids = {f"{i:02d}" for i in range(1, 100)}
    assert set(rows_by_participant.keys()) == expected_pids, "Participant IDs do not match 01-99"
    assert len(all_rows) == 297, f"Expected 297 total observations, found {len(all_rows)}"

    speed_counts: Counter[str] = Counter()
    overall_order_counts: Counter[tuple[str, ...]] = Counter()
    order_counts_by_speed: dict[str, Counter[tuple[str, ...]]] = {
        cond: Counter() for cond in SPEED_CONDITIONS
    }

    for pid, p_rows in rows_by_participant.items():
        assert len(p_rows) == 3, f"Participant {pid} has {len(p_rows)} rows"
        p_rows_sorted = sorted(p_rows, key=lambda r: int(r["trial_number"]))
        assert [int(r["trial_number"]) for r in p_rows_sorted] == [1, 2, 3], (
            f"Participant {pid} trial_number sequence invalid"
        )

        speeds = {r["speed_condition"] for r in p_rows_sorted}
        assert len(speeds) == 1, f"Participant {pid} has multiple speed conditions: {speeds}"
        speed_cond = next(iter(speeds))
        assert speed_cond in SPEED_MULTIPLIERS, f"Invalid speed_condition: {speed_cond}"

        for row in p_rows_sorted:
            assert float(row["speed_multiplier"]) == SPEED_MULTIPLIERS[speed_cond], (
                f"Multiplier mismatch for {pid}: {row['speed_multiplier']} vs {speed_cond}"
            )
            for dv_col in ("aesthetic_rating", "calmness_rating"):
                raw_val = row[dv_col]
                assert raw_val.isdigit(), f"Non-integer rating {raw_val!r} in {pid}"
                val = int(raw_val)
                assert 1 <= val <= 7, f"Out-of-range rating {val} in {pid}"

        scene_order = tuple(r["scene_type"] for r in p_rows_sorted)
        assert set(scene_order) == set(SCENES) and len(scene_order) == 3, (
            f"Invalid scenes for participant {pid}: {scene_order}"
        )

        speed_counts[speed_cond] += 1
        overall_order_counts[scene_order] += 1
        order_counts_by_speed[speed_cond][scene_order] += 1

    for cond in SPEED_CONDITIONS:
        assert speed_counts[cond] == 33, f"Speed {cond} count is {speed_counts[cond]}, expected 33"
        cond_orders = order_counts_by_speed[cond]
        assert len(cond_orders) == 6, f"Speed {cond} missing scene orders: {cond_orders}"
        assert sorted(cond_orders.values()) == [5, 5, 5, 6, 6, 6], (
            f"Speed {cond} order counts not balanced [5,5,5,6,6,6]: {sorted(cond_orders.values())}"
        )

    assert len(overall_order_counts) == 6, "Not all 6 scene orders present overall"
    assert sorted(overall_order_counts.values()) == [16, 16, 16, 17, 17, 17], (
        f"Overall order counts not [16,16,16,17,17,17]: {sorted(overall_order_counts.values())}"
    )

    return {
        "n_files": len(csv_files),
        "n_participants": len(rows_by_participant),
        "n_observations": len(all_rows),
        "speed_counts": dict(speed_counts),
        "overall_order_counts": dict(overall_order_counts),
        "order_counts_by_speed": {k: dict(v) for k, v in order_counts_by_speed.items()},
    }


def main() -> None:
    written_files = generate_simulated_dataset()
    summary = validate_simulated_dataset()
    print(f"Generated {len(written_files)} synthetic CSV files in {SIMULATED_RAW_DIR}")
    print(f"Participants: {summary['n_participants']}, Observations: {summary['n_observations']}")
    print(f"Speed counts: {summary['speed_counts']}")
    print("All validation checks PASSED.")


if __name__ == "__main__":
    main()
