# Agent B — Detrending-Spec Reconciliation for the Re-coupling Index

**Date:** 2026-07-06
**Script:** `recoupling_detrending_reconciliation.py` (RNG seed 20260706, reproducible)
**Data:** `03_compiled/annual_enriched_with_yield_ha.csv`
**Variable:** `yield_t_per_ha` vs `VPD_kPa_fruit_dev_mean`, 10-year rolling window, 14 windows (centres 2006.5–2019.5)

Three detrending specs are now on the table for the **rolling |r| index**:
- **FW = full-window linear** — detrend each series once over 2002–2024, then slide the window (my prior primary).
- **WW = within-window linear** — detrend both series using ONLY the 10 points inside each window (fully leakage-free, most local).
- (period-wise-at-2012 is *not applicable* to the rolling statistic and is dropped, per the coordinator's framing — there is no 2012 break in the rolling-slope index; the break belongs only to the secondary two-period test, where period-wise detrending would condition anomalies on the very break year being probed. Agreed.)

---

## DELIVERABLE 1 — Within-window rolling index: HAC slope + block bootstrap, vs FW and manuscript

| Gov | **WW slope/yr** | WW SE | WW HAC p | WW block-boot 95% CI | ρ(resid) | n_eff | FW slope/yr | FW HAC p | Manuscript |
|-----|----------------|-------|----------|----------------------|----------|-------|-------------|----------|------------|
| Tozeur | **+0.0415** | 0.0137 | **0.0024** | [−0.004, +0.076] | +0.686 | 2.6 | +0.0449 | 0.0080 | +0.046 (p=0.011) |
| Kebili | **+0.0367** | 0.0055 | **2.2e-11** | [+0.015, +0.039] | +0.207 | 9.2 | +0.0173 | 0.070 | +0.031 (p<0.001) |
| Gafsa  | **+0.0193** | 0.0063 | **0.0023** | [+0.012, +0.041] | +0.045 | 12.8 | +0.0365 | 1.7e-103 ⚠ | +0.045 (p<0.001) |
| Gabes  | −0.0107 | 0.0069 | 0.124 | [−0.035, +0.004] | +0.552 | 4.0 | −0.0022 | 0.899 | +0.011 (p=0.30) |

**Within-window rolling |r| series (point estimates):**
- Tozeur: 0.282, 0.004, 0.098, 0.019, 0.019, 0.030, 0.035, 0.037, 0.116, 0.236, 0.375, 0.531, 0.595, 0.639
- Kebili: 0.018, 0.094, 0.221, 0.313, 0.293, 0.225, 0.284, 0.393, 0.182, 0.212, 0.498, 0.427, 0.507, 0.743
- Gafsa: 0.151, 0.244, 0.364, 0.331, 0.342, 0.314, 0.396, 0.555, 0.598, 0.462, 0.650, 0.225, 0.440, 0.460
- Gabes: 0.463, 0.426, 0.325, 0.331, 0.268, 0.282, 0.235, 0.206, 0.128, 0.171, 0.292, 0.204, 0.340, 0.342

**Key observations:**
1. **WW reconciles Kebili with the manuscript.** Under WW, Kebili's slope rises to +0.037/yr (HAC p=2e-11), matching/exceeding the manuscript's +0.031 (p<0.001). Under FW it was only +0.017 (p=0.070). This is the single biggest movement and explains the prior Kebili discrepancy: **the manuscript's Kebili rolling-slope figure is consistent with within-window, not full-window, detrending.** Kebili's WW residual autocorrelation is also modest (ρ=+0.21, n_eff=9.2), so its p-value here is genuinely well-supported.
2. **WW cures the Gafsa HAC pathology.** The FW spec gave a nonsensical p=1e-103 (near-monotonic series → negative residual autocorrelation → absurd precision). Under WW, Gafsa's curve is less monotonic (the 2017.5 window dips to 0.225), ρ≈0, n_eff=12.8, and the HAC p becomes a sane 0.002 with a positive slope +0.019. WW Gafsa slope is *smaller* than the manuscript's +0.045, but now honestly significant.
3. **Tozeur is spec-robust.** +0.042 (WW) vs +0.045 (FW) vs +0.046 (manuscript), HAC p ≈ 0.002–0.008 both specs. Its verdict does not depend on the choice.
4. **Gabes stays a non-signal under both specs** (WW −0.011 p=0.12; FW −0.002 p=0.90; manuscript +0.011 p=0.30 n.s.). Sign is unstable near zero — consistent with "no trend."

**Block-bootstrap vs HAC divergence** (expected, not a failure): For Tozeur and Gabes the block-boot CI straddles zero because block reshuffling destroys the temporal ordering the claim is about — same behaviour as the prior run. For Kebili and Gafsa under WW the block-boot CI now *excludes* zero, because their WW curves are monotonic enough that even reshuffled blocks yield positive slopes.

---

## DELIVERABLE 3 — Effective sample size confirmed

**FW spec n_eff (confirms my prior report exactly):**

| Gov | ρ(resid) | n_eff |
|-----|----------|-------|
| Tozeur | +0.658 | **2.9** |
| Kebili | +0.448 | **5.3** |
| Gafsa  | −0.221 | **22.0** |
| Gabes  | +0.754 | **2.0** |

These match the numbers I reported previously (2.9 / 5.3 / 22.0 / 2.0). **WW spec n_eff:** Tozeur 2.6, Kebili 9.2, Gafsa 12.8, Gabes 4.0 (see table above). Every p-value in this report should be carried next to its n_eff — for Tozeur and Gabes n_eff is only 2–4 under both specs, so even a "significant" HAC p rests on ~3 independent observations.

---

## DELIVERABLE 2 — Per-window bootstrap bands for Fig. 6

For each window I resampled the 10 (VPD, yield) pairs with replacement (2000 reps) and recomputed |r|; percentiles below. **Caveat on reading these:** |r| is bounded at 0, so for windows whose point |r| is near zero the bootstrap *median* sits well above the point estimate (folding of the sampling distribution at 0). The ribbons are extremely wide — typically [~0.01, ~0.9] in low-coupling windows — which is the honest visual message: with 10 points per window, a single window's |r| is barely distinguishable from noise. **The signal lives in the trend across windows, not in any single window.**

### 2a — FULL-WINDOW linear {centre, point, median, [2.5%, 97.5%]}

**Tozeur**
| cy | point | med | lo | hi |
|----|-------|-----|----|----|
|2006.5|0.379|0.412|0.026|0.885|
|2007.5|0.027|0.284|0.015|0.834|
|2008.5|0.072|0.216|0.012|0.691|
|2009.5|0.037|0.214|0.010|0.742|
|2010.5|0.003|0.186|0.009|0.754|
|2011.5|0.030|0.194|0.009|0.660|
|2012.5|0.027|0.241|0.011|0.780|
|2013.5|0.037|0.216|0.009|0.741|
|2014.5|0.110|0.229|0.010|0.689|
|2015.5|0.175|0.278|0.015|0.726|
|2016.5|0.417|0.486|0.044|0.950|
|2017.5|0.732|0.754|0.132|0.962|
|2018.5|0.673|0.693|0.109|0.941|
|2019.5|0.657|0.681|0.190|0.910|

**Kebili**
| cy | point | med | lo | hi |
|----|-------|-----|----|----|
|2006.5|0.406|0.434|0.030|0.813|
|2007.5|0.111|0.196|0.007|0.693|
|2008.5|0.286|0.338|0.016|0.777|
|2009.5|0.334|0.381|0.019|0.829|
|2010.5|0.324|0.369|0.018|0.811|
|2011.5|0.213|0.257|0.014|0.738|
|2012.5|0.184|0.255|0.013|0.759|
|2013.5|0.091|0.217|0.011|0.695|
|2014.5|0.124|0.243|0.012|0.746|
|2015.5|0.130|0.268|0.015|0.809|
|2016.5|0.519|0.548|0.039|0.929|
|2017.5|0.625|0.638|0.065|0.931|
|2018.5|0.484|0.470|0.017|0.885|
|2019.5|0.464|0.477|0.013|0.851|

**Gafsa**
| cy | point | med | lo | hi |
|----|-------|-----|----|----|
|2006.5|0.123|0.187|0.010|0.918|
|2007.5|0.240|0.282|0.015|0.820|
|2008.5|0.373|0.409|0.044|0.829|
|2009.5|0.347|0.396|0.053|0.807|
|2010.5|0.355|0.416|0.050|0.869|
|2011.5|0.336|0.390|0.051|0.805|
|2012.5|0.394|0.426|0.093|0.846|
|2013.5|0.499|0.520|0.034|0.875|
|2014.5|0.597|0.608|0.034|0.915|
|2015.5|0.447|0.500|0.042|0.864|
|2016.5|0.654|0.674|0.091|0.913|
|2017.5|0.599|0.607|0.055|0.904|
|2018.5|0.628|0.640|0.070|0.913|
|2019.5|0.649|0.661|0.092|0.904|

**Gabes**
| cy | point | med | lo | hi |
|----|-------|-----|----|----|
|2006.5|0.572|0.603|0.198|0.914|
|2007.5|0.458|0.492|0.075|0.870|
|2008.5|0.381|0.396|0.048|0.872|
|2009.5|0.364|0.380|0.052|0.832|
|2010.5|0.341|0.363|0.039|0.809|
|2011.5|0.280|0.294|0.014|0.762|
|2012.5|0.121|0.157|0.008|0.556|
|2013.5|0.061|0.135|0.005|0.635|
|2014.5|0.117|0.178|0.007|0.728|
|2015.5|0.089|0.176|0.007|0.818|
|2016.5|0.197|0.338|0.012|0.888|
|2017.5|0.315|0.421|0.021|0.864|
|2018.5|0.667|0.688|0.274|0.914|
|2019.5|0.593|0.606|0.167|0.866|

### 2b — WITHIN-WINDOW linear {centre, point, median, [2.5%, 97.5%]}

**Tozeur**
| cy | point | med | lo | hi |
|----|-------|-----|----|----|
|2006.5|0.282|0.322|0.020|0.807|
|2007.5|0.004|0.358|0.013|0.844|
|2008.5|0.098|0.252|0.013|0.825|
|2009.5|0.019|0.296|0.012|0.896|
|2010.5|0.019|0.248|0.010|0.867|
|2011.5|0.030|0.274|0.011|0.923|
|2012.5|0.035|0.239|0.010|0.894|
|2013.5|0.037|0.242|0.010|0.866|
|2014.5|0.116|0.306|0.014|0.884|
|2015.5|0.236|0.364|0.018|0.930|
|2016.5|0.375|0.481|0.041|0.925|
|2017.5|0.531|0.570|0.053|0.943|
|2018.5|0.595|0.613|0.080|0.933|
|2019.5|0.639|0.687|0.098|0.962|

**Kebili**
| cy | point | med | lo | hi |
|----|-------|-----|----|----|
|2006.5|0.018|0.223|0.010|0.805|
|2007.5|0.094|0.176|0.008|0.838|
|2008.5|0.221|0.290|0.011|0.880|
|2009.5|0.313|0.354|0.020|0.889|
|2010.5|0.293|0.350|0.019|0.890|
|2011.5|0.225|0.325|0.011|0.872|
|2012.5|0.284|0.382|0.026|0.918|
|2013.5|0.393|0.482|0.029|0.911|
|2014.5|0.182|0.302|0.015|0.855|
|2015.5|0.212|0.304|0.020|0.849|
|2016.5|0.498|0.501|0.030|0.934|
|2017.5|0.427|0.429|0.023|0.892|
|2018.5|0.507|0.533|0.021|0.906|
|2019.5|0.743|0.742|0.140|0.951|

**Gafsa**
| cy | point | med | lo | hi |
|----|-------|-----|----|----|
|2006.5|0.151|0.298|0.012|0.918|
|2007.5|0.244|0.307|0.017|0.872|
|2008.5|0.364|0.422|0.040|0.875|
|2009.5|0.331|0.383|0.024|0.879|
|2010.5|0.342|0.401|0.025|0.900|
|2011.5|0.314|0.367|0.020|0.920|
|2012.5|0.396|0.457|0.114|0.897|
|2013.5|0.555|0.623|0.038|0.924|
|2014.5|0.598|0.636|0.039|0.921|
|2015.5|0.462|0.543|0.043|0.896|
|2016.5|0.650|0.631|0.068|0.926|
|2017.5|0.225|0.351|0.018|0.833|
|2018.5|0.440|0.485|0.026|0.893|
|2019.5|0.460|0.521|0.031|0.900|

**Gabes**
| cy | point | med | lo | hi |
|----|-------|-----|----|----|
|2006.5|0.463|0.494|0.031|0.925|
|2007.5|0.426|0.460|0.035|0.881|
|2008.5|0.325|0.372|0.056|0.913|
|2009.5|0.331|0.358|0.070|0.921|
|2010.5|0.268|0.303|0.042|0.850|
|2011.5|0.282|0.304|0.034|0.855|
|2012.5|0.235|0.289|0.045|0.845|
|2013.5|0.206|0.251|0.025|0.916|
|2014.5|0.128|0.268|0.017|0.913|
|2015.5|0.171|0.292|0.018|0.829|
|2016.5|0.292|0.362|0.021|0.899|
|2017.5|0.204|0.337|0.019|0.853|
|2018.5|0.340|0.379|0.020|0.845|
|2019.5|0.342|0.390|0.024|0.883|

---

## Does the spec change the verdicts? (reasoned view)

**Does WW vs FW materially change verdicts?** For two governorates, no; for two, yes — but in the direction of *strengthening* honesty, not weakening the science:

- **Tozeur — unchanged, SURVIVES under both.** +0.042 (WW) ≈ +0.045 (FW) ≈ +0.046 (manuscript), HAC p 0.002–0.008. This is the anchor result and it does not depend on the detrending choice. Only caveat, invariant to spec: n_eff ≈ 3, so it is "significant on a very short series."
- **Kebili — materially improved and reconciled under WW.** FW made Kebili look marginal (p=0.070) and drove my prior "tentative" verdict; WW lifts it to +0.037 (p=2e-11) with a healthy n_eff=9.2, matching the manuscript. **Under WW, Kebili SURVIVES.** The FW marginality was an artefact of imposing a single global trend line that fit Kebili's rising series poorly inside early windows.
- **Gafsa — verdict essentially unchanged (TENTATIVE) but the statistics become defensible under WW.** FW gave a positive slope with an unusable p (1e-103 artefact); WW gives a smaller but honest +0.019 (p=0.002, n_eff=12.8). Combined with its two-period quadratic attenuation from the prior run, Gafsa remains **tentative** — real positive trend, but weaker than Tozeur/Kebili and sensitive to method.
- **Gabes — unchanged, FAILS/no-signal under both** (WW −0.011 p=0.12; FW −0.002 p=0.90).

**Which spec is the more principled definition of a *rolling* re-coupling index?** I would defend **within-window (WW)** as primary for the rolling-slope statistic, with full-window reported as a sensitivity. Reasoning: (1) A rolling index is meant to be a *local* measure — the coupling *as it stood during those 10 years*. Full-window detrending injects information from outside the window (the global 2002–2024 trend line) into every local |r|, which is a mild form of look-ahead leakage at early windows and look-behind at late ones — exactly the class of problem the project's own stats-gate was built to catch. WW uses only each window's own data: no future information, no out-of-window structure imposed. (2) WW removes two statistical pathologies simultaneously — it cures Gafsa's degenerate HAC p and it dissolves the spurious Kebili marginality — precisely because it stops forcing a single trend that fits none of the sub-periods well. (3) It reconciles the recomputation with the manuscript's stated Kebili/Gafsa values better than FW did, suggesting the manuscript itself effectively used a local detrend. **The one honest cost of WW:** with only 10 points and 2 parameters removed per window, each window's residuals have 8 df, so within-window |r| is noisier point-by-point (visible in the wider 2b bootstrap ribbons and the near-zero early Tozeur points). That noise is cosmetic for the *trend* statistic, which is what the manuscript reports. **Recommendation: adopt WW as the primary spec for Fig. 6's rolling-slope index and its ribbon; report FW as a robustness sensitivity.** This does not change the substantive conclusion — Tozeur and Kebili survive, Gafsa tentative, Gabes null — it just puts each p-value on a defensible footing. I did not edit the manuscript.
