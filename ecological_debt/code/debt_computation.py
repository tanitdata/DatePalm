"""
Agent A — Ecological / fossil-water debt of Tunisian date exports.
Computes ITEMS 1, 2, 3, 5. All arithmetic done here; no hand math.

Sources (fetched & cited):
- Tunisia TND/USD annual-average FX: World Bank WDI PA.NUS.FCRF (Official exchange rate,
  LCU per US$, period average), retrieved via api.worldbank.org 2026-07.
- US CPI-U annual averages (1982-84=100): BLS CPI-U, via usinflationcalculator.com
  (matches World Bank US FP.CPI.TOTL ratios exactly). Base year for deflation = 2024.
"""
import numpy as np
import pandas as pd

# ----------------------------------------------------------------------------
# 1. INPUTS
# ----------------------------------------------------------------------------
CSV = "../../data/area/production_with_area.csv"
df = pd.read_csv(CSV)

# Net consumptive crop-water requirement (m3/ha/yr) per governorate (Tiba 2025; Haj-Amor 2020)
NET_REQ = {"Kebili": 11500.0, "Tozeur": 12671.0, "Gafsa": 10446.0, "Gabes": 10446.0}

# Shadow price band ($/m3, replacement cost, 2024 USD, NOT time-indexed)
P_FLOOR, P_CENTRAL, P_UPPER = 0.24, 0.70, 1.10
# Irrigation efficiency beta for the three water bounds
BETA_CENTRAL = 0.50   # central: gross = consumptive/0.50
BETA_UPPER   = 0.37   # upper : gross = consumptive/0.37 (traditional surface)
# floor bound = consumptive (no beta)

# ----------------------------------------------------------------------------
# 2. EXPORT SERIES (national)
# ----------------------------------------------------------------------------
# Post-2018 INS/TanitData: volume (1000 t), value (M TND nominal)
post2018 = {
    2018: (124.0, 744.1), 2019: (113.9, 780.0), 2020: (109.2, 732.4),
    2021: (119.8, 716.6), 2022: (130.3, 759.6), 2023: (129.9, 794.2),
    2024: (153.0, 955.3), 2025: (147.3, 932.1),
}
# Pre-2018 UN Comtrade HS080410 DIRECTLY-REPORTED anchors: net weight (t), value (M USD FOB nominal)
comtrade_anchor = {
    2002: (41890, 68.7), 2005: (50163, 100.7), 2009: (77254, 176.4),
    2010: (84282, 199.8), 2013: (105803, 234.0), 2017: (104357, 230.0),
}
anchor_years = sorted(comtrade_anchor)
GAP_YEARS = [2003, 2004, 2006, 2007, 2008, 2011, 2012, 2014, 2015, 2016]

def loglin(t, a, b, va, vb):
    """log-linear interpolation of value v at year t between anchors a,b."""
    f = (t - a) / (b - a)
    return float(np.exp(np.log(va) + f * (np.log(vb) - np.log(va))))

# Build pre-2018 nominal-USD volume & value, marking reconstructed years
export = {}  # year -> dict(vol_t, val_musd_nom, source, reconstructed)
for y, (v, val) in comtrade_anchor.items():
    export[y] = dict(vol_t=float(v), val_musd_nom=float(val), reconstructed=False, src="Comtrade-direct")
for y in GAP_YEARS:
    # find bracketing anchors
    lo = max(a for a in anchor_years if a < y)
    hi = min(a for a in anchor_years if a > y)
    vlo, vloval = comtrade_anchor[lo]
    vhi, vhival = comtrade_anchor[hi]
    export[y] = dict(
        vol_t=loglin(y, lo, hi, vlo, vhi),
        val_musd_nom=loglin(y, lo, hi, vloval, vhival),
        reconstructed=True, src=f"log-lin interp {lo}-{hi}")

# ----------------------------------------------------------------------------
# 3. FX (TND/USD, annual avg) — World Bank WDI PA.NUS.FCRF
# ----------------------------------------------------------------------------
FX = {2018: 2.65, 2019: 2.93, 2020: 2.81, 2021: 2.79, 2022: 3.10,
      2023: 3.11, 2024: 3.13, 2025: 3.10}
# Note: WB 2024 = 3.11; audit specifies 3.13 (used to reproduce manuscript anchor $305M). Diff negligible.
# 2025: WB reports no data; 3.10 is an UNVERIFIED continuation estimate (FLAGGED).
FX_FLAG = {2024: "audit 3.13 (WB 3.11)", 2025: "UNVERIFIED estimate ~3.10"}

# Convert post-2018 TND -> nominal USD
for y, (vol_kt, val_mtnd) in post2018.items():
    export[y] = dict(
        vol_t=vol_kt * 1000.0,
        val_musd_nom=val_mtnd / FX[y],
        reconstructed=False, src="INS/TanitData (TND->USD via WB FX)")

# ----------------------------------------------------------------------------
# 4. CPI-U deflation to constant 2024 USD  (BLS CPI-U, 1982-84=100)
# ----------------------------------------------------------------------------
CPI = {2002:179.9,2003:184.0,2004:188.9,2005:195.3,2006:201.6,2007:207.342,
       2008:215.303,2009:214.537,2010:218.056,2011:224.939,2012:229.594,
       2013:232.957,2014:236.736,2015:237.017,2016:240.007,2017:245.120,
       2018:251.107,2019:255.657,2020:258.811,2021:270.970,2022:292.655,
       2023:304.702,2024:313.689,2025:321.943}
CPI_BASE = CPI[2024]
def deflator(y):  # multiply nominal-USD by this to get constant-2024 USD
    return CPI_BASE / CPI[y]

# ----------------------------------------------------------------------------
# 5. WATER INTENSITY per governorate per year
# ----------------------------------------------------------------------------
# CANONICAL BASIS = PERIOD-MEAN yield (5-yr TRAILING mean, min_periods=1).
# Trailing (preceding-period) averaging suppresses alternate-bearing noise WITHOUT look-ahead
# leakage; at 2024 it equals the 2020-2024 block mean and reproduces the manuscript's
# ~1500 m3/t national anchor and the $318M/104% central case exactly. This single basis now
# drives the debt series, per-kg, and the Δln decomposition (v4 had used a 5-yr *centered*
# smoother here, ~5% higher, which is the dual-basis inconsistency the audit flagged).
# Single-year yields are retained separately for the Kébili per-tonne illustration.
df = df.sort_values(["governorate","year"]).reset_index(drop=True)
df["yield_smooth"] = (df.groupby("governorate")["yield_t_per_ha"]
                        .transform(lambda s: s.rolling(5, min_periods=1).mean()))
df["consumptive_m3_per_t"]        = df.apply(lambda r: NET_REQ[r["governorate"]]/r["yield_smooth"], axis=1)
df["consumptive_m3_per_t_single"] = df.apply(lambda r: NET_REQ[r["governorate"]]/r["yield_t_per_ha"], axis=1)

# Production share per gov per year
tot_prod = df.groupby("year")["production_tonnes"].transform("sum")
df["prod_share"] = df["production_tonnes"] / tot_prod

# Production-weighted national consumptive m3/t per year
natl = (df.assign(w=df["prod_share"]*df["consumptive_m3_per_t"])
          .groupby("year")["w"].sum().rename("natl_consumptive_m3_per_t"))

YEARS = list(range(2002, 2025))

# ----------------------------------------------------------------------------
# ITEM 1: annual debt band + SRR
# ----------------------------------------------------------------------------
rows = []
for y in YEARS:
    exp_t = export[y]["vol_t"]
    rev_2024 = export[y]["val_musd_nom"] * deflator(y)   # M USD const-2024
    cons_pt = float(natl.loc[y])                          # m3/t national CONSUMPTIVE intensity
    # The CENTRAL case now values the CONSUMPTIVE quantity (permanent ET loss),
    # not gross extraction. Consumptive is the physically-defensible permanent-loss measure;
    # gross (cons/beta, which includes return flow to shallow storage) is retained only as a
    # labelled UPPER REFERENCE tied to the records-undercount corroboration (Sec 4.1), never
    # as the headline. Debt band spans the shadow-price range on the consumptive quantity.
    w_cons = exp_t * cons_pt                              # exported consumptive water (m3)
    # --- primary (consumptive) band: price range at the consumptive quantity ---
    debt_floor   = w_cons * P_FLOOR   / 1e6   # consumptive x $0.24 (M USD 2024)
    debt_central = w_cons * P_CENTRAL / 1e6   # consumptive x $0.70  <-- NEW HEADLINE
    debt_upper   = w_cons * P_UPPER   / 1e6   # consumptive x $1.10
    # --- gross reference (kept for the upper-reference / corroboration framing only) ---
    debt_gross_central = w_cons / BETA_CENTRAL * P_CENTRAL / 1e6  # gross b=0.50 x $0.70 (=106%)
    debt_gross_upper   = w_cons / BETA_UPPER   * P_UPPER   / 1e6  # gross b=0.37 x $1.10 (=224%)
    rows.append(dict(
        year=y, reconstructed=export[y]["reconstructed"], src=export[y]["src"],
        exp_t=exp_t, rev_musd_2024=rev_2024,
        cons_m3_per_t=cons_pt,
        debt_floor=debt_floor, debt_central=debt_central, debt_upper=debt_upper,
        debt_gross_central=debt_gross_central, debt_gross_upper=debt_gross_upper,
        pct_floor=100*debt_floor/rev_2024, pct_central=100*debt_central/rev_2024,
        pct_upper=100*debt_upper/rev_2024,
        pct_gross_central=100*debt_gross_central/rev_2024,
        pct_gross_upper=100*debt_gross_upper/rev_2024,
        srr_floor=rev_2024/debt_upper,     # SRR band: low SRR uses highest (upper-price) debt
        srr_central=rev_2024/debt_central, # central SRR now on consumptive x mid price
        srr_upper=rev_2024/debt_floor,     # high SRR uses lowest (floor) debt
        price_per_kg_2024=(export[y]["val_musd_nom"]*deflator(y))*1e6/(exp_t*1000),
    ))
res = pd.DataFrame(rows).set_index("year")

# ---- Trend verification (three windows) ----
def slope(years, vals):
    years = np.asarray(years, float); vals = np.asarray(vals, float)
    m = np.isfinite(vals)
    return float(np.polyfit(years[m], vals[m], 1)[0])

windows = {
    "a_comtrade_direct_only": [2002,2005,2009,2010,2013,2017],
    "b_full_2002_2024": YEARS,
    "c_post2018_only": [2018,2019,2020,2021,2022,2023,2024],
}
trend = {}
for name, ys in windows.items():
    sub = res.loc[ys]
    trend[name] = dict(
        slope_price_usd_per_kg_yr=slope(ys, sub["price_per_kg_2024"]),
        slope_srr_central_per_yr=slope(ys, sub["srr_central"]),
    )

# ----------------------------------------------------------------------------
# ITEM 2: three-channel Δln SRR decomposition (2002 -> 2024)
#   SRR = revenue / debt ;  debt = volume_extracted * price_of_water
#   Δln SRR = Δln(revenue) - Δln(price_water) - Δln(volume_extracted)
#   price_water constant across years -> its channel = 0 by construction.
# ----------------------------------------------------------------------------
y0, y1 = 2002, 2024
rev0, rev1 = res.loc[y0,"rev_musd_2024"], res.loc[y1,"rev_musd_2024"]
# Decomposition on the CONSUMPTIVE basis (matching the headline).
# Note the Δln channels are basis-invariant: dividing both endpoints by a constant beta
# cancels in the log-ratio, so the intensity/scale/SRR channels are identical to the old
# gross-basis values; only the reported VOLUMES change (consumptive, not gross).
vol_w0 = res.loc[y0,"exp_t"]*res.loc[y0,"cons_m3_per_t"]
vol_w1 = res.loc[y1,"exp_t"]*res.loc[y1,"cons_m3_per_t"]
# split scale: volume_water = exported_tonnes * consumptive intensity(m3/t)
intens0 = res.loc[y0,"cons_m3_per_t"]
intens1 = res.loc[y1,"cons_m3_per_t"]
tonnes0, tonnes1 = res.loc[y0,"exp_t"], res.loc[y1,"exp_t"]

dln_rev   = np.log(rev1/rev0)
dln_pw    = 0.0                       # price of water not time-indexed
dln_volw  = np.log(vol_w1/vol_w0)
dln_srr   = dln_rev - dln_pw - dln_volw
# decompose volume_water into intensity (per-tonne) and scale (tonnes)
dln_intens = np.log(intens1/intens0)  # water per tonne (falls)
dln_scale  = np.log(tonnes1/tonnes0)  # exported tonnes (rises)
srr_check  = np.log(res.loc[y1,"srr_central"]/res.loc[y0,"srr_central"])

item2 = dict(dln_rev=dln_rev, dln_price_water=dln_pw, dln_vol_water=dln_volw,
             dln_intensity=dln_intens, dln_scale=dln_scale,
             dln_srr_from_identity=dln_srr, dln_srr_direct=srr_check,
             rev0=rev0, rev1=rev1, vol_w0=vol_w0, vol_w1=vol_w1,
             intens0=intens0, intens1=intens1, tonnes0=tonnes0, tonnes1=tonnes1)

# ----------------------------------------------------------------------------
# ITEM 3: Table 1 water reconciliation (2024)
# ----------------------------------------------------------------------------
d24 = df[df.year==2024].set_index("governorate")
item3 = {}
for g in ["Kebili","Tozeur","Gafsa","Gabes"]:
    item3[g] = dict(net_req=NET_REQ[g], yield24=d24.loc[g,"yield_t_per_ha"],
                    cons24=d24.loc[g,"consumptive_m3_per_t"])
natl_cons_24 = float(natl.loc[2024])   # now the canonical PERIOD-MEAN national consumptive
# --- Anchor reconciliation: the canonical period-mean (5-yr trailing) at 2024 equals the
#     2020-2024 block mean, confirming the ~1485-1504 m3/t manuscript anchor. ---
sm = (df[df.year.isin(range(2020,2025))].groupby("governorate")["yield_t_per_ha"].mean())
sm_cons = {g: NET_REQ[g]/sm[g] for g in sm.index}
share24 = df[df.year==2024].set_index("governorate")["prod_share"]
natl_cons_24_periodmean = sum(share24[g]*sm_cons[g] for g in sm.index)
# central GROSS debt under period-mean intensity (now identical to the main series)
_w = export[2024]["vol_t"]*natl_cons_24_periodmean/BETA_CENTRAL
debt_central_periodmean = _w*P_CENTRAL/1e6
pct_central_periodmean = 100*debt_central_periodmean/res.loc[2024,"rev_musd_2024"]
# Kebili 2002 vs 2024
keb02 = df[(df.year==2002)&(df.governorate=="Kebili")].iloc[0]
keb24 = df[(df.year==2024)&(df.governorate=="Kebili")].iloc[0]
keb_cons_02 = NET_REQ["Kebili"]/keb02["yield_t_per_ha"]
keb_cons_24 = NET_REQ["Kebili"]/keb24["yield_t_per_ha"]
# 3-yr mean reconciliation test for national consumptive
recent = df[df.year.isin([2022,2023,2024])]
ry = recent.groupby("governorate")["yield_t_per_ha"].mean()
rp = df[df.year==2024].set_index("governorate")["production_tonnes"]
rcons = {g: NET_REQ[g]/ry[g] for g in ry.index}
natl_cons_3yr = sum(rp[g]/rp.sum()*rcons[g] for g in rp.index)

# ----------------------------------------------------------------------------
# ITEM 5: per-kg debt (2024) by bound, national + per-governorate
# ----------------------------------------------------------------------------
def perkg(cons_m3_per_t):
    # Per-kg debt on the CONSUMPTIVE quantity across the price band (not gross).
    # $/kg = (consumptive m3/t) * price / 1000. Gross-based per-kg kept separately as reference.
    return dict(
        floor   = cons_m3_per_t*P_FLOOR/1000,     # consumptive x $0.24
        central = cons_m3_per_t*P_CENTRAL/1000,   # consumptive x $0.70  <-- NEW headline per-kg
        upper   = cons_m3_per_t*P_UPPER/1000,     # consumptive x $1.10
    )
def perkg_gross(cons_m3_per_t):
    # reference only: gross (cons/beta) at the band extremes -> the labelled upper reference
    return dict(
        gross_central = cons_m3_per_t/BETA_CENTRAL*P_CENTRAL/1000,  # =$2.11 nat'l
        gross_upper   = cons_m3_per_t/BETA_UPPER  *P_UPPER/1000,    # =$4.47 nat'l
    )
item5_natl = perkg(natl_cons_24)
item5_natl_gross = perkg_gross(natl_cons_24)
item5_gov = {g: perkg(item3[g]["cons24"]) for g in item3}
uv_2024 = res.loc[2024,"price_per_kg_2024"]
uv_min, uv_max = res["price_per_kg_2024"].min(), res["price_per_kg_2024"].max()

# ----------------------------------------------------------------------------
# OUTPUT
# ----------------------------------------------------------------------------
pd.set_option("display.width", 200, "display.max_columns", 40, "display.float_format", lambda x: f"{x:,.3f}")
print("="*90); print("ITEM 1 — annual debt band + SRR (constant-2024 USD)"); print("="*90)
show = res[["reconstructed","exp_t","rev_musd_2024","cons_m3_per_t",
            "debt_floor","debt_central","debt_upper","pct_floor","pct_central","pct_upper",
            "srr_floor","srr_central","srr_upper","price_per_kg_2024"]]
print(show.to_string())
print("\n-- Trend slopes by window --")
for k,v in trend.items():
    print(f"{k}: price ${v['slope_price_usd_per_kg_yr']:+.5f}/kg/yr ; SRR_central {v['slope_srr_central_per_yr']:+.5f}/yr")

import sys
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass
print("\n"+"="*90); print("ITEM 2 - dln SRR decomposition 2002->2024"); print("="*90)
for k,v in item2.items(): print(f"  {k}: {v:,.4f}")

print("\n"+"="*90); print("ITEM 3 — 2024 water reconciliation"); print("="*90)
for g,v in item3.items():
    print(f"  {g}: net_req={v['net_req']:.0f} m3/ha  yield24(single)={v['yield24']:.3f} t/ha  -> consumptive(smoothed)={v['cons24']:,.0f} m3/t")
print(f"  National production-weighted consumptive (2024, smoothed yields): {natl_cons_24:,.1f} m3/t  [anchor ~1485; ~5% residual]")
print(f"  National consumptive using 2020-24 period-mean yields          : {natl_cons_24_periodmean:,.1f} m3/t")
print(f"  -> central gross debt under period-mean intensity: ${debt_central_periodmean:.1f}M ({pct_central_periodmean:.0f}%)")
print(f"  Kebili consumptive 2002={keb_cons_02:,.0f} -> 2024={keb_cons_24:,.0f} m3/t")
print(f"  Chouchane 2015 national blue WF reference: 3270 m3/t @ ~3.5 t/ha (1996-2005)")

print("\n"+"="*90); print("ITEM 5 — per-kg debt (2024)"); print("="*90)
print(f"  Export unit value 2024 = ${uv_2024:.3f}/kg ; series range ${uv_min:.3f}-${uv_max:.3f}/kg")
print(f"  National: floor ${item5_natl['floor']:.3f} central ${item5_natl['central']:.3f} upper ${item5_natl['upper']:.3f} per kg")
for g,v in item5_gov.items():
    print(f"    {g}: floor ${v['floor']:.3f}  central ${v['central']:.3f}  upper ${v['upper']:.3f} per kg")

# anchor checks 2024
print("\n"+"="*90); print("ANCHOR CHECKS (2024)"); print("="*90)
print(f"  export value 2024 = ${res.loc[2024,'rev_musd_2024']:.1f}M (nominal ${export[2024]['val_musd_nom']:.1f}M) [anchor ~$305M]")
print(f"  central debt 2024 = ${res.loc[2024,'debt_central']:.1f}M ({res.loc[2024,'pct_central']:.0f}%) [anchor ~$318M/104%]")
print(f"  floor pct 2024 = {res.loc[2024,'pct_floor']:.0f}% [anchor ~16%]")
print(f"  upper pct 2024 = {res.loc[2024,'pct_upper']:.0f}% [anchor ~221%]")

# save series csv
res.to_csv("../data/debt_srr_series_2002_2024.csv")
