# References

Working bibliography for the Sognefjord darkening project.

---

## A. Data source

- **E.U. Copernicus Marine Service Information (CMEMS).** North Atlantic Ocean Colour Plankton, Reflectance, Transparency and Optics MY L3 daily observations. Product `OCEANCOLOUR_ATL_BGC_L3_MY_009_113`. Produced by ACRI-ST using the Copernicus-GlobColour processor. Datasets used:
  - `cmems_obs-oc_atl_bgc-transp_my_l3-multi-1km_P1D` (KD490, SPM, ZSD)
  - `cmems_obs-oc_atl_bgc-optics_my_l3-multi-1km_P1D` (CDM, BBP)
  - `cmems_obs-oc_atl_bgc-plankton_my_l3-multi-1km_P1D` (CHL)
  - DOI: https://doi.org/10.48670/moi-00286 | Page: https://data.marine.copernicus.eu/product/OCEANCOLOUR_ATL_BGC_L3_MY_009_113/description
  - **Sensor lineage (important):** the "multi" product merges SeaWiFS, MODIS, MERIS, VIIRS-SNPP & JPSS1, and OLCI-S3A & S3B. This documented changeover (MERIS ends ~2012; OLCI enters ~2016) is the basis for interpreting the 2016 discontinuity.

## B. Coastal darkening science (the scientific motivation)

- **Aksnes DL, Dupont N, Staby A, Fiksen Ø, Kaartvedt S, Aure J (2009).** Coastal water darkening and implications for mesopelagic regime shifts in Norwegian fjords. *Marine Ecology Progress Series* 387: 39–49. https://doi.org/10.3354/meps08120

- **Frigstad, H., Andersen, G.S., Trannum, H.C., McGovern, M., Naustvoll, L.-J., Kaste, Ø., Deininger, A., Hjermann, D.Ø. (2023).** Three decades of change in the Skagerrak coastal ecosystem, shaped by eutrophication and coastal darkening. *Estuarine, Coastal and Shelf Science* 283: 108193. https://doi.org/10.1016/j.ecss.2022.108193

- **Frigstad, H., Harvey, E.T., Deininger, A., Poste, A. (2020).** Increased light attenuation in Norwegian coastal waters – A literature review. SNO 7551-2020 / Norwegian Environment Agency M-1808|2020. https://doi.org/10.13140/RG.2.2.32446.20807 (PDF: https://www.miljodirektoratet.no/globalassets/publikasjoner/m1808/m1808.pdf)

- **Solås, M.R., Salvanes, A.G.V., Aksnes, D.L. (2024).** Association between water darkening and hypoxia in a Norwegian fjord. *Estuarine, Coastal and Shelf Science* 310: 108988. https://doi.org/10.1016/j.ecss.2024.108988

## C. Bio-optics and Kd490 method

- **Mueller, J.L. (2000).** SeaWiFS algorithm for the diffuse attenuation coefficient, K(490), using water-leaving radiances at 490 and 555 nm. In: *SeaWiFS Postlaunch Calibration and Validation Analyses, Part 3*, NASA Tech. Memo. 2000-206892, Vol. 11, 24–27. https://www.semanticscholar.org/CorpusID:130376770 (canonical Kd490 band-ratio algorithm.)

- **Jamet, C., Loisel, H., Dessailly, D. (2012).** Retrieval of the spectral diffuse attenuation coefficient Kd(λ) in open and coastal ocean waters using a neural network inversion. *Journal of Geophysical Research: Oceans* 117, C10023. https://doi.org/10.1029/2012JC008076 (supports the point that Kd retrieval is harder/more uncertain in coastal (Case-2) waters.)

## D. Land adjacency effect (supports the 2016 discontinuity interpretation)

- **Bulgarelli, B., Zibordi, G. (2018).** On the detectability of adjacency effects in ocean color remote sensing of mid-latitude coastal environments by SeaWiFS, MODIS-A, MERIS, OLCI, OLI and MSI. *Remote Sensing of Environment* 209: 423–438. https://www.sciencedirect.com/science/article/pii/S0034425717305965 (quantifies land-adjacency contamination across exactly the sensors merged in our product.)

- **Bulgarelli, B., Kiselev, V., Zibordi, G. (2014).** Simulation and analysis of adjacency effects in coastal waters: a case study. *Applied Optics* 53(8): 1523–1545. https://doi.org/10.1364/AO.53.001523 (earlier methodological paper.)

## E. Statistical methods

- **Hussain, M.M., Mahmud, I. (2019).** pyMannKendall: a python package for non parametric Mann Kendall family of trend tests. *Journal of Open Source Software* 4(39): 1556. https://doi.org/10.21105/joss.01556 (the software used for the trend test.)

- **Hamed, K.H., Rao, A.R. (1998).** A modified Mann-Kendall trend test for autocorrelated data. *Journal of Hydrology* 204: 182–196. https://doi.org/10.1016/S0022-1694(97)00125-X (the autocorrelation-corrected test actually applied)

- **Mann, H.B. (1945).** Nonparametric tests against trend. *Econometrica* 13(3): 245–259. https://doi.org/10.2307/1907187

- **Sen, P.K. (1968).** Estimates of the regression coefficient based on Kendall's tau. *Journal of the American Statistical Association* 63(324): 1379–1389. https://doi.org/10.1080/01621459.1968.10480934

- **Pettitt, A.N. (1979).** A non-parametric approach to the change-point problem. *Journal of the Royal Statistical Society: Series C (Applied Statistics)* 28(2): 126–135. https://doi.org/10.2307/2346729 (the rank-based changepoint test used to test the 2015-2016 step; valid where a monotonic-trend test is not.)

---
