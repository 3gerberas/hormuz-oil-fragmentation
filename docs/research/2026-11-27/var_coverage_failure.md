# Why did the pre-war value at risk fail after the closure?

Investigated 27 November 2026. It uses only existing
thesis tables and the checks already recorded in the logs. Nothing was re-estimated, so no analysis was
added after the freeze.

## Answer

The model is one fixed quantile of pre-war returns, held through the closure. Shanghai's daily returns
became much more dispersed after the closure, so losses beyond the old line became common. That describes
how the failure happened. It does not show that the closure caused it, and on the holder's side a failure
this large also occurs in earlier stress periods.

## What failed

95 per cent level, headline arm (roll days dropped), hits against the number expected (T20):

| Loss side | Brent sample | WTI sample | Expected |
|---|---|---|---|
| Holder (price falls) | 17 | 20 | about 6.7 |
| Refiner (price rises), unhedged | 26 | 27 | about 6.7 |

Hits were too many, never too few, and Kupiec's test rejects in each of these cells. At 99 per cent the
refiner's side is also rejected (13 and 15 hits unhedged against about 1.3). The holder's side at 99 per
cent is borderline for Brent (4 hits: Kupiec p 0.062, exact p 0.046) and not rejected for WTI (3 hits).

## How it happened

- **The line did not move.** The value at risk is estimated before the war and never updated.
- **Dispersion rose.** The standard deviation of Shanghai's daily log return went from 2.24 to 3.80 per
  cent (T04), and the variance of the unhedged return on the Brent sample about tripled, from 0.00044 to
  0.00143 (T18). A fixed quantile is exceeded more often when the spread of returns widens.
- **The old line was already generous with stress.** The pre-war window includes spring 2020, and the
  line was still exceeded too often.

## Why the refiner's side failed by more

- The pre-war 95 per cent VaR was lower for the refiner than for the holder, \$2.05 against \$2.39 a
  barrel, while after the closure the order is reversed, \$4.31 against \$3.68 (Brent sample, unhedged,
  T19). The refiner's line was lower and the upward moves grew by more. The intervals of the two sides
  overlap in both windows, and the post-closure tails hold 7 returns, so the asymmetry is not tested.
- The refiner's hits cluster in March and again from July to September (F8; `limitations.md`, D-078).
  Independence is rejected at 1 per cent in four cells at 95 per cent across the two roll-day arms, all on
  the refiner's side.
- A drift in prices is **not** established as a reason: the mean daily return after the closure is 0.23
  per cent, less than one standard error from zero on T04's own figures.

## Is it peculiar to the closure?

A spot check made on 12 November, after the freeze, held the pre-war 95 per cent VaR fixed and scored it on
14 non-overlapping pre-war windows of 134 returns, with roll days kept (`limitations.md`).

| Window | Hits, price rise | Hits, price fall |
|---|---|---|
| From November 2019 | 20 | 22 |
| From February 2022 | 16 | 17 |
| Each of the other 12 | 1 to 10 | 1 to 10 |

The holder's 17 and 20 hits after the closure are therefore not unlike an earlier stress period. Only the
refiner's 26 and 27 exceed every pre-war window. The check favours the model, since the VaR was estimated
on data that include the windows it is scored on. It is not a pipeline result: the thesis quotes none of
these figures and says only that it does not show the failure to be peculiar to the closure.

## What is not the explanation

| Candidate | Why it is ruled out as the source of the failure |
|---|---|
| Dropping roll days | With every row kept, the 95 per cent counts are 21 and 21 (holder) and 26 and 26 (refiner, unhedged) against about 7.3 |
| The hedge instrument, or hedging at all | Brent and WTI samples give the same verdict; in the headline arm hedged and unhedged counts differ by at most one |
| The dollar conversion | Hits are counted on returns; the reference price only sets the unit of the dollar figures |
| The jump across the closure | The return from 27 February to 2 March belongs to neither window and is not scored |

## What cannot be said

- That the closure caused the failure: one event, no comparison group, and a comparable holder's-side
  failure in earlier stress periods.
- That higher dispersion accounts for all of it: no test with a volatility-adjusted line was run.
- That a model re-estimated through the war would also have failed: only the static forecast was scored.
- Anything about clustering beyond one day, or about the size of the losses beyond the line: neither test
  looks at those.

