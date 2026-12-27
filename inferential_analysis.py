
import pandas as pd
from pathlib import Path
import pingouin as pg

# Define project paths
DATA_DIR = Path("data/simulated/raw")
OUTPUT_DIR = Path("data/simulated/analysis")

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Load all participant CSV files
csv_files = sorted(DATA_DIR.glob("*.csv"))

dataframes = [
    pd.read_csv(file, dtype={"participant_id": str})
    for file in csv_files
]

data = pd.concat(dataframes, ignore_index=True)

# Convert variables to categorical format
data["participant_id"] = data["participant_id"].astype(str)
data["speed_condition"] = pd.Categorical(
    data["speed_condition"],
    categories=["slow", "moderate", "fast"],
    ordered=True
)
data["scene_type"] = pd.Categorical(
    data["scene_type"],
    categories=["autumn", "rainfall", "spring"]
)

outcomes = ["aesthetic_rating", "calmness_rating"]

# Run Two-Way Mixed ANOVA for each dependent variable
for outcome in outcomes:

    print(f"\n{'=' * 60}")
    print(f"MIXED ANOVA: {outcome}")
    print(f"{'=' * 60}")

    result = pg.mixed_anova(
        data=data,
        dv=outcome,
        within="scene_type",
        between="speed_condition",
        subject="participant_id"
    )

    print(result)

    # Save results
    output_file = OUTPUT_DIR / f"mixed_anova_{outcome}.csv"
    result.to_csv(output_file, index=False)

print("\nINFERENTIAL STATISTICS COMPLETED")
print(f"Results saved to: {OUTPUT_DIR}")
