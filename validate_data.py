
from pathlib import Path
import csv
from collections import Counter, defaultdict

folder = Path("data/simulated/raw")
files = sorted(folder.glob("*.csv"))

expected_columns = [
    "participant_id",
    "speed_condition",
    "speed_multiplier",
    "trial_number",
    "scene_type",
    "aesthetic_rating",
    "calmness_rating"
]

conditions = {"slow": 33, "moderate": 33, "fast": 33}
multipliers = {"slow": "0.5", "moderate": "1.0", "fast": "2.0"}
scenes = {"autumn", "rainfall", "spring"}

participants = defaultdict(list)
all_rows = []
errors = []

print("CSV files:", len(files))

for file in files:
    with file.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)

        if reader.fieldnames != expected_columns:
            errors.append(f"Incorrect columns: {file.name}")

        rows = list(reader)

        for row in rows:
            all_rows.append(row)
            participants[row["participant_id"]].append(row)

print("Total observations:", len(all_rows))
print("Unique participants:", len(participants))

condition_counts = Counter()
order_counts = Counter()
condition_orders = defaultdict(Counter)

for pid, rows in participants.items():
    if len(rows) != 3:
        errors.append(f"{pid}: not exactly 3 trials")

    condition = rows[0]["speed_condition"]
    condition_counts[condition] += 1

    if any(r["speed_condition"] != condition for r in rows):
        errors.append(f"{pid}: inconsistent speed condition")

    if condition not in multipliers:
        errors.append(f"{pid}: invalid speed condition")
    elif any(r["speed_multiplier"] != multipliers[condition] for r in rows):
        errors.append(f"{pid}: incorrect speed multiplier")

    scene_order = tuple(r["scene_type"] for r in sorted(rows, key=lambda x: int(x["trial_number"])))

    if set(scene_order) != scenes or len(set(scene_order)) != 3:
        errors.append(f"{pid}: incorrect scene assignment")

    order_counts[scene_order] += 1
    condition_orders[condition][scene_order] += 1

    for r in rows:
        for column in ["aesthetic_rating", "calmness_rating"]:
            try:
                value = int(r[column])
                if not 1 <= value <= 7 or str(value) != r[column]:
                    errors.append(f"{pid}: invalid {column}")
            except (ValueError, TypeError):
                errors.append(f"{pid}: non-integer {column}")

print("\nSpeed distribution:", dict(condition_counts))
print("Scene order distribution:", dict(order_counts))

for condition, counts in condition_orders.items():
    print(condition, dict(counts))

if len(files) != 99:
    errors.append("Expected 99 CSV files")

if len(participants) != 99:
    errors.append("Expected 99 unique participants")

if len(all_rows) != 297:
    errors.append("Expected 297 observations")

if condition_counts != Counter(conditions):
    errors.append("Incorrect speed distribution")

if any(count not in (16, 17) for count in order_counts.values()) or len(order_counts) != 6:
    errors.append("Incorrect global scene order balance")

for condition, counts in condition_orders.items():
    if len(counts) != 6 or any(n not in (5, 6) for n in counts.values()):
        errors.append(f"{condition}: incorrect scene order balance")

print("\nVALIDATION ERRORS:", errors)
print("RESULT:", "PASS" if not errors else "CHECK REQUIRED")
