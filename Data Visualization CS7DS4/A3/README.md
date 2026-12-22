# When do the seasons arrive now?
 
An interactive visualization of how the timing of the seasons has shifted in 40 cities around the world. It compares daily mean temperatures in 1961 to 1990 with those in 1996 to 2025.
 
Live visualization: (https://pverma04.github.io/TCD_SCSS_MSc/Data%20Visualization%20CS7DS4/A3/web/)
 
## What it shows
 
The page has three views, and clicking a city in the map or the range chart updates all of them.
 
1. The world map shows where the warm season has lengthened most, counting both earlier spring warmth and later autumn warmth.
2. The range chart shows, for each city, how many days earlier spring warmth arrives and how many days later autumn warmth lasts, with likely ranges. A hollow mark means the shift could be zero. Seven cities have seasons too weak to measure (a yearly range under 5 °C), so they are listed separately.
3. The calendar warp shows the selected city in detail. Each line joins a date now to the date in 1961 to 1990 that had the same average temperature, and dark blocks mark temperatures with no match in the other period.
 
## Viewing it locally
 
Browsers won't let a page opened by double-clicking load its data files, so serve the `web/` folder instead:
 
- In VS Code, install the Live Server extension, right-click `web/index.html` and choose Open with Live Server.
- Or, from this folder in a terminal, run `python3 -m http.server 8000 -d web` and open <http://localhost:8000>.
 
The page is laid out at 1400 × 990 pixels, roughly A4 landscape, and scales to fit any window.
 
## Folder structure
 
```
data/
  download_cities.py      downloads the raw data (step 1)
  city_temperatures.csv   daily mean temperature, 1950–2025, one column per city
  cities.csv              city names, countries, continents, climate groups, coordinates
analysis/
  compute_shifts.py       turns the raw data into the web page's data files (step 2)
web/
  index.html, style.css   the page
  common.js               shared colours, labels and wording
  map.js, range.js, warp.js   the three views
  main.js                 loads the data and links the views
  data/                   files made by compute_shifts.py, plus the world map outlines
```
 
## Rebuilding the data
 
You need Python 3 with `numpy` and `pandas` (`pip install numpy pandas`).
 
```
python3 data/download_cities.py      # about an hour on Open-Meteo's free tier; safe to stop and re-run
python3 analysis/compute_shifts.py   # a few seconds; writes web/data/cities.json and web/data/warp.json
```
 
`data/city_data/` is a download cache and is not part of the repository.
 
## Method
 
1. The analysis compares two 30-year periods. The baseline is 1961 to 1990, the WMO reference period, which also avoids the years before 1967 when ERA5 runs cold over land. The recent period is 1996 to 2025.
2. For each period, every calendar day is averaged across its 30 years, then smoothed with a two-harmonic seasonal curve.
3. The spring shift is how many days earlier the recent curve reaches each temperature on the warming side of the year, averaged over the middle half of the city's 1961 to 1990 yearly range. The autumn shift does the same on the cooling side. Using only the middle half avoids the flat tops of winter and summer, where a small warming moves the matching date by weeks.
4. Likely ranges are 95% bootstrap intervals, from resampling the years in each period 1,000 times.
5. Cities with a 1961 to 1990 yearly range under 5 °C are marked as too weak to measure.
 
## Data sources and tools
 
- Temperature comes from the ERA5 reanalysis (ECMWF and the Copernicus Climate Change Service), through the [Open-Meteo Historical Weather API](https://open-meteo.com/), under a CC BY 4.0 licence. Contains modified Copernicus Climate Change Service information.
- Map outlines come from Natural Earth (public domain), through the `world-atlas` package (ISC licence).
- The analysis uses Python with numpy and pandas, and the visualization uses D3.js v7 and topojson-client.
 