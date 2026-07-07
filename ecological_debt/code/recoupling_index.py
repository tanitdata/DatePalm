"""
Agent B — Re-coupling index recomputation + robustness gate.
Primary anomaly: LINEAR detrending (per-gov OLS on year, full 2002-2024 window).
Target: yield_t_per_ha ; water-demand var: VPD_kPa_fruit_dev_mean (primary), VPD_kPa_mean (sensitivity).
All outputs printed; a markdown report is written separately.
"""
import numpy as np
import pandas as pd
import statsmodels.api as sm

rng = np.random.default_rng(20260706)

CSV = "../../data/compiled/annual_enriched_with_yield_ha.csv"
GOVS = ["Tozeur", "Kebili", "Gafsa", "Gabes"]
WIN = 10
BREAK = 2012  # early <= 2012, late >= 2013

df = pd.read_csv(CSV)

def resid_linear(x, y):
    """residuals of y ~ x (OLS with intercept)."""
    X = sm.add_constant(x)
    m = sm.OLS(y, X).fit()
    return np.asarray(m.resid)

def resid_quad(x, y):
    X = np.column_stack([np.ones_like(x), x, x**2])
    m = sm.OLS(y, X).fit()
    return np.asarray(m.resid)

def resid_firstdiff(y):
    """first differences (returns array shorter by 1)."""
    return np.diff(y)

def detrend_gov(sub, vpd_col, method="linear"):
    """Return DataFrame year, vpd_res, yield_res for a governorate."""
    sub = sub.sort_values("year").reset_index(drop=True)
    yr = sub["year"].values.astype(float)
    y = sub["yield_t_per_ha"].values.astype(float)
    v = sub[vpd_col].values.astype(float)
    if method == "linear":
        return pd.DataFrame({"year": yr, "vpd": resid_linear(yr, v), "yld": resid_linear(yr, y)})
    if method == "quad":
        return pd.DataFrame({"year": yr, "vpd": resid_quad(yr, v), "yld": resid_quad(yr, y)})
    if method == "fd":
        return pd.DataFrame({"year": yr[1:], "vpd": resid_firstdiff(v), "yld": resid_firstdiff(y)})
    raise ValueError(method)

def rolling_absr(dd, win=WIN):
    """rolling |r| over consecutive win-year windows. Returns (centre_year, absr)."""
    dd = dd.sort_values("year").reset_index(drop=True)
    out = []
    n = len(dd)
    for i in range(n - win + 1):
        w = dd.iloc[i:i+win]
        r = np.corrcoef(w["vpd"], w["yld"])[0, 1]
        cy = w["year"].mean()
        out.append((cy, abs(r), r))
    return pd.DataFrame(out, columns=["centre_year", "absr", "r"])

def hac_slope(x, y, maxlags=WIN-1):
    X = sm.add_constant(x)
    m = sm.OLS(y, X).fit(cov_type="HAC", cov_kwds={"maxlags": maxlags})
    slope = m.params[1]
    se = m.bse[1]
    p = m.pvalues[1]
    edf = m.df_resid  # residual df
    return slope, se, p, edf, m

def block_bootstrap_slope(x, y, block=WIN, reps=5000):
    """Block bootstrap of the slope. Resample contiguous blocks of the (x,y) pairs
    to preserve within-block autocorrelation, then refit slope. Returns 95% CI."""
    n = len(x)
    x = np.asarray(x); y = np.asarray(y)
    nblocks = int(np.ceil(n / block))
    slopes = []
    starts_max = n - block + 1
    for _ in range(reps):
        idx = []
        for _b in range(nblocks):
            s = rng.integers(0, starts_max)
            idx.extend(range(s, s+block))
        idx = np.array(idx[:n])
        xs = x[idx]; ys = y[idx]
        # need variance in xs
        if np.std(xs) == 0:
            continue
        b = np.polyfit(xs, ys, 1)[0]
        slopes.append(b)
    slopes = np.array(slopes)
    return np.percentile(slopes, 2.5), np.percentile(slopes, 97.5), slopes.mean()

def two_period_dabsr(sub, vpd_col, method):
    """two-period Delta|r|: |r_late| - |r_early|, break at 2012."""
    dd = detrend_gov(sub, vpd_col, method=method)
    early = dd[dd["year"] <= BREAK]
    late = dd[dd["year"] > BREAK]
    r_e = np.corrcoef(early["vpd"], early["yld"])[0, 1]
    r_l = np.corrcoef(late["vpd"], late["yld"])[0, 1]
    return r_e, r_l, abs(r_l) - abs(r_e)

results = {}
for vpd_col, tag in [("VPD_kPa_fruit_dev_mean", "fruit_dev"), ("VPD_kPa_mean", "annual")]:
    results[tag] = {}
    for g in GOVS:
        sub = df[df["governorate"] == g]
        # DELIVERABLE 1: rolling |r| under LINEAR detrend
        dd_lin = detrend_gov(sub, vpd_col, "linear")
        roll = rolling_absr(dd_lin, WIN)
        # DELIVERABLE 2a: HAC slope of rolling |r| vs centre year
        slope, se, p, edf, _ = hac_slope(roll["centre_year"].values, roll["absr"].values)
        # 2b: block bootstrap
        lo, hi, bmean = block_bootstrap_slope(roll["centre_year"].values, roll["absr"].values,
                                              block=WIN, reps=5000)
        # 2c: two-period linear + first-difference (leakage-free)
        re_lin, rl_lin, d_lin = two_period_dabsr(sub, vpd_col, "linear")
        re_fd, rl_fd, d_fd = two_period_dabsr(sub, vpd_col, "fd")
        # 2d: quadratic
        re_q, rl_q, d_q = two_period_dabsr(sub, vpd_col, "quad")
        results[tag][g] = dict(
            roll=roll, slope=slope, se=se, p=p, edf=edf,
            boot_lo=lo, boot_hi=hi, boot_mean=bmean,
            re_lin=re_lin, rl_lin=rl_lin, d_lin=d_lin,
            re_fd=re_fd, rl_fd=rl_fd, d_fd=d_fd,
            re_q=re_q, rl_q=rl_q, d_q=d_q,
        )

# ---- print summary ----
for tag in ["fruit_dev", "annual"]:
    print("="*70)
    print(f"VPD variable: {tag}")
    print("="*70)
    for g in GOVS:
        r = results[tag][g]
        print(f"\n--- {g} ---")
        print("Rolling |r| (centre_year: absr [signed r]):")
        for _, row in r["roll"].iterrows():
            print(f"   {row['centre_year']:.1f}: |r|={row['absr']:.3f}  (r={row['r']:+.3f})")
        print(f"HAC slope = {r['slope']:+.4f}/yr  SE={r['se']:.4f}  p={r['p']:.4g}  resid_df={r['edf']:.0f}")
        print(f"Block-bootstrap slope 95% CI = [{r['boot_lo']:+.4f}, {r['boot_hi']:+.4f}] (mean {r['boot_mean']:+.4f})")
        print(f"Two-period Delta|r| LINEAR : r_e={r['re_lin']:+.3f} r_l={r['rl_lin']:+.3f}  D|r|={r['d_lin']:+.3f}")
        print(f"Two-period Delta|r| FIRSTDIFF: r_e={r['re_fd']:+.3f} r_l={r['rl_fd']:+.3f}  D|r|={r['d_fd']:+.3f}")
        print(f"Two-period Delta|r| QUADRATIC: r_e={r['re_q']:+.3f} r_l={r['rl_q']:+.3f}  D|r|={r['d_q']:+.3f}")

# save results object for the report builder
import pickle
with open("recoupling_results.pkl", "wb") as f:
    pickle.dump(results, f)
print("\n[saved pickle]")
