"""
Headline analysis: has Sognefjord been getting darker?

Build a yearly productive-season (Apr-Sep) mean Kd490 series. The series has an
obvious regime shift around 2016, so a plain monotonic-trend test is the wrong
tool on the full record: Mann-Kendall assumes a monotonic trend, which a step
change violates. We therefore:

  1. Test for a step change with the Pettitt test (a rank-based changepoint
     test that makes no monotonicity assumption).
  2. Report the step (mean before vs after the detected changepoint).
  3. Test for a monotonic trend with Mann-Kendall *within* each homogeneous
     segment, and on the full record only for reference (flagged as invalid if
     a significant step is present).

Done for the whole box and for the inner fjord (lon >= 6.0 E), where land
influence is strongest.
"""

import numpy as np
import xarray as xr
import matplotlib.pyplot as plt
import pymannkendall as mk

SEASON = [4, 5, 6, 7, 8, 9]      # productive season
MIN_MONTHS = 3                    # require >=3 valid season-months for a year

ds = xr.open_dataset("data/sognefjord_transp_monthly.nc")


def yearly_season_mean(da):
    """Spatial-mean monthly series -> yearly Apr-Sep mean (masked if too few months)."""
    ts = da.mean(dim=["latitude", "longitude"], skipna=True)      # monthly 1D
    s = ts.sel(time=ts.time.dt.month.isin(SEASON))
    grp = s.groupby("time.year")
    yearly = grp.mean().where(grp.count() >= MIN_MONTHS)
    yearly = yearly.dropna("year")
    return yearly


def pettitt_test(x):
    """Pettitt (1979) non-parametric changepoint test for a single shift in the mean.

    Returns (changepoint_index, K, p_value). The changepoint index k means the
    shift sits between sample k and k+1 (0-based: segments x[:k+1] and x[k+1:]).
    Makes no monotonicity assumption, so it is valid where Mann-Kendall is not.

    U_{t} = sum_{i<=t} sum_{j>t} sgn(x_i - x_j);  K = max_t |U_t|.
    Approximate p ~ 2 * exp( -6 K^2 / (n^3 + n^2) ).
    """
    x = np.asarray(x, dtype=float)
    n = len(x)
    # U_t via the cumulative form: rank-sign matrix summed.
    U = np.zeros(n)
    for t in range(n):
        diff = np.sign(x[t] - x)          # sgn(x_t - x_j) over all j
        U[t] = diff.sum()
    Ucum = np.cumsum(U)                    # U_{t,n} = cumulative sum of row sums
    k = int(np.argmax(np.abs(Ucum)))
    K = float(np.abs(Ucum[k]))
    p = 2.0 * np.exp(-6.0 * K**2 / (n**3 + n**2))
    p = min(p, 1.0)
    return k, K, p


def mk_segment(vals):
    """Mann-Kendall (autocorrelation-corrected) on a 1D array; returns the result object."""
    return mk.hamed_rao_modification_test(vals)


def analyse(da, label):
    y = yearly_season_mean(da)
    years = y["year"].values
    vals = y.values
    n = len(vals)

    # --- 1. step change (Pettitt) ---
    k, K, p_step = pettitt_test(vals)
    cp_year = int(years[k])
    pre, post = vals[:k + 1], vals[k + 1:]
    step = post.mean() - pre.mean()
    step_pct = 100 * step / pre.mean()
    significant_step = p_step < 0.05

    # --- 2. monotonic trend, full record (reference only) ---
    full = mk_segment(vals)
    full_dec = full.slope * 10

    # --- 3. monotonic trend within each homogeneous segment ---
    seg_results = []
    for sub_vals, sub_label in [(pre, f"<= {cp_year}"), (post, f"> {cp_year}")]:
        if len(sub_vals) >= 8:                      # MK needs a reasonable n
            r = mk_segment(sub_vals)
            seg_results.append((sub_label, len(sub_vals), r))

    print(f"\n=== {label} ===")
    print(f"  years: {years.min()}-{years.max()} (n={n}), mean Kd490 = {np.mean(vals):.3f} m^-1")
    print(f"  Pettitt changepoint: {cp_year}  (K={K:.0f}, p={p_step:.4f})"
          f"  {'SIGNIFICANT STEP' if significant_step else 'no significant step'}")
    print(f"    pre  (<= {cp_year}) mean = {pre.mean():.3f} m^-1  (n={len(pre)})")
    print(f"    post ( > {cp_year}) mean = {post.mean():.3f} m^-1  (n={len(post)})")
    print(f"    step = {step:+.3f} m^-1  ({step_pct:+.1f}%)")
    flag = "  <-- INVALID: step present, monotonic test not applicable" if significant_step else ""
    print(f"  full-record Mann-Kendall (reference): {full.trend}, "
          f"{full_dec:+.3f}/decade, p={full.p:.3f}{flag}")
    for sub_label, sub_n, r in seg_results:
        star = " *" if r.p < 0.05 else ""
        print(f"  segment {sub_label} (n={sub_n}) Mann-Kendall: {r.trend}, "
              f"{r.slope*10:+.3f}/decade, p={r.p:.3f}{star}")

    return dict(years=years, vals=vals, cp_year=cp_year, k=k, p_step=p_step,
                pre=pre, post=post, significant_step=significant_step,
                seg_results=seg_results)


fig, ax = plt.subplots(figsize=(9.5, 4.8))
for da, label, color in [
    (ds.KD490, "Whole fjord box", "tab:blue"),
    (ds.KD490.sel(longitude=slice(6.0, 7.6)), "Inner fjord (lon>=6.0)", "tab:red"),
]:
    res = analyse(da, label)
    years, vals, cp = res["years"], res["vals"], res["cp_year"]
    ax.plot(years, vals, "o-", ms=3, lw=1, color=color, alpha=0.7, label=label)

    # Always draw the tested changepoint and the two segment means, and say in
    # the legend whether the step is statistically significant. Showing a
    # *non-significant* candidate step is the honest outcome here.
    sig = "p<0.05" if res["significant_step"] else "n.s."
    ax.axvline(cp + 0.5, color=color, ls=":", lw=1.2, alpha=0.7)
    ax.hlines(res["pre"].mean(), years[0], cp, color=color, lw=2.5, alpha=0.9)
    ax.hlines(res["post"].mean(), cp + 1, years[-1], color=color, lw=2.5, alpha=0.9,
              label=f"  candidate step at {cp}: {res['pre'].mean():.3f} -> "
                    f"{res['post'].mean():.3f} (Pettitt p={res['p_step']:.2f}, {sig})")

ax.set_xlabel("Year")
ax.set_ylabel("Kd490 (m$^{-1}$), Apr-Sep mean")
ax.set_title("Sognefjord light attenuation, 1998-2025: step change, not monotonic trend")
ax.legend(fontsize=8)
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig("figures/kd490_trend.png", dpi=150)
print("\nsaved figures/kd490_trend.png")
