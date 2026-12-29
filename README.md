# Munich summer nights, hour by hour

**Taza Research · Two DWD weather stations · Eleven summers · A separate satellite map of the surroundings**

[Try the comparison](https://taza.ae/research/satellite/munich-summer-nights/) · [Auf Deutsch](docs/de/README.md) · [Hourly readings](public/nights.csv) · [Land cover](public/landcover.csv) · [Credits](NOTICE.md)

On 22 June 2025 at 16:00, the thermometer at München-Stadt read **30.8°C**. At München-Flughafen it read **30.1°C**. The next morning at six, the city station was at 22.1°C and the airport at 14.3°C. A gap of 0.7°C had become 7.8°C. Two hours later, it was 1.8°C.

That example is the largest 06:00 gap in eleven summers of paired observations. To see how often the choice of hour matters, we selected afternoons when **both stations recorded at least 25°C at 16:00 and were within 1°C of each other**. We then followed those same 226 dates into the next morning.

![Munich summer temperatures at two DWD stations with next morning counts and an hourly trace for 22 and 23 June 2025](public/main.png)

## Which morning would a headline describe?

The difference here is **München-Stadt minus München-Flughafen**. Every row below refers to the same 226 nights. The 3°C threshold is an editorial choice that readers can change.

| Local hour | City at least 3°C warmer | Airport warmer by any amount | Median difference |
|---|---:|---:|---:|
| 02:00 | 104 | 23 | +2.8°C |
| 05:00 | 97 | 16 | +2.6°C |
| 06:00 | 86 | 21 | +2.4°C |
| 07:00 | 31 | 30 | +1.4°C |
| 08:00 | 4 | 43 | +0.7°C |

On 11 June 2019, the airport was **2.0°C warmer** at six, the largest reversal at this hour. The stations reported 15.7°C at the airport and 13.7°C at München-Stadt. The two readings tied on four of the selected mornings at six. The city led on the other 201 mornings, including 86 by at least 3°C.

A count at a particular hour cannot establish what happened between readings. All four dates with a city lead of at least 3°C at eight also qualified at six. **Two of the four fell below the threshold at seven**. Look up the morning of 1 August 2018. The gap went from 3.2°C to 2.5°C and back to 3.2°C. On 1 September 2019 the sequence was 3.7°C, 2.4°C and 4.0°C. Five other mornings qualified only at seven among the three observations.

![Hourly counts for 226 selected nights and all six observed combinations at six, seven and eight](docs/hours.png)

At eight, **30 of the 86** dates that had crossed the threshold at six were back within 1°C. The counts also change if we ask a different question. A lead of at least 3°C at six occurred 86 times. An **increase in the signed difference** of at least 3°C between 16:00 and 06:00 occurred 67 times.

## Change the test

Keep both afternoon readings at or above 25°C. Change only the allowed difference at 16:00. The last column counts mornings when the airport led by the same margin.

| Afternoon rule | Selected | City ahead by ≥3°C at 06:00 | Airport ahead by ≥3°C at 06:00 |
|---|---:|---:|---:|
| Within 0.5°C | 123 | 40 | 0 |
| Within 1°C | 226 | 86 | 0 |
| Within 2°C | 378 | 148 | 0 |
| All complete pairs, including cooler afternoons | 1,007 | 311 | 0 |

These are repeated observations at two sites. Weather can persist across dates. The fractions describe the years and settings examined. Their differences do not estimate the effect of matching afternoons. The [720 combinations](docs/sensitivity.csv) let you change the afternoon hour, both minimum readings, the permitted difference, the next morning hour and the reporting threshold. Equalities count. Five dates have a gap of exactly 3°C at 06:00 under the default rule.

### Why one calendar gives 311 and another gives 310

The main comparison selects **afternoons** from 1 June to 31 August each year. It includes the following morning on 1 September. A calendar of **mornings** from 1 June to 31 August swaps that date for 1 June. The [22 boundary readings](docs/boundaries.csv) show exactly what changes.

* Four 1 September mornings qualify at six, in 2015, 2016, 2019 and 2025.
* Three 1 June mornings qualify, in 2020, 2022 and 2023.

For all available pairs at 06:00 without the afternoon filters, this moves the count from 311 to 310 out of 1,007. All five nights excluded from the main comparison also lack the 06:00 airport value. The headline calculation uses the afternoon calendar throughout.

## The two instruments

DWD already presents this station pair in its [Munich station profile](https://www.dwd.de/DE/klimaumwelt/klimaforschung/klimawirk/stadtpl/projekt_waermeinseln/viewer/steckbrief_muenchen.pdf?__blob=publicationFile&v=7) and [station data guide](https://www.dwd.de/DE/klimaumwelt/klimaforschung/klimawirk/stadtpl/projekt_waermeinseln/cdc_beschreibung.pdf?__blob=publicationFile&v=6). The profile places the airport station in Freising/Erding. Our contribution is the matched afternoon comparison, the full distribution of hourly outcomes and the sensitivity tests. We drew the readings from the historical Climate Data Center archives.

| DWD site | Coordinates WGS84 | Elevation | Current study coordinates valid from |
|---|---|---:|---|
| München-Stadt 03379 | 48.1632° N, 11.5429° E | 515.37 m | 8 July 1997 |
| München-Flughafen 01262 | 48.3477° N, 11.8134° E | 445.50 m | 21 September 2011 |

Both points have a PT 100 air temperature sensor listed two metres above ground. DWD lists no move in the study period. The sites are 28.7 km apart on the WGS84 ellipsoid and differ in elevation by 69.87 m. We made no altitude adjustment.

* We began with every June, July and August afternoon in 2015–2025. There are 1,012 candidates. Each record spans 19 hourly observations per site from 14:00 to 08:00 the next day. The afternoon selection uses just the chosen hour.
* DWD reports `TT_TU` in °C at UTC timestamps. Every time here is in Europe/Berlin summer time, CEST (UTC+2). For example, 16:00 and 06:00 the following morning correspond to 14:00 and 04:00 UTC on consecutive dates. We test thresholds using integer tenths of a degree.
* The quality code `QN_9` is 3 throughout the extract, indicating automated checking and correction. The two source extracts each contain 19,228 timestamped rows. The airport has 89 missing temperature values across five nights starting on 12–16 July 2025. We retain the rows with gaps and restrict every comparison to the 1,007 complete pairs. No readings are interpolated.

The two sites cannot establish temperatures across the city, inside buildings or at other airports. Elevation, surroundings and local weather can all matter. The counts cannot distinguish those influences, measure the size of an urban heat island or establish a climate trend.

## Same map scale, different surroundings

At the airport the classification changes sharply with the radius. Within 250 metres of the published sensor coordinate, 95.2% of cell centres are in the grassland class. Built-up cover accounts for 2.8% there and 28.0% within two kilometres. Around München-Stadt, the corresponding built-up shares are 69.5% and 58.0%.

![2021 WorldCover land cover around the city and airport stations with 500 metre circles](public/stations.png)

ESA WorldCover 2021 v200 uses Sentinel-1 and Sentinel-2. Its land cover labels provide a **single year of spatial context** for an eleven summer series of ground measurements. A land cover class does not measure air temperature. It cannot explain a gap on a given date.

We kept two windows of 720 columns by 480 rows from the global map tile N48E009. We counted all centres whose WGS84 geodesic distance to the station was at or below 250, 500, 1,000 or 2,000 m before rounding. The denominator is the count of classified cells in the circle. These are shares by cell count. Classification errors and limits on coordinate precision matter, especially at small radii. The map circle and scale bar are approximate.

## Use the data

The files are UTF-8 CSVs with a header row and decimal points. Keep station codes as text. The column `source` provides attribution.

| File | Rows | How to read it |
|---|---:|---|
| [nights.csv](public/nights.csv) | 1,012 | One row per local `afternoon` and following `morning`. `stadt_HH_c` and `airport_HH_c` are readings. Hours 00 through 08 fall on the morning date. Signed differences are `stadt_minus_airport_HH_c`. |
| [landcover.csv](public/landcover.csv) | 8 | One station and `radius_m` per row. Class counts end in `_cells`. Fields ending in `_pct` run from 0 to 100. |
| [hours.csv](docs/hours.csv) | 38 | Nineteen hourly summaries for the matched sample and for all complete pairs. `day_offset` equals 1 after midnight. |
| [patterns.csv](docs/patterns.csv) | 16 | Eight possible combinations for each sample. A 1 in `test_HH` means the city lead reached at least 3°C at that hour. |
| [annual.csv](docs/annual.csv) | 11 | The default comparison by year. |
| [sensitivity.csv](docs/sensitivity.csv) | 720 | One comparison per parameter combination. The counts for `stadt_warmer` and `airport_warmer` include all positive and negative differences respectively. |
| [boundaries.csv](docs/boundaries.csv) | 22 | 06:00 readings for 1 June and 1 September in each study year. |

In `nights.csv` a value of 1 in `complete` means both stations have all 19 readings. `stadt_missing` and `airport_missing` give missing counts. `matched` equals 1 for a complete record passing the default filter, 0 for a complete record outside it and blank for an incomplete record. A blank reading or difference is missing. A reported zero is a value.

Open [public/index.html](public/index.html) locally after downloading the repository. The interactive chart and map work offline. The following queries use only the Python standard library.

```sh
python night.py 2018-07-31
python night.py 2025-07-12
python night.py --hour 8 --list
python night.py --start 16 --minimum 25 --within 0.5 --hour 6 --gap 3
python night.py --hour 6 --unfiltered
python calendar_check.py
```

## Reproduce and verify

The supplied extracts are enough for the analysis. We tested Python 3.9.6, NumPy 2.0.2 and pyproj 3.6.1. Use the dependency files in a compatible environment with the Europe/Berlin time zone.

```sh
python -m pip install -r requirements.txt
python build.py
python check.py
```

`build.py` verifies [input hashes](INPUTS.sha256), regenerates the tables, six SVGs, the local page and its embedded data. `check.py` reinterprets the original UTC times with a fixed two hour offset, verifies the readings and all selection settings, checks the reported examples and both calendars, recomputes land cover totals and decodes the map grids from the embedded images. Keep Python assertions enabled.

The browser scripts use Node.js with Playwright and Chromium. `render.cjs` checks text bounds and recreates the PNGs. Fonts and browser versions affect pixels. The release used Playwright 1.62.1 with Helvetica Neue available. The fallback is Arial. `qa.cjs` tests the page at eight widths and the results for every combination of controls.

```sh
npm install --no-save playwright@1.62.1
npx playwright install chromium
node render.cjs
node qa.cjs
```

### Recover source extracts

The [manifest](src/sources.json) records the original URLs and checksums. The optional commands below make new requests to the data providers. Archive URLs may change. The extractor rejects different DWD ZIPs or changed map classifications.

```sh
python -m pip install -r requirements-extract.txt
python extract.py --web recovered
python calendar_check.py --web
```

To use local copies of both historical ZIPs and the full WorldCover TIFF, run `python extract.py --local originals recovered`. Compare `recovered/sources.json` with the supplied manifest. The source text is recorded before gzip compression to allow differences between compressor versions.

Grid indices in the manifest are zero based from the northwestern corner. Cell centres in degrees equal `9 + (column + 0.5) / 12000` east and `51 − (row + 0.5) / 12000` north. The two `.rle` files preserve the labels in row order. Each unsigned base-128 variable-length integer stores eight times the run length plus the zero-based index into `[10, 30, 40, 50, 60, 80]`. The six codes mean tree cover, grassland, cropland, built-up, bare or sparse vegetation and permanent water bodies.

## Graphics for publication

| Graphic | English | Deutsch |
|---|---|---|
| Largest gap at six | [PNG](public/main.png) · [SVG](public/main.svg) | [PNG](docs/de/main.png) · [SVG](docs/de/main.svg) |
| Nineteen hours and six patterns | [PNG](docs/hours.png) · [SVG](docs/hours.svg) | [PNG](docs/de/hours.png) · [SVG](docs/de/hours.svg) |
| Around the sensors | [PNG](public/stations.png) · [SVG](public/stations.svg) | [PNG](docs/de/stations.png) · [SVG](docs/de/stations.svg) |

Please credit [Taza Research](https://taza.ae/research/satellite/munich-summer-nights/) and Deutscher Wetterdienst (DWD). For land cover include the WorldCover credit below. The analysis and data are available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See [full sources and changes](NOTICE.md), [citation](CITATION.cff) and [software licence](LICENSE).

© ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium

Zanaga et al. (2022). [ESA WorldCover 10 m 2021 v200](https://doi.org/10.5281/zenodo.7254221).
