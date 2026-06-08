"""
Compute Kd490 at 300 m from OLCI reflectance using the Mueller (2000) band-ratio
algorithm, and cross-compare against the 1 km Copernicus product.

Mueller, J.L. (2000): Kd490 = Kw + A * (Rrs490/Rrs560)^B
with Kw = 0.016 m^-1, A = 0.15645, B = -1.5401  (490/555-560 ratio form).

This is a CROSS-COMPARISON of two satellite retrievals, NOT a validation. Both
products derive from the same family of OLCI reflectance and both use Case-1
(open-ocean) formulations, so agreement between them is partly built in: it
shows internal consistency, not accuracy. In turbid Case-2 fjord water the
Mueller algorithm is known to be uncertain (Jamet et al. 2012), and both
products can be wrong in the same direction. Treat the inner-fjord values as
indicative only. See the note printed at the end for how a real Case-2
validation would be done.
"""

import numpy as np
import xarray as xr
import matplotlib.pyplot as plt

KW, A, B = 0.016, 0.15645, -1.5401
SEASON = [6, 7, 8]   # summer climatology (Jun-Aug), consistent with Day 2 map
RRS_FLOOR = 2e-4     # reflectance noise floor (sr^-1); below this is noise
KD_MAX = 2.0         # physically plausible upper bound for Kd490 here (m^-1)


def mueller_kd490(rrs490, rrs560):
    """Mueller (2000) band-ratio Kd490 with basic quality control.

    Noisy pixels (near-zero reflectance) make the band ratio blow up to
    non-physical values, so we mask reflectance below a noise floor and
    clip the result to a plausible range. This QC is essential: without it
    a few bad pixels (max ~557 m^-1) dominate any spatial mean.
    """
    valid = (rrs490 > RRS_FLOOR) & (rrs560 > RRS_FLOOR)
    ratio = (rrs490 / rrs560).where(valid)
    kd = KW + A * ratio ** B
    return kd.where((kd > 0) & (kd < KD_MAX))


# --- 300 m self-computed Kd490 ---
r = xr.open_dataset("data/sognefjord_rrs300m_summer_monthly.nc")
kd300 = mueller_kd490(r.RRS490, r.RRS560)
kd300 = kd300.sel(time=kd300.time.dt.month.isin(SEASON)).mean("time")
kd300.name = "KD490_300m_mueller"

# --- 1 km product Kd490, same period and season ---
t = xr.open_dataset("data/sognefjord_transp_monthly.nc")
kd1k = t.KD490.sel(time=slice("2016-01-01", "2025-12-31"))
kd1k = kd1k.sel(time=kd1k.time.dt.month.isin(SEASON)).mean("time")

# --- quantitative cross-comparison (NOT validation: both are satellite products) ---
def box_med(da, lon0=None):
    d = da.sel(longitude=slice(lon0, 7.6)) if lon0 else da
    return float(d.median())

print("Summer (Jun-Aug) climatology Kd490, 2016-2025 (median, robust to outliers):")
print(f"  whole fjord:  1km = {box_med(kd1k):.3f}   300m(Mueller) = {box_med(kd300):.3f} m^-1")
print(f"  inner fjord:  1km = {box_med(kd1k,6.0):.3f}   300m(Mueller) = {box_med(kd300,6.0):.3f} m^-1")

# correlation on a common grid (1 km interpolated onto 300 m)
kd1k_on300 = kd1k.interp(latitude=kd300.latitude, longitude=kd300.longitude)
both = xr.Dataset({"a": kd300, "b": kd1k_on300}).dropna("latitude", how="all")
af = kd300.values.ravel(); bf = kd1k_on300.values.ravel()
m = np.isfinite(af) & np.isfinite(bf)
corr = np.corrcoef(af[m], bf[m])[0, 1]
bias = np.nanmean(af[m] - bf[m])
print(f"  pixel correlation (1km vs 300m): r = {corr:.2f}  (n={m.sum()})")
print(f"  mean difference (300m - 1km): {bias:+.3f} m^-1")
print("  NOTE: r and bias measure CONSISTENCY between two satellite retrievals,")
print("        not accuracy. Both share OLCI-family reflectance and Case-1 form,")
print("        so partial agreement is expected even if both are biased in")
print("        Case-2 fjord water.")

print(
    "\nHow a real Case-2 validation would be done (out of scope for a desk-based\n"
    "portfolio analysis, listed to make the gap explicit):\n"
    "  - In-situ match-ups: coincident field Kd490 from profiling radiometers\n"
    "    (e.g. above- or in-water Ed/Lu casts), plus Secchi depth as a coarse\n"
    "    independent clarity check.\n"
    "  - IOP measurements (AC-S / AC-9 absorption + attenuation, backscatter\n"
    "    sensors) to partition the CDOM, particle and phytoplankton signals that\n"
    "    a band-ratio Kd490 cannot separate.\n"
    "  - Standard match-up protocol: same-day satellite vs in-situ within a few\n"
    "    hours and a small spatial window, report RMSE / MAPE / bias against the\n"
    "    field value as truth, not against another satellite product.\n"
    "  - AERONET-OC coastal stations for normalised water-leaving radiance to\n"
    "    check the atmospheric correction that this L3 analysis takes on trust."
)

# --- side-by-side maps, shared colour scale ---
vmin, vmax = 0.08, 0.30
fig, axs = plt.subplots(1, 2, figsize=(13, 4.2), sharey=True)
for ax, da, title in [(axs[0], kd1k, "1 km product Kd490"),
                      (axs[1], kd300, "300 m Kd490 (Mueller 2000, self-computed)")]:
    pcm = ax.pcolormesh(da.longitude, da.latitude, da, cmap="viridis",
                        vmin=vmin, vmax=vmax, shading="auto")
    ax.set_title(title, fontsize=10)
    ax.set_xlabel("Longitude (E)")
    ax.set_aspect(1 / np.cos(np.deg2rad(61)))
axs[0].set_ylabel("Latitude (N)")
fig.colorbar(pcm, ax=axs, label="Kd490 (m$^{-1}$)", shrink=0.85)
fig.suptitle("Sognefjord summer Kd490: 1 km product vs 300 m self-computed, 2016-2025")
fig.savefig("figures/kd490_300m_vs_1km.png", dpi=150, bbox_inches="tight")
print("\nsaved figures/kd490_300m_vs_1km.png")
