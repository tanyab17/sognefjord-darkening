"""
Download Sognefjord ocean-colour data from Copernicus Marine and save compact
monthly-mean fields locally.

We reduce daily Level-3 data to monthly means on the fly. The full daily record
is several GB and mostly cloud gaps; monthly means are a few tens of MB, are
reproducible from this script, and are enough for both the spatial maps and the
darkening trend.

Run:
    python src/download_sognefjord.py
"""

import time
import xarray as xr
import copernicusmarine as cm

# Sognefjord bounding box (verified Day 1: lon 4.7-7.6 E, lat 60.8-61.4 N)
LON_MIN, LON_MAX = 4.7, 7.6
LAT_MIN, LAT_MAX = 60.8, 61.4

# One consistent 1 km multi-sensor grid for all variables (no regridding needed).
DATASETS = {
    "transp": {
        "dataset_id": "cmems_obs-oc_atl_bgc-transp_my_l3-multi-1km_P1D",
        "variables": ["KD490", "SPM"],          # darkening + particle driver
    },
    "optics": {
        "dataset_id": "cmems_obs-oc_atl_bgc-optics_my_l3-multi-1km_P1D",
        "variables": ["CDM"],                    # CDOM proxy (terrestrial driver)
    },
    "plankton": {
        "dataset_id": "cmems_obs-oc_atl_bgc-plankton_my_l3-multi-1km_P1D",
        "variables": ["CHL"],                    # biological driver
    },
}

OUT_DIR = "data"


def download_monthly(name, dataset_id, variables):
    """Open one dataset lazily over Sognefjord, reduce to monthly means, save."""
    print(f"\n[{name}] opening {dataset_id} ...")
    ds = cm.open_dataset(
        dataset_id=dataset_id,
        variables=variables,
        minimum_longitude=LON_MIN, maximum_longitude=LON_MAX,
        minimum_latitude=LAT_MIN, maximum_latitude=LAT_MAX,
    )
    print(f"[{name}] daily record: {str(ds.time.min().values)[:10]} -> "
          f"{str(ds.time.max().values)[:10]}  ({ds.sizes['time']} steps)")

    t0 = time.time()
    print(f"[{name}] computing monthly means (this reads the daily data, be patient) ...")
    monthly = ds.resample(time="1MS").mean()      # month-start labels
    monthly = monthly.load()                       # trigger the computation
    out = f"{OUT_DIR}/sognefjord_{name}_monthly.nc"
    monthly.to_netcdf(out)
    print(f"[{name}] saved {out}  in {time.time()-t0:.0f}s  "
          f"(months: {monthly.sizes['time']})")
    return out


if __name__ == "__main__":
    for name, cfg in DATASETS.items():
        download_monthly(name, cfg["dataset_id"], cfg["variables"])
    print("\nDone.")
