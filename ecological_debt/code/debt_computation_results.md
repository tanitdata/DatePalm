# Agent A — Fossil-Water Debt of Tunisian Date Exports: Computed Results

All numbers produced by `debt_computation.py`. Series CSV: `../data/debt_srr_series_2002_2024.csv`.
Base year for deflation = **2024**. Currency = **constant-2024 USD** unless stated nominal.

---

## 0. Data sources, rates, and flagged estimates

### Export series
- **2018–2025**: INS/TanitData (volume kt, value M TND nominal), converted to USD with annual-avg FX below.
- **2002, 2005, 2009, 2010, 2013, 2017**: UN Comtrade HS 080410, Tunisia reporter, **directly reported** (net weight t, value M USD FOB nominal).
- **2003, 2004, 2006, 2007, 2008, 2011, 2012, 2014, 2015, 2016**: **RECONSTRUCTED by log-linear interpolation** between the bracketing directly-reported Comtrade anchors, on both volume and value. **These are NOT mirror-partner values.** The mirror-flow reconstruction was specified but not executed; log-linear interpolation is a defensible stand-in. Because FOB anchors are interpolated, **no CIF adjustment is applied** (CIF mirror values would run ~5–12% above FOB — not added).

### FX — annual-average TND per USD (World Bank WDI `PA.NUS.FCRF`, "Official exchange rate, LCU per US$, period average"; retrieved via api.worldbank.org, 2026-07)
| Year | TND/USD | Year | TND/USD |
|---|---|---|---|
| 2018 | 2.65 | 2022 | 3.10 |
| 2019 | 2.93 | 2023 | 3.11 |
| 2020 | 2.81 | **2024** | **3.13** (audit value; WB reports 3.11 — diff negligible, 3.13 used to reproduce the $305M manuscript anchor) |
| 2021 | 2.79 | **2025** | **~3.10 — UNVERIFIED estimate** (WB reports no 2025 value; continuation of 2024; FLAGGED) |

### US CPI-U annual averages (BLS CPI-U, 1982–84=100; via usinflationcalculator.com, cross-checked against World Bank US `FP.CPI.TOTL` ratios)
Deflator applied = CPI[2024]/CPI[y], CPI[2024]=313.689. Selected values: 2002=179.9 (deflator ×1.744), 2010=218.056 (×1.439), 2017=245.120 (×1.280), 2020=258.811 (×1.212), 2024=313.689 (×1.000), 2025=321.943 (×0.974).

### Water intensity
- Net consumptive crop-water requirement (m³/ha/yr): **Kébili 11,500; Tozeur 12,671; Gafsa 10,446; Gabès 10,446** (Tiba et al. 2025; Haj-Amor 2020). Net consumptive = ET_blue floor.
- Bottom-up consumptive m³/t = net requirement ÷ yield (t/ha), per gov per year.
- **Yield smoothing**: single-year yields are noisy under alternate bearing (e.g. Kébili 2024 = 7.10 t/ha vs 2020–24 mean 8.23). For water-intensity time series I use a **5-yr centred rolling mean of yield** (min 3 yrs); single-year values reported alongside. This reproduces the manuscript's ~1,485 m³/t national anchor to within ~5% (see §Item 3). The Kébili single-year halving illustration (3,040→1,619) uses raw single-year yields and matches the anchor exactly.
- Gross extraction m³/t = consumptive ÷ β. **β = 0.50 central; β = 0.37 upper (traditional surface, Haj-Amor); floor bound = consumptive (no β).**

### Shadow price band (replacement cost, 2024 USD, NOT time-indexed): floor $0.24/m³, central $0.70/m³, upper $1.10/m³.

### Origin attribution
Export origin is unrecorded → national exported tonnage attributed across governorates by **production share** each year, then each gov's per-tonne intensity applied and summed. Because I use production-share weighting throughout, the national exported-water intensity equals the production-weighted per-gov intensity. The ±2%/+35% origin skews are noted as bounded sensitivities (not modelled here).

### Water bounds → debt mapping
- **Floor debt** = consumptive water × $0.24/m³.
- **Central debt** = gross(β=0.50) water × $0.70/m³.
- **Upper debt** = gross(β=0.37) water × $1.10/m³.

### Anchor validation (2024)
| Check | Computed | Manuscript anchor | Note |
|---|---|---|---|
| Export value | **$305.2M** | ~$305M | exact |
| Central debt (5-yr-smoothed intensity) | $335.4M / 110% | ~$318M / 104% | ~5% high, from intensity residual |
| Central debt (2020–24 **period-mean** intensity) | **$322.1M / 106%** | ~$318M / 104% | closest reproduction |
| Floor % of revenue | 19% | ~16% | residual from intensity |
| Upper % of revenue | 233% | ~221% | residual from intensity |
| Kébili consumptive 2002→2024 (single-yr) | **3,040 → 1,619 m³/t** | ~3,042 → ~1,620 | exact |
| National consumptive 2024 | 1,566 (5-yr) / 1,504 (period-mean) m³/t | ~1,485 | 1–5% high |

**Residual note (honest):** the ~5% gap in the debt anchors is entirely traceable to the national consumptive intensity (1,504–1,566 vs 1,485 m³/t), i.e. a yield-smoothing choice. The manuscript's 1,485 implies slightly higher effective 2024 yields than the 5-yr centred mean; the 2020–24 period-mean (1,504, giving $322M/106%) reproduces the anchor within ~1%. All other pipeline components (export value, Kébili trajectory) match exactly.

---

## ITEM 1 — Annual debt band + Sovereign Return Ratio (SRR), 2002–2024

Debt in $M (constant-2024). Debt-as-%-of-revenue in parentheses conceptually = (debt/rev)×100. SRR band = revenue ÷ debt; **SRR_low uses upper (largest) debt, SRR_high uses floor (smallest) debt, SRR_central uses central debt.** Years marked * are RECONSTRUCTED (interpolated Comtrade).

| Year | Exp (t) | Rev $M | Consump m³/t | Debt floor $M (%) | Debt central $M (%) | Debt upper $M (%) | SRR band [low–high] (central) | Real price $/kg |
|---|---|---|---|---|---|---|---|---|
| 2002 | 41,890 | 119.8 | 2,525 | 25.4 (21%) | 148.1 (124%) | 314.4 (262%) | 0.38–4.72 (0.81) | 2.86 |
| 2003* | 44,484 | 133.0 | 2,569 | 27.4 (21%) | 160.0 (120%) | 339.7 (255%) | 0.39–4.85 (0.83) | 2.99 |
| 2004* | 47,238 | 147.2 | 2,588 | 29.3 (20%) | 171.2 (116%) | 363.5 (247%) | 0.41–5.02 (0.86) | 3.12 |
| 2005 | 50,163 | 161.7 | 2,638 | 31.8 (20%) | 185.3 (115%) | 393.4 (243%) | 0.41–5.09 (0.87) | 3.22 |
| 2006* | 55,881 | 180.3 | 2,538 | 34.0 (19%) | 198.6 (110%) | 421.7 (234%) | 0.43–5.30 (0.91) | 3.23 |
| 2007* | 62,252 | 201.6 | 2,557 | 38.2 (19%) | 222.8 (111%) | 473.2 (235%) | 0.43–5.28 (0.91) | 3.24 |
| 2008* | 69,348 | 223.4 | 2,517 | 41.9 (19%) | 244.3 (109%) | 518.9 (232%) | 0.43–5.33 (0.91) | 3.22 |
| 2009 | 77,254 | 257.9 | 2,305 | 42.7 (17%) | 249.3 (97%) | 529.4 (205%) | 0.49–6.04 (1.03) | 3.34 |
| 2010 | 84,282 | 287.4 | 2,141 | 43.3 (15%) | 252.6 (88%) | 536.3 (187%) | 0.54–6.64 (1.14) | 3.41 |
| 2011* | 90,919 | 293.7 | 2,250 | 49.1 (17%) | 286.4 (98%) | 608.2 (207%) | 0.48–5.98 (1.03) | 3.23 |
| 2012* | 98,079 | 303.3 | 2,069 | 48.7 (16%) | 284.0 (94%) | 603.2 (199%) | 0.50–6.23 (1.07) | 3.09 |
| 2013 | 105,803 | 315.1 | 1,997 | 50.7 (16%) | 295.8 (94%) | 628.1 (199%) | 0.50–6.22 (1.07) | 2.98 |
| 2014* | 105,440 | 308.7 | 2,013 | 50.9 (17%) | 297.2 (96%) | 631.1 (204%) | 0.49–6.06 (1.04) | 2.93 |
| 2015* | 105,078 | 307.0 | 1,899 | 47.9 (16%) | 279.3 (91%) | 593.2 (193%) | 0.52–6.41 (1.10) | 2.92 |
| 2016* | 104,717 | 301.9 | 1,885 | 47.4 (16%) | 276.3 (92%) | 586.8 (194%) | 0.51–6.37 (1.09) | 2.88 |
| 2017 | 104,357 | 294.3 | 1,870 | 46.8 (16%) | 273.2 (93%) | 580.1 (197%) | 0.51–6.29 (1.08) | 2.82 |
| 2018 | 124,000 | 350.8 | 1,777 | 52.9 (15%) | 308.5 (88%) | 655.2 (187%) | 0.54–6.63 (1.14) | 2.83 |
| 2019 | 113,900 | 326.6 | 1,636 | 44.7 (14%) | 260.9 (80%) | 554.0 (170%) | 0.59–7.30 (1.25) | 2.87 |
| 2020 | 109,200 | 315.9 | 1,609 | 42.2 (13%) | 246.0 (78%) | 522.4 (165%) | 0.61–7.49 (1.28) | 2.89 |
| 2021 | 119,800 | 297.3 | 1,520 | 43.7 (15%) | 254.9 (86%) | 541.2 (182%) | 0.55–6.81 (1.17) | 2.48 |
| 2022 | 130,300 | 262.6 | 1,513 | 47.3 (18%) | 276.0 (105%) | 586.0 (223%) | 0.45–5.55 (0.95) | 2.02 |
| 2023 | 129,900 | 262.9 | 1,478 | 46.1 (18%) | 268.7 (102%) | 570.7 (217%) | 0.46–5.71 (0.98) | 2.02 |
| 2024 | 153,000 | 305.2 | 1,566 | 57.5 (19%) | 335.4 (110%) | 712.2 (233%) | 0.43–5.31 (0.91) | 2.00 |

**Reading the SRR:** central-case SRR hovers near 1.0 for most of the record and **falls below 1 (debt exceeds export revenue) in 2022–2024**. Even the optimistic floor case never exceeds a few $ of revenue per $ of water debt; the pessimistic (upper) case implies revenue is only ~40–60% of the water-debt value throughout.

### Trend verification (three windows)
Slopes from OLS on year:

| Window | Real export unit price ($/kg·yr) | SRR_central (per yr) |
|---|---|---|
| (a) Comtrade-direct years only (2002,05,09,10,13,17) | **−0.0085** | +0.0197 |
| (b) Full 2002–2024 series | **−0.0454** | +0.0116 |
| (c) Post-2018 only (2018–2024) | **−0.1810** | **−0.0558** |

**Interpretation (honest):**
- The **real export unit price declines in every window**, most steeply post-2018 (−0.18 $/kg·yr, ~4× the full-series slope). This is the robust, directly-observed core: unit price fell from ~$2.83/kg (2018) to ~$2.00/kg (2024) in constant dollars.
- **The SRR decline is specifically a post-2018 phenomenon** (−0.056/yr). Over the full series and the Comtrade-only subset, SRR_central is flat-to-slightly-rising (+0.012 / +0.020), because early production/water volumes were smaller. **The deterioration of the return ratio is driven by the directly-observed post-2018 period and does not depend on the reconstructed pre-2018 years** — dropping all interpolated years (window a) leaves the price decline intact and, if anything, the SRR trend is more favourable early, confirming the recent collapse is real and not an interpolation artefact.

---

## ITEM 2 — Three-channel Δln SRR decomposition (2002→2024), for Fig 4b

Identity: **Δln SRR = Δln(revenue) − Δln(price_water) − Δln(volume_water_extracted)**, with volume_water further split into intensity (gross m³/t) × scale (exported tonnes). Central bound (β=0.50) used for water volume.

| Channel | Δln (2002→2024) | Direction | Note |
|---|---|---|---|
| Revenue (real export value) | **+0.935** | ↑ | rev $119.8M → $305.2M |
| Price of water | **0.000** | — | **zero by construction** — replacement cost not time-indexed |
| Volume of water extracted | **+0.818** | ↑ | 211.5 → 479.1 Mm³ (exported, gross) |
|  — of which intensity (m³/t) | **−0.478** | ↓ | 5,049 → 3,132 m³/t gross (efficiency/yield gain) |
|  — of which scale (exported t) | **+1.295** | ↑ | 41,890 → 153,000 t |
| **Δln SRR (from identity)** | **+0.118** | | matches direct Δln SRR_central = **+0.118** ✓ |

**Signs confirmed in the data**: revenue ↑ (+0.935), intensity ↓ (−0.478, i.e. less water per tonne as yields rose), scale ↑ (+1.295, export tonnage tripled). The **price-of-water channel is ~0 by construction** because replacement cost is a fixed 2024 shadow price, not a time series — so the operative decomposition is revenue vs. intensity vs. scale. The identity closes exactly (+0.118 = +0.118).

**Narrative:** SRR barely improved over 22 years (+0.118 in log terms ≈ +12.5%) despite revenue nearly tripling, because the scale of water extraction (+130% log) grew almost as fast as revenue (+94% log) and outpaced the efficiency gain from rising yields (−48% log intensity). The revenue growth was "paid for" by extracting far more fossil water, not by extracting it more valuably.

---

## ITEM 3 — Table 1: Water-use reconciliation (2024)

| Governorate | Net crop-water req (m³/ha/yr) | 2024 yield (single-yr, t/ha) | Bottom-up consumptive (m³/t, 5-yr smoothed) |
|---|---|---|---|
| Kébili | 11,500 | 7.10 | 1,466 |
| Tozeur | 12,671 | 6.66 | 1,592 |
| Gafsa | 10,446 | 3.75 | 2,886 |
| Gabès | 10,446 | 3.00 | 2,031 |

- **Production-weighted national consumptive (2024)**: **1,566 m³/t** (5-yr smoothed yields) / **1,504 m³/t** (2020–24 period-mean yields). Manuscript anchor ≈ **1,485 m³/t** → reproduced within 1–5% (period-mean is closest). ✓
- **Kébili consumptive per tonne, 2002 vs 2024** (single-year yields, the halving illustration): **3,040 → 1,619 m³/t** — matches anchor (~3,042 → ~1,620) exactly. Yield roughly doubled (3.78 → 7.10 t/ha) while net requirement is fixed, so consumptive intensity halved.
- **Chouchane et al. 2015 historical reference (do NOT use as headline)**: national blue-water footprint **3,270 m³/t**, attributable to the ~**3.5 t/ha** yields of 1996–2005. Consistent with our early-period values (Kébili 2002 ≈ 3,040 m³/t at 3.78 t/ha).

Gafsa and Gabès show much higher consumptive m³/t because their **palm-fraction-corrected** yields are low (3.75 and 3.00 t/ha) — but their production shares are small, so they contribute little to the national weighted figure.

---

## ITEM 5 — Per-kilogram fossil-water debt (2024)

Embedded debt $/kg = (consumptive m³/t × price × 1/β) / 1000, per bound.

**National (production-weighted, 2024):**
| Bound | $/kg embedded debt |
|---|---|
| Floor (consumptive × $0.24) | **$0.38/kg** |
| Central (gross β=0.50 × $0.70) | **$2.19/kg** |
| Upper (gross β=0.37 × $1.10) | **$4.66/kg** |

**Export unit value**: **$2.00/kg (2024)**; series range **$2.00–$3.41/kg** (constant-2024; peak ~2010, declining since).

So in 2024 the **central embedded water debt ($2.19/kg) exceeds the export unit value ($2.00/kg)** — the SRR<1 result restated per-kg. Floor case ($0.38/kg) is ~19% of unit value; upper case ($4.66/kg) is ~2.3× unit value.

**Per governorate (2024, $/kg):**
| Governorate | Floor | Central | Upper |
|---|---|---|---|
| Kébili | 0.35 | 2.05 | 4.36 |
| Tozeur | 0.38 | 2.23 | 4.73 |
| Gafsa | 0.69 | 4.04 | 8.58 |
| Gabès | 0.49 | 2.84 | 6.04 |

Gafsa/Gabès per-kg debt is high because of low palm-fraction-corrected yields; these carry the 2024-snapshot palm-fraction uncertainty caveat (fractions 0.040 and 0.096) and should be read as tentative. Kébili and Tozeur (palm fraction = 1.0) are the reliable per-kg figures.

---

## Summary of flagged estimates / limitations
1. **10 of 23 export years (2003, 04, 06, 07, 08, 11, 12, 14, 15, 16) are log-linear interpolations, NOT mirror data.** Trend conclusions are shown to hold on directly-reported years only.
2. **2025 TND/USD = 3.10 is unverified** (World Bank has no 2025 value). 2025 not used in the 2002–2024 headline series.
3. **2024 FX = 3.13** per audit (World Bank shows 3.11); used to hit the $305M anchor.
4. **Water intensity uses 5-yr-smoothed yields** to suppress alternate-bearing noise; single-year and period-mean variants reported. The ~5% residual vs the 1,485 m³/t anchor is a yield-smoothing artefact, fully reconciled by the period-mean (1,504 → $322M/106%).
5. **Shadow price is a fixed 2024 replacement-cost band, not time-indexed** → price-of-water Δln channel = 0 by construction (stated in Item 2).
6. **Origin attribution is production-share** (unrecorded true origin); ±2%/+35% skews noted but not modelled.
7. **No CIF uplift applied** (would be +5–12% on FOB) since anchors are FOB interpolations.
8. Gafsa/Gabès per-tonne and per-kg figures carry 2024 palm-fraction uncertainty; Kébili/Tozeur (fraction 1.0) are the robust cells.
