# Real World Time Series Benchmark Datasets with Distribution Shifts: Global Crude Oil Price and Volatility

---

## Citation

- **Title:** Real World Time Series Benchmark Datasets with Distribution Shifts: Global Crude Oil Price and Volatility
- **Author:** **Pranay Pasula**, UC Berkeley EECS
- **Year:** 2023 (arXiv:2308.10846v1 [cs.LG], 21 August 2023)
- **Source:** **Accepted to IJCAI 2023 (AI4TS workshop)** — the 32nd International Joint Conference on Artificial Intelligence. **Selected as a Contributed Talk** and **awarded Best Paper Runner-Up / Honorable Mention**.
- **Data and code:** publicly available at **oilpricebenchmarks.github.io**
- **Field:** machine learning (continual learning), **not** financial econometrics. This is a computer science paper that happens to use oil data.
- **Length:** 7 pages including appendices.

---

## Plain-language summary

Machine learning models are usually trained on one batch of data and then deployed; when the world changes, they quietly get worse. "Continual learning" is the subfield trying to fix that, but it needs test datasets where the world demonstrably changes — and for finance, those barely existed. This paper builds three. It takes 30+ years of WTI, Brent and Dubai crude prices, converts them into a volatility proxy (percent change), and fits a **Markov regime-switching model** to identify three hidden "regimes" the market moves between. Each observation gets a regime label, and those labels line up with real recessions and crises. The author then shows that feeding these labels into four continual-learning algorithms as extra input improves forecast accuracy in every combination of algorithm, dataset and forecast horizon tested. The deliverable is the labelled dataset itself, published free, for other researchers to benchmark against.

---

## Research question

**Can crude oil price data be turned into a useful public benchmark for machine learning algorithms that must cope with distribution shifts — and do automatically generated regime labels improve forecasting?**

Why it matters, in the author's framing:

- Benchmarks drive machine-learning progress (ImageNet, COCO, CIFAR-10, the Arcade Learning Environment), but **task-labelled time-series benchmarks in finance are scarce**, which holds back continual learning research.
- Time-series data poses problems that standard IID supervised learning does not: **correlatedness** (nearby points are similar, biasing models to a local region), **non-stationarity**, **missing data**, and **spurious data / outliers**.
- Crude oil is a good choice because of its societal importance and because it exhibits dramatic, well-documented regime changes.

**A useful taxonomy the paper gives** (worth knowing, it is cleanly stated):

- **Covariate shift** — the distribution of the *inputs* P(X) changes
- **Prior probability shift** — the distribution of the *targets* P(Y) changes
- **Concept drift** — the *relationship* P(Y | X) changes

---

## Key points

1. **Three datasets:** WTI (daily spot), Brent (daily spot), Dubai Crude (monthly average), each with 30+ years of history.
2. **Prices are converted to a volatility proxy** — percent change — rather than used as levels.
3. **Regime labels are generated automatically** by fitting a Markov regime-switching model with EM, then assigning each timestep the regime with highest smoothed probability.
4. **The number of regimes (k = 3) is chosen by minimising AIC + BIC + HQIC**, subject to every regime being used at least once.
5. **The labels align with real events** — NBER-classified recessions and other crises show up in the regime assignments.
6. **Adding the labels as model inputs improves forecast accuracy universally** across four continual learning algorithms, three horizons and all three datasets.
7. **Deliberate difficulty grading:** Dubai's monthly averaging smooths the series, making it the "easier" benchmark; WTI and Brent's weekly resampled data is harder.
8. **Everything is public** — raw data, labels, and algorithm code.

---

## Methods, step by step

### Step 1 — Convert price to a volatility proxy

- **WTI and Brent:** daily spot prices → **weekly percent changes**
- **Dubai:** monthly average prices → **monthly percent changes**

The author notes that percent change is a proxy for volatility and is relevant to **Value-at-Risk**. He also notes that Dubai's proxy is **attenuated by the monthly averaging** — the averaging smooths out the spread.

### Step 2 — Resampling (a practical finding worth noting)

Daily data made the regime-switching model **oscillate between regimes far too frequently** to be realistic. Resampling every two days did not fix it (shown in Appendix A, Figure 5). **Weekly resampling** produced well-behaved regimes with good likelihood and information criteria.

This also fixes missing data: WTI is missing ~3% and Brent ~2% of daily spot observations ("inadequate record keeping"), and resampling produces series with no gaps.

### Step 3 — Check for unit roots

An **Augmented Dickey-Fuller (ADF)** test is run on each dataset. The null of a unit root is **rejected with all p-values < 1e−23**.

*Why this matters here:* the series being tested is the **percent change**, not the price level. Percent changes of an I(1) price series are stationary by construction, so this result is expected — it confirms the transformation worked rather than discovering anything about oil markets.

### Step 4 — The Markov regime-switching model

The model class is from **Kim, Nelson & Startz (1998)**, chosen because it handles **heteroskedasticity and mean reversion** in the raw data, and because it uses **expectation-maximisation (EM)**, a form of local maximum a posteriori estimation.

The idea, in plain terms: the series is assumed to pass through a finite set of unobserved states, each with its own statistical character (e.g. calm vs turbulent). You do not observe the state; you infer it from the data.

### Step 5 — Choosing the number of regimes k

Three information criteria are computed — **AIC, BIC and HQIC** — which all penalise model complexity but to different degrees. The rule: **choose k minimising AIC + BIC + HQIC**, subject to each regime being the argmax for at least one timestep in every dataset.

**Appendix B, Table 1:**

| Oil | k | AIC | BIC | HQIC | Sum | Converged? |
|---|---|---|---|---|---|---|
| WTI | 2 | 11025 | 11047 | 11033 | 33104 | Y |
| WTI | **3** | 10963 | 11013 | 10981 | **32957** | Y |
| WTI | 4 | 10956 | 11044 | 10989 | 32989 | N |
| WTI | 5 | 10977 | 11115 | 11028 | 33119 | N |
| Brent | 2 | 10927 | 10949 | 10935 | 32812 | Y |
| Brent | **3** | 10850 | 10899 | 10868 | **32617** | Y |
| Brent | 4 | 10860 | 10949 | 10893 | 32702 | N |
| Brent | 5 | 10882 | 11020 | 10933 | 32834 | N |
| Dubai | **2** | 2758 | 2774 | 2765 | **8297** | Y |
| Dubai | 3 | 2759 | 2795 | 2773 | 8328 | Y |
| Dubai | 4 | 2773 | 2837 | 2799 | 8409 | N |
| Dubai | 5 | 2790 | 2889 | 2830 | 8509 | N |

Each k was run **200 times**; "N" means no trial converged. **Dubai's minimum is at k = 2**, but because WTI and Brent both minimise at k = 3 and k = 3 is valid for all three, **k = 3 is used throughout** for consistency. The author attributes Dubai's preference for fewer regimes to its monthly sampling.

### Step 6 — Smoothing and label assignment

**Smoothed probabilities** are computed using Kim's (1994) algorithm: at any time T, the conditional probability P(T_t = i | Y_t) is computed for every t **using all observations through time T**.

Each timestep is then labelled with the **argmax** of its smoothed probabilities across the k regimes.

**⚠ Note the conditioning set.** Smoothed probabilities use the whole sample, including the future. For the paper's stated purpose — producing a labelled *benchmark dataset* for offline research — that is a legitimate choice, since the labels are meant to be ground truth. **But any use of these labels as real-time trading or forecasting signals would introduce look-ahead bias**, and the experiments in Section 5 feed them in as model inputs. (Compare the ARIMA-HMM paper in this folder, where the same conditioning choice invalidates a trading backtest.)

### Step 7 — The continual learning experiment

Four algorithms are tested, chosen to span the main classes:

| Algorithm | Type |
|---|---|
| **MOLe** (Nagabandi et al. 2018) | selector of expert models; state of the art for its time |
| **MoB** (Pasula et al. 2023) | weighted mixture of expert and constructive non-expert models |
| **MAML k-shot** | few-shot model adapting from the last k data points |
| **MAML-continuous** | few-shot model adapting continuously from each new point |

All four use **meta-learned priors θ\*** for few-shot adaptation to distribution shifts. k = 13 for WTI and Brent, k = 3 for Dubai — chosen to align with a **quarterly** duration.

**Evaluation:** percent change in forecasting accuracy (MSE) with and without the task labels as inputs, over three financially and seasonally meaningful horizons. **10 random seeds per configuration, 360 trials in total.**

---

## Data

| Asset | Frequency | Source | Description |
|---|---|---|---|
| **WTI** | daily spot | U.S. EIA via **FRED** (`DCOILWTICO`) | light, sweet; land-locked at Cushing, Oklahoma; transport cost to overseas markets contributes to the positive Brent–WTI spread; the main US benchmark |
| **Brent** | daily spot | U.S. EIA via **FRED** (`DCOILBRENTEU`) | blend from four North Sea fields; light and sweet; **~two-thirds of all global crude contracts**; sea-sourced, so low transport cost and greater global reach |
| **Dubai (Fateh)** | monthly average | IMF via **FRED** (`POILDUBUSDM`) | medium density, higher sulphur; the least popular of the three benchmarks but central to pricing Persian Gulf exports to Asia-Pacific |

- **Span:** over 30 years each.
- **Missing data:** WTI ~3%, Brent ~2% of daily observations; resolved by weekly resampling.
- **All three sources are free and public**, and are exactly the series the thesis lists as free fallbacks.
- **Software:** not stated, but the Kim–Nelson–Startz model and the continual learning algorithms imply Python; code is published at the project site.

---

## Results

1. **k = 3 regimes** selected for all three assets by the combined information criteria rule.
2. **The regime labels align with real-world events** — the figures overlay NBER recession bands, and regime switches coincide with them.
3. **Including the task labels improves forecast MSE universally** — every continual learning algorithm, every benchmark dataset, every forecasting horizon. Results are shown as bar plots with mean and standard deviation over 10 seeds (Figure 4); **no numeric table of improvements is provided in the text**, so the magnitude cannot be quoted from the PDF.
4. **Improvements on Dubai are expected to be smaller**, and are, because monthly averaging has already smoothed the series.
5. **Practical finding on frequency:** daily and two-daily resampling produce unrealistic, rapidly oscillating regime assignments; **weekly works**.
6. **Convergence finding:** models with k ≥ 4 failed to converge in 200 attempts for all three assets.
7. **Dubai's monthly averaging visibly attenuates the volatility proxy** relative to WTI and Brent — stated explicitly and shown by comparing Figures 1–3.

---

## Limitations

**Acknowledged by the author:**

- **Domain specificity:** the benchmarks are financial, and crude oil specifically; applicability elsewhere may be limited.
- **Dataset granularity:** mixed frequencies (daily vs monthly) may affect generalisability across analysis tasks.
- **External factors:** other events may affect algorithm performance that are not captured in the contextual labels.

**Additional ones worth noting:**

1. **⚠ The regime labels use smoothed probabilities, which condition on the entire sample.** As benchmark ground truth, fine. As model *inputs* in a forecasting experiment — which is what Section 5 does — this means the models receive information derived from the future. The reported universal improvement in forecast accuracy is therefore not, by itself, evidence that regime information would help in real time. **The paper does not discuss this.**
2. **No numeric results are reported in text**, only bar plots. The size of the improvement cannot be assessed from the paper.
3. **No baseline comparison against simpler labels.** Would a naive volatility-tercile label, or a rolling-volatility quantile, do just as well? The paper does not test this, so the value added by the Markov switching machinery specifically is unestablished.
4. **k = 3 is imposed on Dubai against its own information criteria** (which prefer k = 2), for cross-dataset consistency. Reasonable, but it means Dubai's labels are not the ones its own data supports.
5. **The models for k ≥ 4 did not converge**, so the model-selection table compares converged and non-converged fits side by side. Information criteria from a non-converged fit are not meaningful.
6. **"Percent change is a proxy for volatility"** is loose. Percent change is a *return*; volatility is the dispersion of returns. A regime model on returns is picking up mean and variance shifts jointly, which is fine, but the framing conflates two things.
7. **The ADF result is not informative.** Rejecting a unit root in percent changes of an I(1) series is a foregone conclusion.
8. **No economic interpretation of the regimes.** They are validated by eye against recession bands, not by any statistical test of alignment with dated events.
9. **This is a workshop paper**, 7 pages, in a machine learning venue. It is not a contribution to the oil economics literature and does not claim to be.

---

## Math difficulty

**Medium** — the lowest-effort read in the folder after the "one great pool" papers.

| Concept | Effort |
|---|---|
| Percent change / returns | easy |
| Resampling frequency | easy |
| Stationarity, unit root, ADF | easy |
| Covariate shift / prior probability shift / concept drift | easy, and **conceptually useful vocabulary** |
| **Markov regime-switching models** | **medium** |
| **Expectation-Maximisation (EM)** | **medium** |
| **Smoothed vs filtered probabilities** | **medium, and important** |
| AIC / BIC / HQIC | easy |
| Maximum a posteriori (MAP) estimation | medium |
| **Meta-learning, MAML, few-shot adaptation** | **hard** — an unfamiliar ML subfield, but entirely peripheral to this thesis |
| Continual learning, catastrophic forgetting | medium as concepts, hard to implement |

**Everything in Sections 3 and 4 — the dataset construction — uses standard econometric tools.** Only Section 5's continual learning algorithms are outside them, and they are not relevant to this thesis.

---

## Replicability

**The dataset construction: yes, in two or three days. The full paper including the continual learning experiments: no, and it is not worth attempting.**

**Easy:**

- **All three price series are free on FRED** with the exact series IDs given in the references: `DCOILWTICO`, `DCOILBRENTEU`, `POILDUBUSDM`. One `pandas_datareader` call each.
- **Weekly resampling:** `df.resample('W').last().pct_change()` — one line.
- **Markov regime-switching with EM:** `statsmodels.tsa.regime_switching.MarkovRegression` and `MarkovAutoregression` both fit by EM and expose `.smoothed_marginal_probabilities` and `.filtered_marginal_probabilities` directly. **The core of this paper is about fifteen lines of `statsmodels`.**
- **AIC/BIC/HQIC:** all on the results object.
- **Argmax labelling:** one line.
- **The published data, labels and code** are at oilpricebenchmarks.github.io, so a reproduced version can be checked against theirs.

**Hard:**

- The exact Kim–Nelson–Startz (1998) specification differs from `statsmodels`' default Markov switching models, so regime boundaries will not match exactly.
- **MOLe, MoB, MAML k-shot and MAML-continuous** require meta-learning infrastructure and are a research project in themselves.

**What to simplify:** skip Section 5 entirely. Reproduce the dataset construction, which takes an afternoon.

---

## Relevance to this thesis

**Low as a source — it is a machine learning workshop paper, not an econometrics paper, and it does not touch cointegration, integration, or benchmarks-as-markets. But it has three concrete, immediately usable things.**

1. **⚠ It gives a citable, quantitative precedent for a data decision already made.** The thesis uses **daily prices aggregated to weekly for cointegration analysis**, following FFR and Zanatta ("daily data tend to be more volatile and noisy"). **This paper independently confirms that at daily and two-daily frequency, a regime-switching model on crude oil produces unrealistic, rapidly oscillating regimes, while weekly works.** That is a second, independent source for the frequency choice, from a different literature and a different method. It is a cheap, strong footnote for the data chapter.
2. **It confirms the fallback data plan works.** The data design depends on FRED `DCOILBRENTEU`, `DCOILWTICO` and, for context, monthly Dubai. **This paper uses exactly those three FRED series, over 30+ years, in a published and awarded paper.** If Datastream is unavailable, there is a citation showing these free series are adequate for serious work. **The proposal's §5.2 lists `POILDUBUSDM` as "context only, too coarse for break dating" — this paper independently documents why**, stating that Dubai's monthly averaging attenuates the volatility proxy and makes the dataset visibly "easier".
3. **It documents the Dubai monthly-averaging problem from a second angle.** The proposal's §6.3 lists Dubai's monthly averaging as one of "three traps", noting it induces a moving-average structure that biases ADF toward non-rejection and distorts VECM adjustment speeds. This paper shows the same averaging visibly smoothing the series and changing the selected number of regimes (k = 2 for Dubai vs k = 3 for the daily-sourced benchmarks). **Two independent demonstrations of the same artifact is better than one.**
4. **The filtered-vs-smoothed distinction, again.** This is the third paper in the folder where it matters (FFR uses genuinely online filtered estimates; the ARIMA-HMM paper uses smoothed probabilities in a backtest and thereby invalidates it; this paper uses smoothed probabilities as benchmark labels, which is defensible, and then as model inputs, which is not discussed). **A methodological point that recurs across three papers is worth a paragraph in the methodology chapter.**

**What it is NOT useful for:**

- It says nothing about market integration, cointegration, "one great pool", benchmark relationships, or structural breaks in a cointegrating vector.
- The thesis explicitly excludes machine learning. This paper is squarely machine learning.
- Its regimes are univariate — each asset is labelled independently — so there is no cross-market structure of the kind the thesis is about.

---

## Glossary

- **Benchmark dataset (ML sense)** — a standard, publicly available dataset used to compare algorithms. Note this is a **completely different meaning** from "benchmark crude" (a reference price like Brent).
- **Distribution shift / non-stationarity** — the statistical properties of the data change over time, so a model trained on the past degrades on the present.
- **Covariate shift** — the distribution of the inputs P(X) changes.
- **Prior probability shift** — the distribution of the targets P(Y) changes.
- **Concept drift** — the relationship between inputs and targets P(Y | X) changes.
- **Out-of-distribution (OOD) detection** — recognising when new data no longer resembles the training data.
- **Continual / lifelong / incremental learning** — training models that keep learning from new data over time without losing earlier knowledge.
- **Catastrophic forgetting** — when learning a new task destroys a model's performance on old ones.
- **Task / regime label** — a tag saying which underlying state generated each observation.
- **Markov regime-switching model** — a model in which the series moves between a finite set of unobserved states, each with its own parameters, with fixed transition probabilities.
- **Expectation-Maximisation (EM)** — an iterative algorithm for fitting models with unobserved variables; alternates inferring the hidden states and re-estimating parameters.
- **Maximum a posteriori (MAP) estimation** — choosing parameters that maximise their probability given the data and a prior.
- **Smoothed probability** — P(state at time t | **all** observations through time T). Uses the future; best estimate, but not available in real time.
- **Filtered probability** — P(state at time t | observations **up to t** only). What a real-time system can use.
- **Argmax** — the value that maximises a function; here, the most probable regime at each timestep.
- **AIC / BIC / HQIC** — information criteria for model selection, each trading off fit against parameter count with a different penalty. Lower is better.
- **Volatility proxy** — an observable quantity standing in for unobservable volatility; here, percent change.
- **Value-at-Risk (VaR)** — the loss not expected to be exceeded with a given probability over a given horizon.
- **Resampling (frequency)** — converting a series to a coarser frequency, e.g. daily to weekly.
- **Heteroskedasticity** — variance that changes over time.
- **Mean reversion** — the tendency to return to a long-run average.
- **Unit root / ADF test** — the property that makes a series a random walk, and the standard test for it.
- **IID** — independent and identically distributed; the assumption standard supervised learning makes and time series violates.
- **Meta-learning** — "learning to learn": training a model so it can adapt quickly to a new task from few examples.
- **MAML (Model-Agnostic Meta-Learning)** — a widely used meta-learning algorithm.
- **Few-shot adaptation** — adjusting a model using only a handful of new observations.
- **Meta-learned prior (θ\*)** — an initial parameter set, learned across many tasks, from which fast adaptation is possible.
- **Sweet / sour, light / heavy crude** — low vs high sulphur, low vs high density. Light sweet crude is easier to refine and normally worth more.
- **NBER recession** — a US recession as dated by the National Bureau of Economic Research; the standard reference chronology.
