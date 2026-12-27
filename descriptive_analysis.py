
from pathlib import Path
import pandas as pd

# File paths
DATA_DIR = Path("data/simulated/raw")
OUTPUT_DIR = Path("data/simulated/analysis")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Expected columns
EXPECTED_COLUMNS = [
    "participant_id",
    "speed_condition",
    "speed_multiplier",
    "trial_number",
    "scene_type",
    "aesthetic_rating",
    "calmness_rating"
]

# Read all participant CSV files
csv_files = sorted(DATA_DIR.glob("*.csv"))

if not csv_files:
    raise FileNotFoundError("No CSV files found in data/simulated/raw/")

dataframes = []

for file in csv_files:
    df = pd.read_csv(file, dtype={"participant_id": str})

    if list(df.columns) != EXPECTED_COLUMNS:
        raise ValueError(f"Unexpected columns in {file.name}")

    dataframes.append(df)

data = pd.concat(dataframes, ignore_index=True)

# Variables to describe
outcomes = ["aesthetic_rating", "calmness_rating"]

# Helper function for descriptive statistics

def descriptive_stats(df, group_columns):
    results = []

    for outcome in outcomes:

        if group_columns:
            summary = (
                df.groupby(group_columns)[outcome]
                .agg(
                    n="count",
                    mean="mean",
                    sd="std",
                    minimum="min",
                    maximum="max"
                )
                .reset_index()
            )
        else:
            summary = pd.DataFrame([{
                "n": df[outcome].count(),
                "mean": df[outcome].mean(),
                "sd": df[outcome].std(),
                "minimum": df[outcome].min(),
                "maximum": df[outcome].max()
            }])

        summary.insert(0, "outcome", outcome)
        results.append(summary)

    return pd.concat(results, ignore_index=True)



# 1. Overall descriptive statistics
overall = descriptive_stats(data, [])

# 2. Speed condition:
# First calculate each participant's average across the 3 scenes.
participant_means = (
    data.groupby(["participant_id", "speed_condition"])[outcomes]
    .mean()
    .reset_index()
)

by_speed = descriptive_stats(
    participant_means,
    ["speed_condition"]
)

# 3. Scene type
by_scene = descriptive_stats(
    data,
    ["scene_type"]
)

# 4. Speed condition × scene type
by_speed_scene = descriptive_stats(
    data,
    ["speed_condition", "scene_type"]
)

# Save results
overall.to_csv(OUTPUT_DIR / "overall_descriptives.csv", index=False)
by_speed.to_csv(OUTPUT_DIR / "descriptives_by_speed.csv", index=False)
by_scene.to_csv(OUTPUT_DIR / "descriptives_by_scene.csv", index=False)
by_speed_scene.to_csv(
    OUTPUT_DIR / "descriptives_by_speed_and_scene.csv",
    index=False
)

print("DESCRIPTIVE STATISTICS COMPLETED")
print("\nOverall:")
print(overall.round(2))

print("\nBy speed condition:")
print(by_speed.round(2))

print("\nBy scene type:")
print(by_scene.round(2))

print("\nBy speed condition and scene:")
print(by_speed_scene.round(2))

print("\nResults saved to:", OUTPUT_DIR)
