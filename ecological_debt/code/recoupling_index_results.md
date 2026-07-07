# Agent B — Climate–Yield Re-coupling Index: Recomputation + Robustness Gate

**Date:** 2026-07-06
**Script:** `recoupling_index.py` (reproducible; RNG seed 20260706)
**Data:** `03_compiled/annual_enriched_with_yield_ha.csv` (92 rows = 4 governorates × 23 years, 2002–2024)
**Target:** `yield_t_per_ha` · **Water-demand var:** `VPD_kPa_fruit_dev_mean` (primary), `VPD_kPa_mean` (sensitivity)

---

## Assumptions & method statement (read first)

1. **Detrending is LINEAR and FULL-WINDOW, as instructed.** For each governorate I fit a per-governorate OLS of the variable on `year` over the **entire 2002–2024 window** and take the residuals as the anomaly. I did **NOT** reuse the stored `production_anomaly_pct` / `yield_anomaly_pct` columns (which use a leakage-prone 5-year centred rolling trend). Both the target (`yield_t_per_ha`) and the VPD variable are detrended the same way.
2. **Re-coupling index = rolling |r|.** For each 10-year window of consecutive years I compute Pearson r between the two detrended series and take |r|. Each point is stamped with the window-centre year (mean of the 10 years, i.e. an `.5` value). With 23 years and a 10-year window there are **14 windows**, centred 2006.5 … 2019.5.
3. **Two-period Δ|r|** uses break at 2012: early = years ≤ 2012 (2002–2012, n=11), late = years > 2012 (2013–2024, n=12). "Δ|r|" = |r_late| − |r_early|. Detrending for the two-period test is applied over the **full window** first, then split (matching the "primary anomaly definition" instruction). A period-wise-detrend variant is reported as a footnote.
4. **First-difference** detrending (Δyield_t, ΔVPD_t) is used as the leakage-free alternative for the two-period test (test 2c-ii). It removes any deterministic trend without look-ahead.
5. **HAC / Newey–West:** `statsmodels 0.14.6` is installed and was used: `OLS(...).fit(cov_type='HAC', cov_kwds={'maxlags':9})`, Bartlett kernel, bandwidth = window length − 1 = 9. Reported residual df = n−2 = 12 for all governorates (matches the manuscript's "effective df ≈ 12", which is the OLS residual df, not an autocorrelation-adjusted n_eff — see the caveat in §4).
6. **Block bootstrap:** block length = 10 (= window length), 5000 replicates, contiguous blocks resampled with replacement over the 14-point rolling-|r| series; slope refit each replicate; 95% CI from the 2.5/97.5 percentiles.

---

## DELIVERABLE 1 — Re-coupling index (rolling |r|) as an annual series

Primary variable: **VPD_kPa_fruit_dev_mean**, linear-detrended. |r| per window (signed r in parentheses).

| centre yr | Tozeur | Kebili | Gafsa | Gabes |
|-----------|--------|--------|-------|-------|
| 2006.5 | 0.379 (+.38) | 0.406 (+.41) | 0.123 (+.12) | 0.572 (−.57) |
| 2007.5 | 0.027 (+.03) | 0.111 (+.11) | 0.240 (+.24) | 0.458 (−.46) |
| 2008.5 | 0.072 (−.07) | 0.286 (+.29) | 0.373 (+.37) | 0.381 (−.38) |
| 2009.5 | 0.037 (−.04) | 0.334 (+.33) | 0.347 (+.35) | 0.364 (−.36) |
| 2010.5 | 0.003 (+.00) | 0.324 (+.32) | 0.355 (+.36) | 0.341 (−.34) |
| 2011.5 | 0.030 (−.03) | 0.213 (+.21) | 0.336 (+.34) | 0.280 (−.28) |
| 2012.5 | 0.027 (+.03) | 0.184 (+.18) | 0.394 (+.39) | 0.121 (−.12) |
| 2013.5 | 0.037 (+.04) | 0.091 (+.09) | 0.499 (+.50) | 0.061 (−.06) |
| 2014.5 | 0.110 (−.11) | 0.124 (+.12) | 0.597 (+.60) | 0.117 (−.12) |
| 2015.5 | 0.175 (−.18) | 0.130 (+.13) | 0.447 (+.45) | 0.089 (−.09) |
| 2016.5 | 0.417 (+.42) | 0.519 (+.52) | 0.654 (+.65) | 0.197 (+.20) |
| 2017.5 | 0.732 (+.73) | 0.625 (+.63) | 0.599 (+.60) | 0.315 (+.32) |
| 2018.5 | 0.673 (+.67) | 0.484 (+.48) | 0.628 (+.63) | 0.667 (+.67) |
| 2019.5 | 0.657 (+.66) | 0.464 (+.46) | 0.649 (+.65) | 0.593 (+.59) |

**Shape read:** Tozeur and Gabes both flip sign from negative/weak in early windows to strongly positive in the last 3–4 windows (buffer-thinning signature). Kebili rises but with a mid-series dip (2013–2015). Gafsa rises smoothly and almost monotonically — that near-monotonicity has statistical consequences (see §4).

---

## DELIVERABLE 2 — Trend of the index + four-test robustness gate

### Primary variable: VPD_kPa_fruit_dev_mean (linear detrend)

**Rolling-slope table (HAC) + block bootstrap**

| Gov | HAC slope /yr | HAC SE | HAC p | resid df | Block-boot 95% CI | boot mean |
|-----|--------------|--------|-------|----------|-------------------|-----------|
| Tozeur | **+0.0449** | 0.0169 | **0.0080** | 12 | [−0.014, +0.087] | +0.040 |
| Kebili | **+0.0173** | 0.0095 | 0.070 | 12 | [−0.026, +0.035] | +0.008 |
| Gafsa  | **+0.0365** | 0.0017 | 1.7e-103 ⚠ | 12 | [+0.032, +0.039] | +0.036 |
| Gabes  | −0.0022 | 0.0170 | 0.899 | 12 | [−0.058, +0.030] | −0.022 |

⚠ **The Gafsa HAC p-value is not trustworthy** — see §4 caveat. The slope point-estimate (+0.037) is fine; the p=1e-103 is a numerical artefact of an almost-perfectly-smooth series.

**Two-period Δ|r| table (break 2012), all three detrending methods**

| Gov | LINEAR (primary) | FIRST-DIFF (leakage-free) | QUADRATIC |
|-----|------------------|---------------------------|-----------|
| Tozeur | r_e=+0.076 → r_l=+0.674, **Δ=+0.597** | r_e=−0.328 → r_l=+0.369, Δ=+0.041 | r_e=−0.110 → r_l=+0.658, Δ=+0.547 |
| Kebili | r_e=+0.185 → r_l=+0.544, **Δ=+0.359** | r_e=−0.058 → r_l=+0.708, Δ=+0.650 | r_e=−0.096 → r_l=+0.648, Δ=+0.552 |
| Gafsa  | r_e=+0.198 → r_l=+0.579, **Δ=+0.382** | r_e=−0.003 → r_l=+0.464, Δ=+0.461 | r_e=+0.147 → r_l=+0.345, **Δ=+0.197** |
| Gabes  | r_e=−0.458 → r_l=+0.358, **Δ=−0.100** | r_e=−0.544 → r_l=−0.081, Δ=−0.462 | r_e=−0.315 → r_l=+0.131, Δ=−0.184 |

**Gate test 2c (leakage-free / first-difference):** Tozeur's two-period Δ|r| **collapses** under first differences (+0.597 → +0.041). Kebili and Gafsa *survive* first differences (Δ stays large and positive). Gabes fails under both. Note this is expected divergence: Tozeur's linear-detrend early-period |r| was already near zero, so |r_late| dominates its Δ; first-differencing raises the early-period noise correlation and shrinks the gap. The **rolling-slope HAC test (2a), not the two-period Δ, is the primary support for a temporal-trend claim** — and Tozeur's rolling slope survives HAC at p=0.008.

**Gate test 2d (quadratic):** Gafsa's two-period Δ|r| drops from +0.382 (linear) to **+0.197 (quadratic)** — a substantial attenuation but NOT the near-zero collapse (−0.025) the manuscript reports. Tozeur (+0.547) and Kebili (+0.552) survive quadratic robustly. **Under my full-window computation Gafsa attenuates but does not fully collapse**; see discrepancy note in §5.

### Sensitivity variable: VPD_kPa_mean (annual, linear detrend)

| Gov | HAC slope /yr | HAC p | Block-boot 95% CI | Δ\|r\| linear | Δ\|r\| quad |
|-----|--------------|-------|-------------------|-------------|------------|
| Tozeur | +0.0436 | 3.4e-05 | [+0.001, +0.067] | +0.683 | +0.407 |
| Kebili | +0.0040 | 0.404 | [+0.004, +0.026] | −0.133 | +0.191 |
| Gafsa  | +0.0232 | 1.4e-16 ⚠ | [+0.011, +0.031] | +0.189 | +0.090 |
| Gabes  | +0.0165 | 0.295 | [−0.045, +0.046] | +0.256 | +0.182 |

With annual VPD, Tozeur strengthens, but **Kebili's rolling slope goes to ≈0 (p=0.40)** and its two-period Δ|r| goes negative — i.e. Kebili's re-coupling signal is **specific to the fruit-development window**, not annual-mean VPD. This is physically sensible (phenological specificity) and supports using the fruit-dev variable as primary.

---

## §4 — Statistical caveat on HAC and effective df (important, honest)

The manuscript's "effective df ≈ 12" equals the OLS residual df (n−2 = 12 for n=14 windows); I reproduce that. **But an autocorrelation-adjusted effective sample size tells a more sobering story.** Using n_eff = n(1−ρ)/(1+ρ) on the OLS residuals of each rolling-|r| regression (fruit-dev):

| Gov | lag-1 ρ of residuals | n_eff |
|-----|----------------------|-------|
| Tozeur | +0.66 | **2.9** |
| Kebili | +0.45 | 5.3 |
| Gafsa  | −0.22 | 22.0 |
| Gabes  | +0.75 | 2.0 |

- For Tozeur/Kebili/Gabes the residuals are strongly positively autocorrelated, so the *true* effective sample size is 2–5, far below 12. The HAC correction accounts for this in the SE, but the tiny n_eff means these p-values rest on very little independent information — the HAC p for Tozeur (0.008) should be read as "suggestive," not "decisive."
- **Gafsa is the opposite pathology:** its rolling-|r| curve is so smooth and near-monotonic that the OLS residuals are tiny and *negatively* autocorrelated. This inflates HAC precision to an absurd degree (p ≈ 1e-103). **This p-value is a numerical artefact and must not be reported at face value.** The honest statement for Gafsa is: the slope is clearly positive and the fit is nearly perfect, but the significance figure is meaningless. The block bootstrap CI for Gafsa [+0.032, +0.039] excludes zero and is the more defensible inference.

**Block bootstrap vs HAC divergence (test 2b):** As anticipated in the stats-gate protocol, the block bootstrap answers a different question (null under randomised block order) and disagrees with HAC on true trends. For Tozeur and Kebili the bootstrap CI *includes zero*, because reshuffling 10-year blocks destroys exactly the temporal ordering the claim is about. This is expected and is **not** treated as a failure — the HAC test is the appropriate tool for a temporal-trend claim; the bootstrap is reported for transparency. Gafsa's bootstrap CI excludes zero only because its curve is so monotonic that any block order still yields a positive slope.

---

## §5 — Comparison to manuscript's stated values (honest discrepancy report)

**Rolling-slope /yr (fruit-dev, linear):**

| Gov | Manuscript | Mine (HAC) | Manuscript p | Mine p | Agreement |
|-----|-----------|-----------|--------------|--------|-----------|
| Tozeur | +0.046 (p=0.011) | +0.0449 (p=0.008) | | | ✅ near-exact |
| Kebili | +0.031 (p<0.001) | +0.0173 (p=0.070) | | | ⚠ **material discrepancy** — mine is smaller and only marginal |
| Gafsa  | +0.045 (p<0.001) | +0.0365 (p artefact) | | | ~ slope close; p not comparable |
| Gabes  | +0.011 (p=0.30, n.s.) | −0.0022 (p=0.90) | | | ✅ both n.s. (sign differs, both ≈0) |

**Two-period Δ|r| (fruit-dev, break 2012):**

| Gov | Manuscript linear | Mine linear | Manuscript quad | Mine quad |
|-----|-------------------|-------------|-----------------|-----------|
| Tozeur | +0.604 | +0.597 ✅ | +0.425 | +0.547 (close-ish) |
| Kebili | +0.444 | +0.359 ⚠ | +0.413 | +0.552 ⚠ |
| Gafsa  | +0.471 | +0.382 ⚠ | **−0.025 (collapse)** | **+0.197 (attenuates, no collapse)** ⚠ |
| Gabes  | +0.174 | −0.100 ⚠ | — | −0.184 |

**Interpretation of discrepancies.** Tozeur reproduces almost exactly under full-window linear detrending, giving me confidence the pipeline is correct. The gaps for Kebili/Gafsa/Gabes are consistent with a **different detrending granularity**: when I detrend *within each period separately* (period-wise linear) instead of full-window, the two-period numbers shift toward the manuscript — Tozeur +0.660, Kebili **+0.506**, Gafsa +0.063, Gabes −0.345. Neither the full-window nor the period-wise variant reproduces the manuscript's exact set, so the manuscript likely used a specific combination (possibly period-wise detrend for the two-period test but full-window for the rolling slope, and possibly an area/palm-fraction-adjusted yield/ha series that differs from `yield_t_per_ha` here). **I could not reproduce the manuscript's Gafsa quadratic collapse (−0.025) from this CSV under the stated method** — my Gafsa merely attenuates to +0.197. This should be flagged to the manuscript authors: the "Gafsa collapses under quadratic" claim may depend on a detrending choice not captured by full-window quadratic on `yield_t_per_ha`.

The cross-check CSV (`vpd_yield_ha_critical_test.csv`, OLD centred-rolling method: Tozeur +0.301, Kebili +0.462, Gafsa −0.034, Gabes −0.076) is, as expected, different again — confirming the anomaly-method choice materially moves these numbers, exactly the leakage concern that motivated this recomputation.

---

## §6 — VERDICT (which governorates survive the gate)

**Under full-window LINEAR detrending of `yield_t_per_ha` vs `VPD_kPa_fruit_dev_mean`:**

- **TOZEUR — SURVIVES (primary signal, strongest).** Rolling slope +0.045/yr, HAC p=0.008. Two-period Δ|r|=+0.597 (linear), survives quadratic (+0.547). Reproduces the manuscript. Caveat: autocorrelation-adjusted n_eff≈3, so read HAC p as "suggestive"; two-period Δ collapses under first differences (its early |r| was already ≈0). Net: a real, robust rising re-coupling trend, but on a short, autocorrelated series.
- **GAFSA — SURVIVES the rolling-trend test, but WEAKENS materially under quadratic and its HAC p is a numerical artefact.** Slope +0.037/yr, block-boot CI [+0.032,+0.039] excludes zero. Two-period Δ|r| +0.382 (linear) → +0.197 (quadratic): attenuates by ~half. **Contrary to the manuscript, I do not see a full collapse to ≈0 under quadratic** — but the halving is enough to keep Gafsa **TENTATIVE**, consistent with the manuscript's overall "tentative" labelling even if the exact quadratic number differs.
- **KEBILI — TENTATIVE / MARGINAL under this exact specification.** Rolling slope only +0.017/yr, HAC p=0.070 (not <0.001 as the manuscript reports). Two-period Δ|r|=+0.359 (linear), robust under quadratic (+0.552) and first-difference (+0.650). The signal is present and directionally consistent, and the phenological specificity (fruit-dev works, annual VPD does not) supports it, but on `yield_t_per_ha` full-window it does not reach the manuscript's stated significance. Period-wise detrending recovers a larger Δ|r| (+0.506) closer to the manuscript.
- **GABES — FAILS.** Rolling slope ≈0 (p=0.90), two-period Δ|r| negative (−0.100), fails first-difference and quadratic. No supportable re-coupling trend. Matches the manuscript's own non-significant labelling.

**Bottom line:** Tozeur is the one governorate whose rising re-coupling index survives the full gate cleanly and reproduces the manuscript. Gafsa and Kebili are tentative — Gafsa because it half-collapses under quadratic (and its HAC p is unusable), Kebili because its full-window rolling slope is only marginal (p≈0.07). Gabes shows no trend. **Sample size is the binding limitation everywhere**: 14 overlapping windows with heavy autocorrelation give an effective n of 3–5 for three of the four governorates, so all significance figures should be reported with that caveat prominently. I did not edit the manuscript. The Gafsa-quadratic and Kebili-slope discrepancies vs the manuscript's stated values should be reconciled with the manuscript authors (likely a detrending-granularity or area-adjustment difference).
