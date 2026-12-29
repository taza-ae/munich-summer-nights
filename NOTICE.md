# Data sources and reuse

**Taza Research · Munich summer nights, 2015–2025**

The [interactive study](https://taza.ae/research/satellite/munich-summer-nights/) compares hourly air temperatures at two weather stations. A separate map describes the land around each station in 2021.

Cite Taza Research for the comparison and keep the source credits below. The data, text and graphics are available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Link the licence, retain attribution and describe changes. The source credits do not imply endorsement.

## Underlying temperature data

Deutscher Wetterdienst (DWD), Climate Data Center, historical hourly observations, TT_TU, and station metadata. The study uses two archives ending 31 December 2025.

* [München-Stadt 03379](https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/hourly/air_temperature/historical/stundenwerte_TU_03379_19970701_20251231_hist.zip)
* [München-Flughafen 01262](https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/hourly/air_temperature/historical/stundenwerte_TU_01262_19920517_20251231_hist.zip)
* [Historical directory](https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/hourly/air_temperature/historical/) · [Parameter guide](https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/hourly/air_temperature/DESCRIPTION_obsgermany_climate_hourly_air_temperature_en.pdf) · [DWD terms, CC BY 4.0](https://opendata.dwd.de/climate_environment/CDC/Terms_of_use.pdf)

Changes by Taza Research include subsetting timestamps in UTC, converting text to UTF-8 and LF, compressing the excerpts, labelling observations in local time, preserving missing values as blanks in the export and calculating station differences, selection flags and summaries. The boundary table adds the 06:00 readings for 1 June and repeats 1 September for each year, so that readers can check the choice of calendar. The extracts retain the original humidity field. The comparison uses only air temperature.

## Underlying satellite classifications

© ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium

Zanaga, D., Van De Kerchove, R., Daems, D., De Keersmaecker, W., Brockmann, C., Kirches, G., Wevers, J., Cartus, O., Santoro, M., Fritz, S., Lesiv, M., Herold, M., Tsendbazar, N.E., Xu, P., Ramoino, F., Arino, O., 2022. [ESA WorldCover 10 m 2021 v200](https://doi.org/10.5281/zenodo.7254221).

[Map tile N48E009](https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N48E009_Map.tif) · [Product and licence, CC BY 4.0](https://esa-worldcover.org/en/data-access)

Taza Research selected two windows, compressed the original classes without loss, counted cell centres within each radius, applied new colours and overlaid station positions and approximate scale marks. The 2021 land cover labels are separate from the DWD temperature observations.

## Verification

The [source manifest](src/sources.json) records URLs, ZIP digests, selected text digests and SHA-256 values for the uncompressed classification windows. [Checksums for packaged inputs](INPUTS.sha256) verify the files distributed in the source repository. The [licence file](LICENSE) covers original data products, design and code. The Taza name and logo identify the publisher.
