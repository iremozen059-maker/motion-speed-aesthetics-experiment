
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Define project paths
DATA_DIR = Path("data/simulated/raw")
OUTPUT_DIR = Path("data/simulated/analysis")
FIGURE_DIR = OUTPUT_DIR / "figures"

FIGURE_DIR.mkdir(parents=True, exist_ok=True)

# Load all participant data
csv_files = sorted(DATA_DIR.glob("*.csv"))

dataframes = [
    pd.read_csv(file, dtype={"participant_id": str})
    for file in csv_files
]

data = pd.concat(dataframes, ignore_index=True)

# Define experimental condition order
speed_order = ["slow", "moderate", "fast"]
scene_order = ["autumn", "rainfall", "spring"]

outcomes = {
    "aesthetic_rating": "Aesthetic Appreciation",
    "calmness_rating": "Calmness"
}

# --------------------------------------------------
# 1. Bar charts: Mean ratings by speed condition
# --------------------------------------------------

for outcome, title in outcomes.items():

    # Calculate participant-level means
    participant_means = (
        data.groupby(["participant_id", "speed_condition"],
                     observed=True)[outcome]
        .mean()
        .reset_index()
    )

    summary = (
        participant_means.groupby("speed_condition", observed=True)[outcome]
        .agg(["mean", "sem"])
        .reindex(speed_order)
    )

    plt.figure(figsize=(8, 5))

    plt.bar(
        summary.index,
        summary["mean"],
        yerr=summary["sem"],
        capsize=5
    )

    plt.xlabel("Speed Condition")
    plt.ylabel(f"Mean {title} Rating")
    plt.title(f"{title} by Speed Condition")
    plt.ylim(0, 7)
    plt.tight_layout()

    filename = f"{outcome.replace('_rating', '')}_by_speed.png"

    plt.savefig(FIGURE_DIR / filename, dpi=300)
    plt.close()


# --------------------------------------------------
# 2. Interaction plots: Speed Condition × Scene Type
# --------------------------------------------------

for outcome, title in outcomes.items():

    summary = (
        data.groupby(
            ["speed_condition", "scene_type"],
            observed=True
        )[outcome]
        .mean()
        .reset_index()
    )

    plt.figure(figsize=(8, 5))

    for speed in speed_order:

        speed_data = (
            summary[summary["speed_condition"] == speed]
            .set_index("scene_type")
            .reindex(scene_order)
        )

        plt.plot(
            scene_order,
            speed_data[outcome],
            marker="o",
            label=speed.capitalize()
        )

    plt.xlabel("Scene Type")
    plt.ylabel(f"Mean {title} Rating")
    plt.title(f"{title}: Speed Condition × Scene Type")
    plt.ylim(0, 7)
    plt.legend(title="Speed Condition")
    plt.tight_layout()

    filename = f"{outcome.replace('_rating', '')}_interaction.png"

    plt.savefig(FIGURE_DIR / filename, dpi=300)
    plt.close()


print("FIGURES GENERATED SUCCESSFULLY")
print(f"Figures saved to: {FIGURE_DIR}")

for figure in FIGURE_DIR.glob("*.png"):
    print(figure.name)
