# Is Sognefjord getting darker? A satellite ocean colour analysis

Coastal darkening, the long-term loss of water clarity along temperate coasts, reduces the light available for kelp, seagrass and phytoplankton and reshapes fjord ecosystems. This project asks a simple question for Norway's longest and deepest fjord: **is Sognefjord getting darker, and what can satellite ocean colour actually tell us about it?**

The honest answer is that **the standard satellite product cannot decide**, and working out *why* is the result. Two structural problems sit underneath the question:

- **The operational Kd490 is almost a chlorophyll proxy.** Across the fjord it tracks chlorophyll at r = 0.998, because the standard algorithm assumes open-ocean (Case-1) water where clarity follows phytoplankton. In a Case-2 fjord that means it barely senses the CDOM and suspended particles that actually drive darkening. This product's "darkening" is largely a chlorophyll signal.
- **The multi-decade record is not homogeneous.** An apparent long-term darkening, and a candidate 2015-2016 step, both line up with the satellite constellation changing (coarse early sensors giving way to Sentinel-3 OLCI) rather than with any change in the water. The trend we see here is mostly the instruments changing, not the water, so the long record can't answer the darkening question.

What *is* robust is the spatial pattern: the fjord is consistently darkest at its inner, landward end, where glaciers and rivers drain in, and clearer out toward the open coast.

> **Scope.** A one-week, desk-based portfolio analysis. The aim is to work end to end with satellite ocean colour data, implement a bio-optical algorithm from scratch, and reason honestly about where the data can and cannot carry a conclusion. It is not validated against field measurements.

---

## Data

All data come from the **E.U. Copernicus Marine Service**, North Atlantic Ocean Colour L3 products (`OCEANCOLOUR_ATL_BGC_L3_MY_009_113`), accessed with the `copernicusmarine` toolbox straight into `xarray`.

| Variable | Meaning | Product / resolution |
|---|---|---|
| **Kd490** | diffuse attenuation at 490 nm (the darkening measure) | transparency, 1 km multi-sensor |
| **SPM** | suspended particulate matter | transparency, 1 km |
| **CDM** | coloured dissolved + detrital matter (CDOM proxy) | optics, 1 km |
| **CHL** | chlorophyll-a | plankton, 1 km |
| **RRS490, RRS560** | remote-sensing reflectance | reflectance, **300 m OLCI** |

### What these mean, and why they matter

The question is about light in the water, so the key measure is how fast light disappears with depth, and then the things that make it disappear.

- **Kd490 (the darkening measure).** How quickly daylight fades as it travels down through the water, measured at 490 nm (blue-green light, the part that reaches deepest). A high Kd490 means light is absorbed fast and the water is dark; a low value means clear water where light penetrates far. This is the direct yardstick for "darkening."

Three things make water darker, and we track each one to understand the cause:

- **CHL (chlorophyll-a).** A measure of phytoplankton, the microscopic algae drifting in seawater. More phytoplankton shade the water, and it is also a sign of biological productivity (the "green" contribution).
- **SPM (suspended particulate matter).** Tiny solid particles in the water, such as silt and sediment carried in by rivers and glacial meltwater. They scatter and block light.
- **CDM / CDOM (coloured dissolved organic matter).** Dissolved brown material washed in from land, the tea-coloured stain from peat, soil and forests. It strongly absorbs blue light and is usually the main driver of fjord darkening (the "brown" contribution).

- **RRS (remote-sensing reflectance).** The colour of the water as the satellite sees it. Every variable above is derived from this raw signal; here we also use it to compute Kd490 ourselves at 300 m.

In short: **Kd490 tells us how dark the water is, and CHL, SPM and CDM tell us why**, through biology, particles, and dissolved brown matter.

The 1 km multi-sensor record runs from 1997 to present (about 28 years), which is what a trend needs. The 300 m OLCI reflectance (2016 onward) is used for the higher-resolution follow-up. OLCI stands for **Ocean and Land Colour Instrument**, the ocean colour sensor carried on the European Sentinel-3 satellites.

Study area: Sognefjord, western Norway (lon 4.7 to 7.6 E, lat 60.8 to 61.4 N).

---

## Results

### 1. A clear inner-to-outer darkening gradient

Averaging all summers (to fill cloud gaps) shows the inner fjord is markedly darker than the open coast. The inner arms, fed by glacial meltwater and rivers, reach Kd490 around 0.3 m<sup>-1</sup>, while the outer marine water is near 0.11 m<sup>-1</sup>.

![Summer Kd490 climatology](figures/kd490_summer_climatology.png)

### 2. Which driver, where, and why the standard Kd490 can mislead

Mapping the three drivers as summer climatologies shows where each one acts, and comparing their spatial patterns with Kd490 across the fjord is revealing.

![Drivers maps](figures/drivers_maps.png)

| Driver | spatial correlation with Kd490 |
|---|---|
| CHL (phytoplankton) | r = 0.998 |
| CDM (CDOM, terrestrial) | r = 0.69 |
| SPM (particles) | r = 0.48 |

> **Case-1 vs Case-2 waters.** In *Case-1* water (most of the open ocean) the optical properties are controlled by phytoplankton, so the water's colour and clarity track chlorophyll. In *Case-2* water (coastal seas, estuaries, fjords) the optics are also driven by things that vary independently of phytoplankton, mainly CDOM (brown dissolved matter from land) and suspended particles. Standard ocean colour algorithms were built and tuned for Case-1 water; fjords are strongly Case-2, which is the root of the problem below.

The near-perfect CHL correlation is an artefact of how the product is built. The operational Kd490 assumes Case-1 (open-ocean) water, where light attenuation tracks phytoplankton, so it is derived as essentially a function of chlorophyll. The two maps in the top row are visually identical for the same reason. In other words, **this product's "darkening" is largely a chlorophyll signal.** It does not independently capture the two things that dominate darkening in a Case-2 fjord: **CDOM** (the brown terrestrial matter, which has its own distinct pattern elevated along the fjord channel) and **suspended particles** (patchier, strongest in the glacier-fed inner arms). In optically complex fjord water the standard satellite Kd490 is therefore not an independent measure of darkening, which is exactly why Case-2 algorithms and in-situ validation are needed.

### 3. Why a plain trend test is the wrong tool here

A yearly productive-season (Apr-Sep) mean Kd490 series tested with a **Mann-Kendall trend test** gives **no significant monotonic trend** over 1998-2025 (whole fjord p = 0.89, inner fjord p = 0.88). The Mann-Kendall test checks whether a series drifts steadily in one direction over time: it compares every pair of years and asks whether later years tend to sit higher or lower than earlier ones, working on their rank order rather than the exact values so a few outliers cannot dominate. It returns a p-value, the probability of seeing a drift this strong purely by chance in random noise; a large p (here around 0.89) means the data give no reason to claim a real trend. But that result means little here, because the series does not actually drift in one direction: it sits high and noisy before ~2015, then settles to a lower, calmer level afterwards (see figure). That shape is a step, not a slope. Mann-Kendall is built for a steady drift, so pointing it at a stepped series answers the wrong question: it looks for a gradual slope where the data really show a single drop. So the real question is whether the series has a genuine step, or whether that drop is just noise. That is what section 4 tests.

![Kd490 step change](figures/kd490_trend.png)

### 4. Testing the step properly: a candidate 2015-2016 shift that is *not* statistically clean

To test for that step, the right tool is a **changepoint test**. It tries every possible split year, and for each one measures how different the "before" and "after" halves are. The year that splits the record into the most clearly different halves is its best guess at where the step happened.

The **Pettitt test** is one such method, and two features make it a good fit here:
- Like the Mann-Kendall test, it works on the *rank order* of the values rather than their exact size, so a few wild outliers cannot dominate the result.
- It assumes nothing about the shape of the change, so no straight line is required. The trend test in section 3 broke down precisely because it demanded one; the Pettitt test does not.

It returns two numbers: the most likely **break year**, and a **p-value**, the probability of seeing a split this clean purely by chance in random noise. Small p (below 0.05 by convention) means "this step is unlikely to be an accident, take it seriously." Large p means "the data are too noisy to be confident there is a real step at all."

Applied here, the test points to a candidate break at **2015** for both the whole fjord and the inner fjord. But the step is **not statistically significant** (Pettitt p = 0.26 in both cases): the drop is visually striking, yet the pre-2015 values are so scattered that the test cannot rule out coincidence. In plain terms, the eye sees a cliff, but the statistics say "could still be noise."

| | pre-2016 mean | 2016 onward | change | Pettitt p |
|---|---|---|---|---|
| Kd490, whole fjord | 0.177 | 0.152 | -14% | 0.26 (n.s.) |
| Kd490, inner fjord | 0.226 | 0.168 | **-26%** | 0.26 (n.s.) |

The within-segment trends are the giveaway. Testing each period separately with Mann-Kendall:

- **Pre-2015** shows a *significant increasing* Kd490 (inner fjord **+0.082 m⁻¹/decade, p = 0.005**; whole fjord +0.046/decade, p < 0.001), i.e. apparent rapid darkening.
- **Post-2015 (OLCI era)** is flat (inner fjord +0.001/decade, p = 1.0; whole fjord -0.005/decade, p = 0.72).

A genuine ecosystem signal would not switch off the moment the sensor constellation changes. The pre-2015 "darkening" and the apparent step both line up with the **multi-sensor history** of the product (SeaWiFS, MODIS, MERIS, VIIRS) and the entry of Sentinel-3 OLCI around 2016. In a narrow, land-flanked fjord, the coarser earlier sensors suffer **land-adjacency contamination** that inflates apparent chlorophyll and attenuation; OLCI's finer footprint corrects this downward (Bulgarelli and Zibordi, 2018). The honest reading is therefore that **the record is not homogeneous enough to test darkening**, and the formal tests say so: the step itself is not significant, and the only significant trend sits inside the era we have most reason to distrust.

### 5. The cleaner OLCI era still shows no darkening

Restricting to 2016-2025, where Sentinel-3 OLCI dominates, the fjord-mean trend is still flat to slightly clearing, and the per-pixel map shows mostly weak clearing with one localised darkening patch near the mouth. Ten years is short, so this is indicative only.

![Per-pixel OLCI-era trend](figures/kd490_trend_map_olci.png)

### 6. Computing Kd490 at 300 m, and cross-comparing it (not validating it)

The 300 m OLCI product has no ready-made Kd490, so it is computed here directly from reflectance with the **Mueller (2000)** band-ratio algorithm:

```
Kd490 = Kw + A * (RRS490 / RRS560)^B      Kw = 0.016, A = 0.15645, B = -1.5401
```

The idea is simple: the *colour* of the water tells you how clear it is. `RRS490 / RRS560` is the ratio of blue light to green light coming back to the satellite. Clear water looks blue (high ratio); murkier water looks greener (low ratio), so this one number is a colour-based clarity gauge. The formula turns that colour ratio into Kd490:

- **Kw = 0.016 m⁻¹** is the attenuation of *pure water* itself, the floor you can never go below. Even with nothing dissolved or suspended in it, water still absorbs some light, so Kd490 starts from this baseline.
- **A and B** are fixed numbers that Mueller (2000) fitted by comparing this colour ratio against thousands of real field measurements, so the curve matches reality on average. `A` scales the effect and `B` (negative) sets the shape: as the water gets greener the ratio falls, and a negative exponent makes Kd490 rise, i.e. less light penetrates. Where Kw is a true physical constant, A and B are tuned coefficients, fitted for open-ocean (Case-1) water, which is exactly why they are only approximate in a Case-2 fjord.

The first attempt was dominated by non-physical outliers (a few noisy pixels reached 557 m<sup>-1</sup>), so a quality-control step masks reflectance below a noise floor and clips Kd490 to a plausible range. After QC, the self-computed 300 m Kd490 is **consistent with the operational 1 km product** (inner fjord 0.197 vs 0.201 m<sup>-1</sup>, pixel correlation r = 0.69), while resolving the fjord channel and its narrow arms far better.

**This is a cross-comparison, not a validation.** Both products are built from the same family of OLCI reflectance and both use Case-1 formulations, so partial agreement is expected even if both are biased the same way in Case-2 fjord water: r = 0.69 measures *internal consistency between two satellite retrievals*, not accuracy against the truth. A real validation needs independent in-situ data, and the script spells out what that looks like: coincident profiling-radiometer Kd490 and Secchi depth, IOP measurements (AC-S / AC-9, backscatter) to separate the CDOM, particle and phytoplankton contributions a band ratio cannot, a same-day match-up protocol reporting RMSE/bias against the *field* value, and AERONET-OC stations to check the atmospheric correction this L3 analysis takes on trust. Residual bright pixels near the shoreline are land-adjacency contamination, the same effect implicated in the 2015-2016 step.

![300 m vs 1 km Kd490](figures/kd490_300m_vs_1km.png)

---

## Conclusion

Sognefjord shows a strong spatial darkening gradient but **no reliable satellite-detectable darkening trend**. A plain Mann-Kendall test says "no trend," but that is the wrong test on a non-monotonic series; a Pettitt test finds a large but non-significant candidate step at 2015-2016, and the only significant trend (a steep pre-2015 increase) sits in the era most contaminated by coarse-sensor land-adjacency effects. The defensible statement is therefore that **the multi-sensor record is too inhomogeneous to decide** whether the fjord is darkening, and the clean OLCI segment is too short to be conclusive. A closer look at the drivers shows a deeper problem: the operational Kd490 is almost perfectly correlated with chlorophyll (r = 0.998), because the standard algorithm assumes Case-1 water, so it barely senses the CDOM and particles that actually drive fjord darkening. Together these point to a clear limitation: in this fjord, the standard Case-1 satellite product alone cannot reliably measure darkening or pin down its drivers. That fits what is already known about optically complex Case-2 waters more widely. Doing it properly would need Case-2 algorithms and in-situ validation, which is where this kind of work needs to go next.

## Limitations

- The multi-sensor record is not homogeneous across the 2016 sensor transition, which is why no darkening trend is claimed.
- Ocean-colour retrievals in turbid Case-2 fjord waters carry higher uncertainty than in the open ocean (Jamet et al., 2012); the Mueller algorithm is a Case-1 formulation used here for demonstration.
- No in-situ validation; a real study would compare against Secchi and radiometric measurements (see section 6).

---

## Reproduce

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
copernicusmarine login           # free account: marine.copernicus.eu

python src/download_sognefjord.py        # 1 km monthly means (KD490, SPM, CDM, CHL)
python src/plot_kd490_map.py             # result 1: gradient map
python src/plot_drivers.py               # result 2: driver maps + Kd490-CHL correlation
python src/trend_kd490.py                # results 3 and 4: Pettitt step test + segment trends
python src/trend_olci_era.py             # result 5: OLCI-era trend + per-pixel map
python src/download_300m_reflectance.py  # 300 m OLCI reflectance
python src/kd490_300m_mueller.py         # result 6: Mueller Kd490 + cross-comparison
```

Downloaded data is not committed (large, gitignored); the download scripts regenerate it. Figures are committed so they render here, and the plotting scripts regenerate them.

## References

See [REFERENCES.md](REFERENCES.md). Key sources: Aksnes et al. (2009) and Frigstad et al. (2020, 2023) on Norwegian coastal darkening; Mueller (2000) for the Kd490 algorithm; Bulgarelli and Zibordi (2018) on adjacency effects; Hussain and Mahmud (2019) for the trend-test software. Data: E.U. Copernicus Marine Service Information.

---

*Built as a portfolio project on satellite bio-optics and ocean colour remote sensing of Norwegian fjords.*
