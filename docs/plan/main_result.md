# The main result (Gate 3, THS-57)

**Status: DRAFT of 1 November 2026.** Not final until it has survived the adversarial review of
Monday 2 November (decision log D-003 and D-004), which may change it. The wording below is the proposed sentence and may still be edited.

## The result in one sentence

> After the closure of the Strait of Hormuz on 2 March 2026, the speed at which Shanghai crude
> corrects departures from its long-run relation with Brent and WTI, estimated for each period, is
> not detectably lower than before (alpha_SC 0.073 before and -0.001 after; z = 1.01, one-sided p =
> 0.157), and although the threshold of the band within which arbitrage does not act is higher after
> the closure at every delay, the evidence that the band widened holds at some delays and not at the
> headline one, so the sample supports no claim that the market fragmented.

## What each clause rests on

The values are typed here and pinned to `reports/thesis/tables/numbers.json` by
`tests/test_repo.py`, so a rebuild that moves one fails there. The sources are the thesis tables
T15, T17, T31, T32 and T33 and the Results chapter, which says each of them in full.

<!-- keys:start -->
| Role | Key | As written |
|---|---|---|
| alpha_SC before the closure | `head_alpha_pre_daily` | 0.073 |
| alpha_SC after the closure | `head_alpha_post_daily` | -0.001 |
| the headline statistic | `head_z_daily` | 1.01 |
| its one-sided p-value | `head_p_daily` | 0.157 |
| delays at which the threshold is higher after | `tarpost_higher` | 10 |
| delays tried | `tarpost_delays` | 10 |
| widening claim, independent draws | `tarpost_claim` | 8 |
| widening claim, blocks | `tarpost_claim_block` | 5 |
| widening claim at the headline delay | `tarpost_claim_headline` | 0 |
| limit: standard error before the closure | `head_se_pre_daily` | 0.018 |
| limit: standard error after the closure | `head_se_post_daily` | 0.071 |
| limit: daily specifications that reject | `head_rejected_daily` | 5 |
| limit: daily specifications tried | `head_specs_daily` | 10 |
| limit: z with the vector held at its pre-war value | `head_common_z_daily` | 0.54 |
| limit: z in yuan | `head_z_cny_daily` | 0.08 |
| limit: p in yuan | `head_p_cny_daily` | 0.47 |
| limit: share of draws dropped at the headline delay after the closure, per cent | `tarpost_dropped_pct` | 71.5 |
| limit: lower outer regime of the yuan estimate at the headline delay, observations | `tarpost_cny_n_low` | 1 |
| limit: earlier rolling windows at or below the last window | `rolling_prewar_below_last` | 6 |
| limit: earlier rolling windows | `rolling_prewar_windows` | 24 |
<!-- keys:end -->

## What the sentence does not say

- **It does not say "no change".** The standard error after the closure is several times that
  before it, so the test cannot tell a fall to zero from no fall at all, and the rolling estimate
  shows the same variability before the war. The thesis commits to the wording "not detectable in
  this sample" (Chapter 1 and Chapter 5).
- **It is not specification-free.** At the headline order of two lagged differences the test does
  not reject; five of the ten daily specifications do, all with fewer than two lagged differences.
  The headline order is the replication's, which neither information criterion selects, and the two
  specifications at the margin of rejection are exactly the criteria's own picks (the Schwarz order
  after the closure and the Akaike order).
- **It does not say Shanghai stopped responding.** Shanghai's coefficient in the cointegrating
  vector moved from about -0.32 to about 0.06, so a near-zero adjustment may mean that Shanghai
  hardly enters the relation. Holding the pre-war vector does not resolve it.
- **It does not carry the yuan.** In yuan the pre-war adjustment is not distinguishable from zero,
  so the test has nothing to lose there, and it does not reject either.
- **It does not say the band widened at the headline delay.** The interval after the closure at
  that delay rests on a minority of its draws, and the yuan version rests on a lower outer regime
  of one observation.
- **It does not say integration either.** The rank after the closure is descriptive, and the
  sample is one regime and one event.

## What the adversarial review found (first pass, 1 November 2026)

D-003 sets the attack: the lag order, the roll dates, the contract identity, the break date and the
standard errors behind the z-test. The first pass (D-072, table T35) leaves the sentence as it is: at the headline order no check rejects, and the arms
that move the statistic move it down. It qualifies what the sentence means in two ways, which the
author may want in the wording or only in the Results text and the limitations. The headline cell's
pre-war residuals are serially correlated, and the specifications that reject are the ones that are
not white. The pre-war adjustment of Shanghai, the "before" of the sentence, depends on a
cointegrating vector that roll days help to shape. Whether the sentence changes, and the verdict, are
the author's. If the result did not survive, the plan's fallback is Tier A the same evening.

## Wording rules this sentence is held to (the pre-registered rules and Chapter 1)

- A failure to reject is "not detectable in this sample", never "no change" (the thesis's own
  commitment, Chapter 1).
- "No cointegration after the break" is not written as fragmentation unless the threshold test also
  finds no mean-reverting outer regime.
- "The band widened" needs non-overlapping bootstrap 90 per cent intervals, and here also intervals
  that both rest on enough draws (D-065).
- The rank after the closure is always labelled descriptive.
