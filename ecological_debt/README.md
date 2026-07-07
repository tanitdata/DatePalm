# Fossil-water debt of agricultural exports

Data and code for the second study built on the DatePalm dataset:

**"The fossil-water debt of agricultural exports: satellite gravimetry and a
climate–yield re-coupling index, demonstrated for Tunisian dates."**

This study extends the companion decoupling paper (see the repository root
[README](../README.md)) from *monitoring* aquifer degradation to *pricing* the
fossil-water debt embedded in the exported crop. It reuses the shared DatePalm
data spine — satellite-derived area, GRACE terrestrial-water-storage, ONAGRI
production, and the climate–yield re-coupling index — and adds a valuation layer.

## Contents

```
ecological_debt/
├── data/
│   └── debt_srr_series_2002_2024.csv   ← annual debt band + Sovereign Return Ratio (all scenarios)
├── code/
│   ├── debt_computation.py                       ← bounded footprint, debt band, SRR, log-decomposition
│   ├── debt_computation_results.md               ← reproduced headline values, per-kg, decomposition
│   ├── recoupling_index.py                       ← rolling |r|(VPD, yield/ha) index + HAC/bootstrap
│   ├── recoupling_index_results.md               ← per-governorate index statistics
│   ├── recoupling_detrending_reconciliation.py   ← within-window vs full-window detrending gate
│   └── recoupling_reconciliation.md              ← detrending-specification reconciliation (Supp. Table S2)
└── figures/
    ├── fig1_study_area.pdf … fig7_destination_flow.pdf   ← the seven manuscript figures
    └── make_figures.py                                    ← regenerates Figs 4–6 from the debt series
```

## Inputs

The debt and re-coupling scripts read the shared compiled tables in the
repository-root `data/` folder (`data/compiled/annual_enriched_with_yield_ha.csv`,
`data/area/production_with_area.csv`); no data is duplicated here. Only the
computed debt/SRR series (`data/debt_srr_series_2002_2024.csv`) is specific to
this study.

## Water-quantity basis

The headline prices the **consumptive** water requirement (permanent
evapotranspiration loss) as the secure floor; gross extraction (consumptive ÷ β)
is carried only as a labelled upper reference. Every scenario — floor, central,
high-price, gross reference, gross adverse, and the boxed historical footprint —
is in `data/debt_srr_series_2002_2024.csv` and reproduced in
`code/debt_computation_results.md`.

## Reproduce

1. From `ecological_debt/code/`: run `debt_computation.py` to regenerate the
   debt/SRR series, then `recoupling_index.py` and
   `recoupling_detrending_reconciliation.py` for the re-coupling statistics.
2. From `ecological_debt/figures/`: run `make_figures.py` to regenerate
   Figs 4–6 from the debt series.

Requires Python 3.10+ with `pandas`, `numpy`, `scipy`, `statsmodels`, `matplotlib`.

## Citation

Cite the fossil-water-debt article (details in the repository-root README once
assigned) and this archived record. The companion decoupling paper is Gasmi et
al. (2026), *Agricultural Water Management* 333, 110557,
[doi:10.1016/j.agwat.2026.110557](https://doi.org/10.1016/j.agwat.2026.110557).
