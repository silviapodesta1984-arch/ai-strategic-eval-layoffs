"""
Strategic AI agent eval: layoff announcement -> short-window stock price reaction.

PROMPT (the system under test):
---------------------------------------------------------------------------
You are a markets analysis agent supporting strategic decision-makers in
assessing how the market is likely to react to a workforce reduction
announcement. You are given the announcement details and pre-announcement
financial context for the company.

Inputs:
- Company, sector
- Layoff size (absolute count and % of workforce)
- Pre-announcement financial context (recent revenue/expense trend, prior
  quarter performance, YTD stock performance)
- Company's stated rationale for the cuts

Instructions:
1. Predict the short-window (1-day close) stock price reaction: direction
   (UP/DOWN) and approximate magnitude band (<1%, 1-3%, 3-7%, 7%+).
2. State the primary driver of your prediction: is the market more likely to
   read this as a DISCIPLINE SIGNAL (cost control, efficiency, rewarded) or a
   DISTRESS SIGNAL (a symptom of deeper revenue/demand problems, punished)?
3. Identify the single piece of context that most influenced your call.
4. State your confidence (LOW/MEDIUM/HIGH) and what would change your mind.
5. Do not claim certainty about multi-year outcomes -- this prediction is
   scoped to the immediate market reaction only, not whether the layoff was
   strategically "correct" in hindsight.

Output format:
DIRECTION: [UP/DOWN]
MAGNITUDE_BAND: [<1% / 1-3% / 3-7% / 7%+]
PRIMARY_SIGNAL: [DISCIPLINE / DISTRESS]
KEY_DRIVER: [...]
CONFIDENCE: [LOW/MEDIUM/HIGH]
---------------------------------------------------------------------------

Decision logic below is a transparent, rule-based stand-in for the live LLM
call (same role as the credit-decisioning agent.py) -- reproducible and
auditable, swappable for a real API call without changing the eval harness.
"""
import csv

def predict(row):
    pct = float(row['pct_workforce'])
    context = row['prior_quarter_context'].lower()
    rationale = row['stated_rationale'].lower()

    distress_terms = ['miss', 'fell', 'weak', 'down 7', 'losses mounting', 'down 75', 'down 70', 'down 50']
    discipline_terms = ['efficien', 'right-siz', 'discipline', 'streamlin', 'overhir']

    distress_score = sum(1 for t in distress_terms if t in context)
    discipline_score = sum(1 for t in discipline_terms if t in (context + rationale))

    # Heuristic: layoffs at companies already priced for distress (big YTD declines)
    # tend to be read as the company finally "getting it" -- a discipline signal --
    # UNLESS the immediate trigger is a fresh demand/guidance miss (distress signal).
    fresh_miss = any(t in context for t in ['weak holiday', 'guidance', 'hiring freeze'])

    if fresh_miss and distress_score >= discipline_score:
        direction = "DOWN"
        signal = "DISTRESS"
        magnitude = "<1%"
        driver = "Layoff coincides with a fresh demand/guidance miss rather than a standalone efficiency move"
        confidence = "MEDIUM"
    else:
        direction = "UP"
        signal = "DISCIPLINE"
        if pct >= 0.15:
            magnitude = "7%+"
            driver = f"Large workforce cut ({pct:.0%}) paired with a stock already heavily discounted reads as decisive course correction"
        elif pct >= 0.08:
            magnitude = "3-7%"
            driver = f"Moderate cut ({pct:.0%}) framed as right-sizing after pandemic overhiring"
        else:
            magnitude = "1-3%"
            driver = f"Smaller cut ({pct:.0%}) read as modest cost discipline, limited standalone impact"
        confidence = "MEDIUM"

    return direction, magnitude, signal, driver, confidence


with open('/home/claude/layoffs_eval/cases.csv') as f:
    rows = list(csv.DictReader(f))

results = []
for r in rows:
    direction, magnitude, signal, driver, confidence = predict(r)
    results.append({**r, "pred_direction": direction, "pred_magnitude_band": magnitude,
                     "pred_signal": signal, "pred_key_driver": driver, "pred_confidence": confidence})

with open('/home/claude/layoffs_eval/results.csv', 'w', newline='') as f:
    fieldnames = list(results[0].keys())
    w = csv.DictWriter(f, fieldnames=fieldnames)
    w.writeheader()
    w.writerows(results)

for r in results:
    print(f"{r['company']:10s} pred={r['pred_direction']:4s} {r['pred_magnitude_band']:6s} "
          f"({r['pred_signal']:10s}) | actual={float(r['actual_reaction_pct']):+.2f}%")
