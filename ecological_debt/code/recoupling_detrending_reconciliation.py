"""
Agent B — reconciliation follow-up.
1. WITHIN-WINDOW linear detrend rolling index + HAC slope + block bootstrap.
2. Per-window bootstrap bands (|r| percentiles) for full-window-linear AND within-window.
3. Confirm n_eff (autocorrelation-adjusted effective sample size).
"""
import numpy as np
import pandas as pd
import statsmodels.api as sm

rng = np.random.default_rng(20260706)

CSV = "../../data/compiled/annual_enriched_with_yield_ha.csv"
GOVS = ["Tozeur", "Kebili", "Gafsa", "Gabes"]
WIN = 10
VPD = "VPD_kPa_fruit_dev_mean"

df = pd.read_csv(CSV)

def res_lin(x, y):
    return np.asarray(sm.OLS(y, sm.add_constant(x)).fit().resid)

def gov_arrays(g):
    s = df[df.governorate == g].sort_values("year")
    return (s.year.values.astype(float),
            s[VPD].values.astype(float),
            s.yield_t_per_ha.values.astype(float))

# ---------- rolling series builders ----------
def rolling_fullwindow(g):
    yr, v, y = gov_arrays(g)
    vr = res_lin(yr, v); yr2 = res_lin(yr, y)   # detrend once over full window
    out = []
    for i in range(len(yr) - WIN + 1):
        a = vr[i:i+WIN]; b = yr2[i:i+WIN]
        out.append((yr[i:i+WIN].mean(), abs(np.corrcoef(a, b)[0, 1])))
    return pd.DataFrame(out, columns=["cy", "absr"])

def rolling_withinwindow(g):
    yr, v, y = gov_arrays(g)
    out = []
    for i in range(len(yr) - WIN + 1):
        wyr = yr[i:i+WIN]; wv = v[i:i+WIN]; wy = y[i:i+WIN]
        a = res_lin(wyr, wv); b = res_lin(wyr, wy)  # detrend using ONLY this window
        out.append((wyr.mean(), abs(np.corrcoef(a, b)[0, 1])))
    return pd.DataFrame(out, columns=["cy", "absr"])

def hac_slope(x, y, maxlags=WIN-1):
    m = sm.OLS(y, sm.add_constant(x)).fit(cov_type="HAC", cov_kwds={"maxlags": maxlags})
    return m.params[1], m.bse[1], m.pvalues[1], m.df_resid, m

def n_eff(m):
    e = np.asarray(m.resid); rho = np.corrcoef(e[:-1], e[1:])[0, 1]
    n = len(e)
    return rho, n * (1 - rho) / (1 + rho)

def block_boot_slope(x, y, block=WIN, reps=5000):
    n = len(x); x = np.asarray(x); y = np.asarray(y)
    nb = int(np.ceil(n / block)); smax = n - block + 1
    sl = []
    for _ in range(reps):
        idx = []
        for _b in range(nb):
            s0 = rng.integers(0, smax); idx.extend(range(s0, s0+block))
        idx = np.array(idx[:n]); xs = x[idx]; ys = y[idx]
        if np.std(xs) == 0: continue
        sl.append(np.polyfit(xs, ys, 1)[0])
    sl = np.array(sl)
    return np.percentile(sl, 2.5), np.percentile(sl, 97.5), sl.mean()

# ---------- per-window bootstrap bands ----------
def window_bands_fullwindow(g, reps=2000):
    yr, v, y = gov_arrays(g)
    vr = res_lin(yr, v); yr2 = res_lin(yr, y)
    rows = []
    for i in range(len(yr) - WIN + 1):
        a = vr[i:i+WIN]; b = yr2[i:i+WIN]; cy = yr[i:i+WIN].mean()
        boots = []
        for _ in range(reps):
            k = rng.integers(0, WIN, WIN)
            aa = a[k]; bb = b[k]
            if np.std(aa) == 0 or np.std(bb) == 0: continue
            boots.append(abs(np.corrcoef(aa, bb)[0, 1]))
        boots = np.array(boots)
        rows.append((cy, abs(np.corrcoef(a, b)[0, 1]),
                     np.percentile(boots, 2.5), np.percentile(boots, 50), np.percentile(boots, 97.5)))
    return pd.DataFrame(rows, columns=["cy", "absr_point", "lo", "med", "hi"])

def window_bands_withinwindow(g, reps=2000):
    yr, v, y = gov_arrays(g)
    rows = []
    for i in range(len(yr) - WIN + 1):
        wyr = yr[i:i+WIN]; wv = v[i:i+WIN]; wy = y[i:i+WIN]; cy = wyr.mean()
        a = res_lin(wyr, wv); b = res_lin(wyr, wy)
        pt = abs(np.corrcoef(a, b)[0, 1])
        boots = []
        for _ in range(reps):
            k = rng.integers(0, WIN, WIN)
            syr = wyr[k]; sv = wv[k]; sy = wy[k]
            if np.std(syr) == 0: continue
            aa = res_lin(syr, sv); bb = res_lin(syr, sy)
            if np.std(aa) == 0 or np.std(bb) == 0: continue
            boots.append(abs(np.corrcoef(aa, bb)[0, 1]))
        boots = np.array(boots)
        rows.append((cy, pt, np.percentile(boots, 2.5), np.percentile(boots, 50), np.percentile(boots, 97.5)))
    return pd.DataFrame(rows, columns=["cy", "absr_point", "lo", "med", "hi"])

# ================= RUN =================
print("#### DELIVERABLE 1: WITHIN-WINDOW rolling index, HAC slope + block boot + n_eff")
man = {"Tozeur": (0.046, "0.011"), "Kebili": (0.031, "<0.001"),
       "Gafsa": (0.045, "<0.001"), "Gabes": (0.011, "0.30")}
print(f"{'Gov':8} {'ww_slope':>9} {'ww_SE':>7} {'ww_p':>10} {'boot95CI':>22} {'rho':>6} {'n_eff':>6} | {'fw_slope':>9} {'fw_p':>10} | man")
for g in GOVS:
    rww = rolling_withinwindow(g)
    sww, seww, pww, dfw, mww = hac_slope(rww.cy.values, rww.absr.values)
    lo, hi, bm = block_boot_slope(rww.cy.values, rww.absr.values)
    rho, ne = n_eff(mww)
    rfw = rolling_fullwindow(g)
    sfw, sefw, pfw, dff, mfw = hac_slope(rfw.cy.values, rfw.absr.values)
    print(f"{g:8} {sww:+9.4f} {seww:7.4f} {pww:10.4g} [{lo:+.4f},{hi:+.4f}]      {rho:+6.3f} {ne:6.1f} | {sfw:+9.4f} {pfw:10.4g} | {man[g][0]:+.3f} p={man[g][1]}")
    print(f"         within-window rolling |r| series: " + ", ".join(f"{c:.1f}:{a:.3f}" for c,a in zip(rww.cy, rww.absr)))

print("\n#### n_eff for FULL-WINDOW spec (confirm prior report)")
for g in GOVS:
    rfw = rolling_fullwindow(g)
    _,_,_,_, mfw = hac_slope(rfw.cy.values, rfw.absr.values)
    rho, ne = n_eff(mfw)
    print(f"  {g:8} rho={rho:+.3f} n_eff={ne:.1f}")

print("\n#### DELIVERABLE 2a: per-window bootstrap bands — FULL-WINDOW linear")
for g in GOVS:
    b = window_bands_fullwindow(g)
    print(f"\n {g}:")
    for _, r in b.iterrows():
        print(f"   {r.cy:.1f}  point={r.absr_point:.3f}  med={r.med:.3f}  [{r.lo:.3f}, {r.hi:.3f}]")

print("\n#### DELIVERABLE 2b: per-window bootstrap bands — WITHIN-WINDOW linear")
for g in GOVS:
    b = window_bands_withinwindow(g)
    print(f"\n {g}:")
    for _, r in b.iterrows():
        print(f"   {r.cy:.1f}  point={r.absr_point:.3f}  med={r.med:.3f}  [{r.lo:.3f}, {r.hi:.3f}]")
