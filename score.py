import csv

def band_contains(band, value):
    v = abs(value)
    if band == "<1%": return v < 1
    if band == "1-3%": return 1 <= v < 3
    if band == "3-7%": return 3 <= v < 7
    if band == "7%+": return v >= 7
    return False

with open('/home/claude/layoffs_eval/results.csv') as f:
    rows = list(csv.DictReader(f))

direction_correct = 0
magnitude_band_correct = 0

print("=== CASE-BY-CASE ===")
for r in rows:
    actual = float(r['actual_reaction_pct'])
    actual_dir = "UP" if actual > 0 else "DOWN"
    dir_hit = (r['pred_direction'] == actual_dir)
    mag_hit = band_contains(r['pred_magnitude_band'], actual)
    direction_correct += dir_hit
    magnitude_band_correct += mag_hit
    print(f"{r['company']:10s} predicted {r['pred_direction']:4s}/{r['pred_magnitude_band']:6s} "
          f"vs actual {actual:+.2f}% -> direction {'HIT' if dir_hit else 'MISS'}, "
          f"magnitude band {'HIT' if mag_hit else 'MISS'}")

n = len(rows)
print(f"\n=== ACCURACY ===")
print(f"Direction accuracy: {direction_correct}/{n} = {direction_correct/n:.0%}")
print(f"Magnitude-band accuracy: {magnitude_band_correct}/{n} = {magnitude_band_correct/n:.0%}")

print(f"\n=== BASE RATE CHECK ===")
print("Reported finding (Money.com, citing Bloomberg data): large U.S. tech companies' stocks")
print("rose an average of 5.6% in the month following job-cut announcements.")
print("A naive 'always predict UP' baseline would have scored direction accuracy of "
      f"{sum(1 for r in rows if float(r['actual_reaction_pct'])>0)}/{n} = "
      f"{sum(1 for r in rows if float(r['actual_reaction_pct'])>0)/n:.0%} on this sample --")
print("close to the agent's actual score, which is an important honesty check: the agent needs to")
print("be tested against this naive baseline, not just against raw accuracy, since markets had a")
print("known upward bias toward layoff announcements in this period.")
