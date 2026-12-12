# Should the sample be extended past 30 September 2026?

Written 27 November 2026 as input to a decision. No data was fetched, no
model was run and nothing in the thesis was changed.

## Recommendation

**Do not extend the thesis sample.** The cutoff was fixed in advance, a few more weeks would add little
precision, and moving it now would disturb every result after the closure. If curiosity remains, run a separate check later, and report it
whatever it shows.

## What the record already says

- The proposal put the cutoff at 30 September, described as the last trading day before China's National
  Day holiday, to be fixed at Gate 1 and held in one constant (`PROPOSAL.md`, chronology). It asked for the
  holiday to be confirmed on the exchange calendar; no log entry was found recording that check.
- The decision log entry of 28 September kept the cutoff unchanged, before that day had happened.
- The proposal states that the thesis analyses a window, not a finished event.
- The thesis says the same, and that the post-closure rows are all the evidence there is (Chapter 4).
- The analysis froze in November.
- The cutoff was **not** varied. Appendix B calls it the most important of the three dimensions left
  untested, and Chapter 8 lists a longer sample as further work (D-080).

## Reasons not to extend

### 1. The results have been seen

A cutoff moved after reading the answer is open to the charge that the sample was chosen for its result,
in either direction. The hypotheses, the headline statistic and the decision rules were fixed in the
proposal of 25 September, before any estimate after the closure (Chapter 1), and the cutoff was set before
the data reached it. Not every choice was made in advance, and the thesis lists those that were not
(Chapter 5), such as the headline lag order. That is a reason not to add one more, and on the setting that
decides how much data the test after the closure has.

### 2. It would add little precision

A projection that holds today's estimates fixed and lets the standard error after the closure shrink with
the square root of the number of days:

| Data to | Days after the closure | z | Post-closure alpha needed to reject at 5% |
|---|---|---|---|
| 30 Sep (thesis) | 147 | 1.01 | not applicable |
| about 13 Nov | about 174 | about 1.09 | about -0.039 |
| about 27 Nov | about 184 | about 1.12 | about -0.036 |

The estimate in the thesis is -0.001 after the closure. If the estimates did not move, rejection at 1.645
would need about **438 days**, three times the present window, which reaches into late 2027.

The estimates could move. Before the war the rolling estimate, on windows as long as the present one after
the closure, ran from -0.24 to 0.69. Estimates on windows of this length have therefore differed by far
more than the change needed to flip the verdict, though how much of that is sampling noise and how much real
change is not established. That is a reason for care, not for extension: a flip found this way would be weak
evidence.

### 3. It would disturb the finished thesis

| Part | Effect of a later cutoff |
|---|---|
| Headline test, law of one price, band after the closure | Re-estimated |
| Risk chapter: hedge ratios, value at risk, backtests | Re-estimated |
| Rolling adjustment estimates | Every window changes, as its width is the length after the closure |
| Unit roots and break searches on the full sample | Re-estimated |
| Prose | The build and the tests stop wherever a written claim no longer holds, and each needs rewriting |

A full pipeline run has taken from about 35 to 90 minutes, and the Shanghai contract archive about 35
minutes to download. The run time is the small part; checking and rewriting the claims is the large one.

### 4. It carries a technical risk

The pipeline reads the **newest complete raw download**. A new download in the project folder would change
what every later rebuild uses, even with the cutoff unchanged, and vendors can revise past prices.

## The case for extending, and its limits

| Argument | Assessment |
|---|---|
| The cutoff is the main untested dimension, and the proposal listed a cutoff sweep | True, and the strongest argument. The sweep was dropped openly (D-080) and the thesis says the result is not shown to hold across cutoffs |
| Low power is the main limitation | True, but the weeks available barely change it |
| The band's headline-delay interval is unreliable (71.5 per cent of draws run away); more days might help | Unknown. It cannot be promised |
| Weekly results rest on 29 weeks | A few more weeks stay far too few for the weekly band model |
| The pipeline was built to take a new cutoff | True for rebuilding numbers, not for the prose |
| Changes were made after the freeze before, such as the refiner's tail | Disclosed, and made on the same data. It is no licence to change the sample |
| Later events may be informative | Not checked here. If the state of the Strait changed after September, a longer window would also mix regimes |

## Options

| Option | What it involves | Cost |
|---|---|---|
| **A. Keep 30 September** (recommended) | No change | None |
| B. Separate check later | A Git worktree on a branch never merged; download there; run the old cutoff on the new data first to isolate vendor revisions, then the new cutoff; fix beforehand what will be compared | A day or more; must be disclosed if mentioned |
| C. Shorten the window with the present data | Re-run with an earlier cutoff to show how far the result depends on it | New analysis after the freeze; speaks to dependence on the cutoff, not to power |
| D. Extend the thesis | New data, new results, rewritten chapters | Weeks; ends the pre-set design |

## When to reconsider

- The supervisor or the committee asks for it as a condition.
- The thesis is being revised for publication after the defence, with the new cutoff and the reading fixed
  in writing first.

## Limits of this report

The projection is not an estimate: it assumes unchanged coefficients and a standard error that falls with
the square root of the sample, which ignores changing volatility and dependence. The numbers of trading
days to November are approximate. Nothing after 30 September was examined.
