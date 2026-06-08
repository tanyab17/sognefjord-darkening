"""
First map: summer (Jun-Aug) climatology of Kd490 across Sognefjord.

Averaging all summers fills the cloud gaps that make any single day mostly empty,
and shows the spatial pattern of light attenuation (darkening) across the fjord.
"""

import numpy as np
import xarray as xr
import matplotlib.pyplot as plt

ds = xr.open_dataset("data/sognefjord_transp_monthly.nc")

# Summer months across all years, then average over time.
summer = ds.KD490.sel(time=ds.time.dt.month.isin([6, 7, 8]))
clim = summer.mean("time")

# Robust colour limits (ignore extreme outliers).
vmin, vmax = np.nanpercentile(clim.values, [5, 95])

fig, ax = plt.subplots(figsize=(9, 4.2))
pcm = ax.pcolormesh(ds.longitude, ds.latitude, clim,
                    cmap="viridis", vmin=vmin, vmax=vmax, shading="auto")
cb = fig.colorbar(pcm, ax=ax, label="Kd490 (m$^{-1}$)  (higher = darker water)")
ax.set_xlabel("Longitude (E)")
ax.set_ylabel("Latitude (N)")
ax.set_title("Sognefjord summer (Jun-Aug) mean light attenuation, 1997-2025")
# Approximate equal-distance aspect at ~61N.
ax.set_aspect(1 / np.cos(np.deg2rad(61)))

fig.tight_layout()
fig.savefig("figures/kd490_summer_climatology.png", dpi=150)
print("saved figures/kd490_summer_climatology.png")
print("Kd490 range (5-95 pct):", round(float(vmin), 3), "to", round(float(vmax), 3), "m^-1")
print("inner-fjord max:", round(float(clim.max()), 3),
      "| outer-fjord min:", round(float(clim.min()), 3), "m^-1")
