# PV Yield Explorer

A Python tool that estimates solar electricity production for a photovoltaic installation with several surfaces at one location. Model a roof, facade, canopy, or greenhouse section with its own panel count, module power, tilt, and azimuth.

The project grew out of a university thesis case study on greenhouse photovoltaics. The same workflow applies to other fixed-mount PV installations.

## What you get

| Output | What it shows |
| --- | --- |
| Total production | Average monthly production (kWh/month) and average daily production (kWh/day) for the whole installation, from January through December |
| Production by surface | Installed power (kWp) and the two production figures for each surface and month |
| Annual production summary | Annual energy (kWh/year), average monthly energy, and average daily energy for each surface and the whole installation |

## How to run PV Yield Explorer

### Google Colab

1. [Open the notebook in Google Colab](https://colab.research.google.com/github/nksanton/pv-yield-explorer/blob/main/pv_yield_explorer.ipynb). You can also download [the notebook](pv_yield_explorer.ipynb) and upload it using **File → Upload notebook**.
2. Choose **Runtime → Run all**.
3. Enter the location. Use **Add surface** for each additional surface, then choose **Calculate**.

### Python terminal

Download or clone this repository. Open a terminal in the repository folder and run the following commands.

```bash
python -m pip install -r requirements.txt
python pv_yield_cli.py
```

Enter the latitude, longitude, and number of surfaces. For each surface, give its panel count, panel power in Wp, tilt, and compass azimuth. The surface name is optional. The terminal prints the installed power, monthly and mean daily results, and annual summary for the surfaces and the whole installation.

Both methods require an internet connection to PVGIS and a location covered by PVGIS-SARAH3.

## Example · Ierapetra, Greece

This hypothetical 13 kWp installation uses a shared location at **35.02381° N, 25.77396° E**.

| Surface | Panel count | Power per panel (Wp) | Tilt from horizontal | Azimuth clockwise from north |
| --- | ---: | ---: | ---: | ---: |
| South roof | 12 | 500 | 25° | 180° |
| East roof | 8 | 500 | 25° | 90° |
| West facade | 6 | 500 | 90° | 270° |

A sample run for these inputs estimated **19,190.27 kWh/year** in total. The previews show the filled form and extracts from the results.

### Input data · PV surface settings

![Filled form with three PV surfaces in Ierapetra](images/colab/example-inputs.png)

---

### Output data · Production results

![Monthly production totals and the annual summary for the Ierapetra example](images/colab/example-results.png)

## Method and assumptions

Both interfaces run a PVGIS 5.3 `PVcalc` request for each surface, then add the surface estimates for each month. The model uses PVGIS-SARAH3, crystalline silicon (2025), horizon shading, ventilated mounting, and 14% system losses.

Annual production is the sum of the 12 monthly estimates. Average monthly production is annual production divided by 12, and average daily production uses a 365-day reference year.

The shared calculations live in [`pv_yield/core.py`](pv_yield/core.py). After editing that file, run `python tools/sync_notebook.py` to bundle the updated code into the standalone Colab notebook.

Data and calculation model provided by the European Commission’s Joint Research Centre. [PVGIS API documentation](https://joint-research-centre.ec.europa.eu/photovoltaic-geographical-information-system-pvgis/using-pvgis-5/api-non-interactive-service_en) · [Grid-connected PV calculation](https://joint-research-centre.ec.europa.eu/photovoltaic-geographical-information-system-pvgis/using-pvgis-5/pvgis-5-tools/grid-connected-pv_en)
