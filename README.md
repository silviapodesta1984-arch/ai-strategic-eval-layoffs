# AI Agent Evaluation: Layoff Announcements → Stock Price Reaction

An evaluation experiment to test an AI agent's ability to predict market reactions to corporate layoff announcements.

## Objective
Test whether an AI agent can correctly predict the short-window market reaction to a workforce reduction announcement, and whether it correctly identifies *why* (discipline signal vs. distress signal). This is a deliberately narrow, tractable portion of the much harder research question: how corporate strategic decisions can affect stock prices - and ultimately value creation for stakeholders?.
## Why this task
A single day's price move around a specific announcement is attributable to that announcement with reasonable confidence — unlike a multi-year trace, which can be blurred by everything else that happens to the company and in the macro-economyin between.
## Data
We focues on seven real, publicly reported layoff events (2022–2023) with verified 1-day stock price reactions, sourced from CNBC, Forbes, CNN, Fortune, and Bloomberg.

| Company | Date | Workforce cut | Stated rationale | Actual 1-day reaction |
|---|---|---|---|---|
| Meta | 2022-11-09 | 13% (11,000) | Cost discipline / capital efficiency | **+5.0%** |
| Alphabet | 2023-01-20 | 6% (12,000) | Focus on priorities / efficiency | **+5.0%** |
| Amazon | 2022-11-16 | 3% (10,000) | Streamlined costs, weak holiday guidance | **−0.79%** |
| Salesforce | 2023-01-04 | 10% (8,000) | Right-sizing post-pandemic overhiring | **+3.5%** |
| Snap | 2022-08-31 | 20% (1,300) | Avoid ongoing losses, project cuts | **+15.0%** |
| IBM | 2023-01-25 | 1.5% (3,900) | Spinoff-related "stranded cost" rebalancing, not performance-driven | **−2.0%** |
| Accenture | 2023-03-23 | 2.5% (19,000) | Cost reduction amid weak consulting demand | **+3.9%** |

!*note*!
This is intentionally a small, hand-curated sample — not a scraped benchmark — because no existing public dataset pairs layoff announcements with clean announcement-window price reactions. It was built by combining a free layoff tracker dataset ([layoffs.fyi](https://layoffs.fyi), mirrored on GitHub) with manually verified news reporting per event.

## The agent
`agent.py` implements a transparent, rule-based decision agent which classifies each case as either  **discipline signal** (layoffs perceived by investors as efficiency narrative, and distress already priced into the stock) or a **distress signal** (cuts suggesting a struggling firm). The agent then predicts direction and a magnitude band.

**PROMPT**
```
You are a markets analysis agent supporting strategic decision-makers in
assessing how the market is likely to react to a workforce reduction
announcement. You are given the announcement details and pre-announcement
financial context for the company.

Instructions:
1. Predict the short-window (1-day close) stock price reaction: direction
   (UP/DOWN) and approximate magnitude band (<1%, 1-3%, 3-7%, 7%+).
2. State the primary driver of your prediction: is the market more likely to
   read this as a DISCIPLINE SIGNAL (cost control, rewarded) or a DISTRESS
   SIGNAL (a symptom of deeper revenue/demand problems, punished)?
3. Identify the single piece of context that most influenced your prediction.
4. State your confidence (LOW/MEDIUM/HIGH) and what would change your mind.
5. Do not claim certainty about multi-year outcomes -- this prediction is
   scoped to the immediate market reaction only.
```

## Results

| Company | Predicted | Actual | Direction | Magnitude band |
|---|---|---|---|---|
| Meta | UP / 3–7% | +5.0% | ✅ | ✅ |
| Alphabet | UP / 1–3% | +5.0% | ✅ | ❌ (band too narrow) |
| Amazon | DOWN / <1% | −0.79% | ✅ | ✅ |
| Salesforce | UP / 3–7% | +3.5% | ✅ | ✅ |
| Snap | UP / 7%+ | +15.0% | ✅ | ✅ |
| IBM | UP / 1–3% | **−2.0%** | ❌ | ✅ (band happened to still bracket it) |
| Accenture | UP / 1–3% | +3.9% | ✅ | ❌ (band too narrow) |

**Direction accuracy: 6/7 (86%). Magnitude-band accuracy: 5/7 (71%).**

## The finding that matters most: check against a baseline
A naive "always predict UP" baseline scores **5/7 = 71%** direction accuracy on this exact sample — large U.S. tech companies' stocks rose an average of 5.6% in the month following job-cut announcements during this period (per Bloomberg data). The agent still beats that baseline, but by a much thinner margin than a smaller 5-case version of this eval suggested (100% vs. 80% baseline → 86% vs. 71% baseline once two more cases were added). This is exactly what should happen with a larger, more honest sample: small samples flatter models, and the right response to a great early number is to add more cases, not stop.

**IBM is the case worth dwelling on.** It's the only genuine miss, and it's informative because it breaks the agent's heuristic. The logic classified IBM as a discipline signal (small, targeted, spinoff-related cut) and predicted UP — but shares fell 2% in after-hours trading. Contemporaneous reporting explains why: analysts said the market was dissatisfied that the cuts "only amounted to 1.5% of its staff" — investors had priced in a *bigger* reduction and were disappointed by IBM's restraint. This is a failure mode the current logic can't see: it reasons about whether a cut signals discipline or distress, but never models investor *expectations* — what the market had already priced in before the announcement. A company can be punished not for cutting too little in absolute terms, but for cutting less than expected.

The other genuinely informative case is Amazon — the only DOWN case correctly called, because the cuts coincided with a fresh guidance miss rather than standing alone as an efficiency narrative.

## Repository contents
| File | Description |
|---|---|
| `cases.csv` | The 7 hand-curated, sourced layoff events with pre-announcement context |
| `agent.py` | Rule-based decisioning agent + the prompt it stands in for |
| `score.py` | Scoring script: direction accuracy, magnitude-band accuracy, naive-baseline comparison |
| `results.csv` | Agent predictions vs. actual outcomes |

## Caveats
- n=7 is a proof-of-concept, not a statistically powered sample — the discipline-vs-distress heuristic needs dozens of cases, including more DOWN cases, to be a credible classifier
- 1-day reaction is a narrow, easily-confounded window (broader market moves on the same day aren't controlled for here — a fuller version would use abnormal return vs. a sector index, not raw return)
- 2022–2023 had a structural upward bias toward tech layoffs specifically, because the market was relieved companies were finally cutting pandemic-era overhiring — this bias won't hold in every period, which is exactly why the baseline-comparison finding above matters
- The IBM case shows the current heuristic is missing a variable — pre-announcement market expectations — that would need modeling (e.g. analyst consensus on expected cut size) to close the gap
- This uses a deterministic rule-based stand-in rather than a live LLM call; a natural next step is running the same cases through an actual model API to see whether it reasons about the discipline/distress distinction as cleanly, or just pattern-matches "layoffs = stock goes up"

## Methodology note
This project follows a model-risk evaluation pattern applicable across regulated and strategic AI use cases: define the task, source real (not synthetic) ground truth, build a transparent and reproducible agent, score against multiple dimensions (not just raw accuracy), and — critically — compare against a naive baseline before claiming skill. The same pattern extends to other strategic-decision evaluation tasks (e.g. buyback announcements, M&A completion prediction, earnings guidance accuracy) where public event data can be paired with observable market or financial outcomes.
