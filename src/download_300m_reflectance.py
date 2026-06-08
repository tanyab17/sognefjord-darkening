"""
Download native 300 m OLCI reflectance (RRS490, RRS560) over Sognefjord,
2016-2025, as productive-season (Apr-Sep) monthly means.

Single-sensor OLCI avoids the multi-sensor merge artifact, and 300 m pixels mix
in far less shoreline than 1 km. We only keep Apr-Sep (the months the analysis
uses) to keep the download time and file size down. Kd490 is then computed from
these bands in kd490_300m_mueller.py.
"""

import time
import copernicusmarine as cm

LON_MIN, LON_MAX = 4.7, 7.6
LAT_MIN, LAT_MAX = 60.8, 61.4
SEASON = [4, 5, 6, 7, 8, 9]
DATASET = "cmems_obs-oc_atl_bgc-reflectance_my_l3-olci-300m_P1D"
OUT = "data/sognefjord_rrs300m_summer_monthly.nc"

t0 = time.time()
print("opening 300 m OLCI reflectance ...")
ds = cm.open_dataset(
    dataset_id=DATASET,
    variables=["RRS490", "RRS560"],
    minimum_longitude=LON_MIN, maximum_longitude=LON_MAX,
    minimum_latitude=LAT_MIN, maximum_latitude=LAT_MAX,
    start_datetime="2016-01-01", end_datetime="2025-12-31",
)
ds = ds.sel(time=ds.time.dt.month.isin(SEASON))     # keep only Apr-Sep days
print(f"summer days to reduce: {ds.sizes['time']}")

print("computing monthly means (reads the daily data, ~minutes) ...")
monthly = ds.resample(time="1MS").mean().load()
monthly.to_netcdf(OUT)
print(f"saved {OUT}  in {time.time()-t0:.0f}s  "
      f"(months: {monthly.sizes['time']}, grid: {monthly.sizes['latitude']}x{monthly.sizes['longitude']})")
