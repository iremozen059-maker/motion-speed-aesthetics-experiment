
import pandas as pd
import pingouin as pg

from pathlib import Path
from itertools import combinations
from statsmodels.stats.multicomp import pairwise_tukeyhsd
from statsmodels.stats.multitest import multipletests


# --------------------------------------------------
# 1. DIRECTORIES AND DATA
# --------------------------------------------------

DATA_DIR = Path("data/simulated/raw")
OUTPUT_DIR = Path("data/simulated/analysis")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

files = sorted(DATA_DIR.glob("*.csv"))

if not files:
    raise FileNotFoundError(f"No CSV files found in {DATA_DIR}")

data = pd.concat(
    [pd.read_csv(file) for file in files],
    ignore_index=True
)

data["participant_id"] = data["participant_id"].astype(str)

speed_order = ["slow", "moderate", "fast"]
scene_order = ["autumn", "rainfall", "spring"]

outcomes = ["aesthetic_rating", "calmness_rating"]

results_dir = OUTPUT_DIR / "posthoc"
results_dir.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. POST-HOC COMPARISONS: SPEED CONDITION
# --------------------------------------------------

print("\n========== SPEED CONDITION COMPARISONS ==========")

for outcome in outcomes:

    print(f"\nOutcome: {outcome}")

    participant_means = (
        data.groupby(
            ["participant_id", "speed_condition"],
            observed=True
        )[outcome]
        .mean()
        .reset_index()
    )

    tukey = pairwise_tukeyhsd(
        endog=participant_means[outcome],
        groups=participant_means["speed_condition"],
        alpha=0.05
    )

    print(tukey)

    tukey_table = pd.DataFrame(
        data=tukey._results_table.data[1:],
        columns=tukey._results_table.data[0]
    )

    tukey_table.to_csv(
        results_dir / f"posthoc_speed_{outcome}.csv",
        index=False
    )


# --------------------------------------------------
# 3. POST-HOC COMPARISONS: SCENE TYPE
# --------------------------------------------------

print("\n========== SCENE TYPE COMPARISONS ==========")

for outcome in outcomes:

    print(f"\nOutcome: {outcome}")

    pairwise = pg.pairwise_tests(
        data=data,
        dv=outcome,
        within="scene_type",
        subject="participant_id",
        padjust="bonf",
        effsize="cohen",
        marginal=True
    )

    print(pairwise)

    pairwise.to_csv(
        results_dir / f"posthoc_scene_{outcome}.csv",
        index=False
    )


# --------------------------------------------------
# 4. COMPLETION
# --------------------------------------------------

print("\n====================================")
print("POST-HOC ANALYSES COMPLETED")
print("Results saved to:", results_dir)
print("====================================")
