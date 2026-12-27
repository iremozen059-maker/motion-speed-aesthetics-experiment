
import pandas as pd
import pingouin as pg
import scipy.stats as stats
import matplotlib.pyplot as plt

from pathlib import Path


# --------------------------------------------------
# 1. DIRECTORIES AND DATA
# --------------------------------------------------

DATA_DIR = Path("data/simulated/raw")
OUTPUT_DIR = Path("data/simulated/analysis")
ASSUMPTION_DIR = OUTPUT_DIR / "assumption_checks"
FIGURE_DIR = ASSUMPTION_DIR / "figures"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
ASSUMPTION_DIR.mkdir(parents=True, exist_ok=True)
FIGURE_DIR.mkdir(parents=True, exist_ok=True)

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

data["speed_condition"] = pd.Categorical(
    data["speed_condition"],
    categories=speed_order,
    ordered=True
)

data["scene_type"] = pd.Categorical(
    data["scene_type"],
    categories=scene_order,
    ordered=True
)

outcomes = ["aesthetic_rating", "calmness_rating"]

print("Data loaded successfully.")
print("Participants:", data["participant_id"].nunique())
print("Observations:", len(data))


# --------------------------------------------------
# 2. NORMALITY CHECKS
# --------------------------------------------------

normality_results = []

print("\n========== NORMALITY CHECKS ==========")

for outcome in outcomes:

    for speed in speed_order:
        for scene in scene_order:

            subset = data[
                (data["speed_condition"] == speed) &
                (data["scene_type"] == scene)
            ][outcome].dropna()

            if len(subset) < 3:
                continue

            statistic, p_value = stats.shapiro(subset)

            normality_results.append({
                "outcome": outcome,
                "speed_condition": speed,
                "scene_type": scene,
                "n": len(subset),
                "W": statistic,
                "p_value": p_value
            })

            print(
                f"{outcome} | {speed} | {scene}: "
                f"W = {statistic:.3f}, p = {p_value:.3f}"
            )

normality_df = pd.DataFrame(normality_results)

normality_df.to_csv(
    ASSUMPTION_DIR / "normality_checks.csv",
    index=False
)


# --------------------------------------------------
# 3. HOMOGENEITY OF VARIANCE (LEVENE'S TEST)
# --------------------------------------------------

levene_results = []

print("\n========== HOMOGENEITY CHECKS ==========")

for outcome in outcomes:

    for scene in scene_order:

        groups = []

        for speed in speed_order:

            values = data[
                (data["speed_condition"] == speed) &
                (data["scene_type"] == scene)
            ][outcome].dropna()

            groups.append(values)

        statistic, p_value = stats.levene(
            *groups,
            center="median"
        )

        levene_results.append({
            "outcome": outcome,
            "scene_type": scene,
            "W": statistic,
            "p_value": p_value
        })

        print(
            f"{outcome} | {scene}: "
            f"Levene W = {statistic:.3f}, p = {p_value:.3f}"
        )

levene_df = pd.DataFrame(levene_results)

levene_df.to_csv(
    ASSUMPTION_DIR / "homogeneity_checks.csv",
    index=False
)


# --------------------------------------------------
# 4. SPHERICITY (MAUCHLY'S TEST)
# --------------------------------------------------

sphericity_results = []

print("\n========== SPHERICITY CHECKS ==========")

for outcome in outcomes:

    wide_data = data.pivot(
        index="participant_id",
        columns="scene_type",
        values=outcome
    ).reindex(columns=scene_order)

    wide_data = wide_data.dropna()

    try:

        result = pg.sphericity(wide_data)
        epsilon = pg.epsilon(wide_data, correction="gg")

        sphericity_results.append({
            "outcome": outcome,
            "W": result.W,
            "chi_square": result.chi2,
            "df": result.dof,
            "p_value": result.pval,
            "sphericity_met": result.spher,
            "greenhouse_geisser_epsilon": epsilon
        })

        print(
            f"{outcome}: "
            f"W = {result.W:.3f}, "
            f"p = {result.pval:.3f}, "
            f"GG epsilon = {epsilon:.3f}"
        )

    except Exception as error:

        print(f"Sphericity check failed for {outcome}: {error}")

sphericity_df = pd.DataFrame(sphericity_results)

sphericity_df.to_csv(
    ASSUMPTION_DIR / "sphericity_checks.csv",
    index=False
)


# --------------------------------------------------
# 5. OUTLIER SCREENING (IQR METHOD)
# --------------------------------------------------

outlier_results = []

print("\n========== OUTLIER SCREENING ==========")

for outcome in outcomes:

    for speed in speed_order:
        for scene in scene_order:

            subset = data[
                (data["speed_condition"] == speed) &
                (data["scene_type"] == scene)
            ]

            values = subset[outcome].dropna()

            if len(values) == 0:
                continue

            q1 = values.quantile(0.25)
            q3 = values.quantile(0.75)
            iqr = q3 - q1

            lower_bound = q1 - 1.5 * iqr
            upper_bound = q3 + 1.5 * iqr

            flagged = subset[
                (subset[outcome] < lower_bound) |
                (subset[outcome] > upper_bound)
            ]

            for _, row in flagged.iterrows():

                outlier_results.append({
                    "outcome": outcome,
                    "participant_id": row["participant_id"],
                    "speed_condition": speed,
                    "scene_type": scene,
                    "value": row[outcome],
                    "lower_bound": lower_bound,
                    "upper_bound": upper_bound
                })

            print(
                f"{outcome} | {speed} | {scene}: "
                f"{len(flagged)} potential outliers"
            )

outlier_df = pd.DataFrame(
    outlier_results,
    columns=[
        "outcome",
        "participant_id",
        "speed_condition",
        "scene_type",
        "value",
        "lower_bound",
        "upper_bound"
    ]
)

outlier_df.to_csv(
    ASSUMPTION_DIR / "outlier_screening.csv",
    index=False
)


# --------------------------------------------------
# 6. Q-Q PLOTS
# --------------------------------------------------

print("\n========== GENERATING Q-Q PLOTS ==========")

for outcome in outcomes:

    fig, axes = plt.subplots(
        3, 3,
        figsize=(12, 10)
    )

    for i, speed in enumerate(speed_order):
        for j, scene in enumerate(scene_order):

            ax = axes[i, j]

            values = data[
                (data["speed_condition"] == speed) &
                (data["scene_type"] == scene)
            ][outcome].dropna()

            stats.probplot(
                values,
                dist="norm",
                plot=ax
            )

            ax.set_title(f"{speed} - {scene}")
            ax.set_xlabel("Theoretical quantiles")
            ax.set_ylabel("Observed quantiles")

    fig.suptitle(
        f"Q-Q Plots: {outcome}",
        fontsize=14
    )

    plt.tight_layout()

    fig.savefig(
        FIGURE_DIR / f"qq_plots_{outcome}.png",
        dpi=300
    )

    plt.close(fig)


# --------------------------------------------------
# 7. MIXED ANOVA
# --------------------------------------------------

print("\n========== MIXED ANOVA ==========")

for outcome in outcomes:

    print(f"\nMIXED ANOVA: {outcome}")

    result = pg.mixed_anova(
        data=data,
        dv=outcome,
        within="scene_type",
        between="speed_condition",
        subject="participant_id"
    )

    print(result)

    output_file = OUTPUT_DIR / f"mixed_anova_{outcome}.csv"

    result.to_csv(
        output_file,
        index=False
    )


# --------------------------------------------------
# 8. COMPLETION
# --------------------------------------------------

print("\n====================================")
print("ASSUMPTION CHECKS AND MIXED ANOVA COMPLETED")
print("Assumption results saved to:", ASSUMPTION_DIR)
print("ANOVA results saved to:", OUTPUT_DIR)
print("====================================")
