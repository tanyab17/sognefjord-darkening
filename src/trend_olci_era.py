"""
Day 4: analyse the cleaner OLCI era (2016-2025) on its own.

Day 3 found a likely inter-sensor discontinuity at 2016. Sentinel-3 OLCI is the
single dominant sensor from 2016 on, so this segment is more internally consistent.
We (1) re-run the fjord-mean trend and (2) map the per-pixel trend to see where
any recent change happens. Only ~10 years, so results are indicative, not conclusive.
"""

import numpy as np
import xarray as xr
import matplotlib.pyplot as plt
import pymannkendall as mk

SEASON = [4, 5, 6, 7, 8, 9]
MIN_MONTHS = 3
MIN_YEARS = 6          # require >=6 valid years per pixel for a trend
Y0, Y1 = 2016, 2025

ds = xr.open_dataset("data/sognefjord_transp_monthly.nc")
kd = ds.KD490.sel(time=slice(f"{Y0}-01-01", f"{Y1}-12-31"))


def yearly_maps(da):
    """Yearly Apr-Sep mean maps (masked where too few season-months)."""
    s = da.sel(time=da.time.dt.month.isin(SEASON))
    grp = s.groupby("time.year")
    return grp.mean().where(grp.count() >= MIN_MONTHS)


# --- (1) fjord-mean and inner-fjord trend over the OLCI era ---
def mean_trend(da, label):
    ym = yearly_maps(da).mean(dim=["latitude", "longitude"], skipna=True).dropna("year")
    res = mk.original_test(ym.values)   # short series: plain MK
    n = len(ym)
    print(f"[{label}] {int(ym.year.min())}-{int(ym.year.max())} (n={n}): "
          f"trend={res.trend}, p={res.p:.3f}, "
          f"slope={res.slope*10:+.4f} m^-1/decade")
    return ym, res

print("OLCI-era fjord-mean Kd490 trend:")
mean_trend(kd, "whole box")
mean_trend(kd.sel(longitude=slice(6.0, 7.6)), "inner fjord")

# --- (2) per-pixel linear trend map over the OLCI era ---
ym_map = yearly_maps(kd)
nvalid = ym_map.notnull().sum("year")
slope = ym_map.polyfit(dim="year", deg=1, skipna=True).polyfit_coefficients.sel(degree=1)
slope = slope.where(nvalid >= MIN_YEARS) * 10.0   # m^-1 per decade

vmax = float(np.nanpercentile(np.abs(slope.values), 95))
fig, ax = plt.subplots(figsize=(9, 4.2))
pcm = ax.pcolormesh(ds.longitude, ds.latitude, slope,
                    cmap="RdBu_r", vmin=-vmax, vmax=vmax, shading="auto")
fig.colorbar(pcm, ax=ax,
             label="Kd490 trend (m$^{-1}$/decade)\nred = darkening, blue = clearing")
ax.set_xlabel("Longitude (E)")
ax.set_ylabel("Latitude (N)")
ax.set_title(f"Sognefjord per-pixel Kd490 trend, OLCI era {Y0}-{Y1}")
ax.set_aspect(1 / np.cos(np.deg2rad(61)))
fig.tight_layout()
fig.savefig("figures/kd490_trend_map_olci.png", dpi=150)
print("\nsaved figures/kd490_trend_map_olci.png")
print(f"per-pixel slope: median {float(slope.median()):+.4f}, "
      f"5-95 pct [{float(slope.quantile(0.05)):+.4f}, {float(slope.quantile(0.95)):+.4f}] m^-1/decade")
