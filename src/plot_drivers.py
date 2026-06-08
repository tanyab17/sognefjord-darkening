"""
Map the darkening (Kd490) alongside its three drivers (CHL, SPM, CDM) as summer
climatologies, so we can see which part of Sognefjord is affected by what. Also
report how strongly each driver's spatial pattern matches Kd490.

All four variables are on the same 1 km grid, so they compare directly.
"""

import numpy as np
import xarray as xr
import matplotlib.pyplot as plt

SEASON = [6, 7, 8]


def summer_clim(path, var):
    da = xr.open_dataset(path)[var]
    return da.sel(time=da.time.dt.month.isin(SEASON)).mean("time")


fields = {
    "Kd490 (m$^{-1}$)\nlight attenuation = darkening": summer_clim("data/sognefjord_transp_monthly.nc", "KD490"),
    "CHL (mg m$^{-3}$)\nphytoplankton (biology)":      summer_clim("data/sognefjord_plankton_monthly.nc", "CHL"),
    "SPM (g m$^{-3}$)\nparticles (glacial / riverine)": summer_clim("data/sognefjord_transp_monthly.nc", "SPM"),
    "CDM (m$^{-1}$)\nCDOM proxy (brown, terrestrial)":  summer_clim("data/sognefjord_optics_monthly.nc", "CDM"),
}

# --- which driver's spatial pattern best matches Kd490? ---
kd = list(fields.values())[0]
print("Spatial correlation with Kd490 (summer climatology, across the fjord):")
for name, da in list(fields.items())[1:]:
    a, b = kd.values.ravel(), da.values.ravel()
    m = np.isfinite(a) & np.isfinite(b)
    short = name.split()[0]
    print(f"  {short:6s}: r = {np.corrcoef(a[m], b[m])[0,1]:+.2f}  (n={m.sum()})")

# --- 2x2 maps, each with its own scale ---
fig, axs = plt.subplots(2, 2, figsize=(13, 8), sharex=True, sharey=True)
for ax, (name, da) in zip(axs.ravel(), fields.items()):
    vmin, vmax = np.nanpercentile(da.values, [5, 95])
    pcm = ax.pcolormesh(da.longitude, da.latitude, da, cmap="viridis",
                        vmin=vmin, vmax=vmax, shading="auto")
    fig.colorbar(pcm, ax=ax, shrink=0.8)
    ax.set_title(name, fontsize=9)
    ax.set_aspect(1 / np.cos(np.deg2rad(61)))
for ax in axs[-1]:
    ax.set_xlabel("Longitude (E)")
for ax in axs[:, 0]:
    ax.set_ylabel("Latitude (N)")
fig.suptitle("Sognefjord summer climatology: darkening and its drivers (1997-2025)", fontsize=12)
fig.tight_layout()
fig.savefig("figures/drivers_maps.png", dpi=150)
print("\nsaved figures/drivers_maps.png")
