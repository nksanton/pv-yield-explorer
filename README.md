# PV Yield Explorer

A Python notebook that estimates solar electricity production for a photovoltaic installation with several surfaces at one location. Model a roof, façade, canopy, or greenhouse section with its own panel count, module power, tilt, and azimuth.

The project grew out of a university thesis case study on greenhouse photovoltaics. The same workflow applies to other fixed-mount PV installations.

## What you get

| Output | What it shows |
| --- | --- |
| Total production | Average monthly production (kWh/month) and average daily production (kWh/day) for the whole installation, from January through December |
| Production by surface | Installed power (kWp) and the two production figures for each surface and month |
| Annual production summary | Annual energy (kWh/year), average monthly energy, and average daily energy for each surface and the whole installation |

## Run the notebook

### Google Colab

1. Download [pv_yield_explorer.ipynb](pv_yield_explorer.ipynb).
2. Open [Google Colab](https://colab.research.google.com/) and use **File → Upload notebook**.
3. Choose **Runtime → Run all**.

### Local JupyterLab

From the repository folder, install the dependencies and open the notebook.

```bash
python -m pip install -r requirements.txt jupyterlab
jupyter lab pv_yield_explorer.ipynb
```

Run all cells, enter the location once, and add the surfaces you want to model with **Add surface**. The first surface is ready to fill in. Choose **Calculate** to fetch the estimates. An internet connection and a location covered by PVGIS-SARAH3 are required.

## Example · Ierapetra, Greece

This hypothetical 13 kWp installation uses a shared location at **35.02381° N, 25.77396° E**.

| Surface | Panel count | Power per panel (Wp) | Tilt from horizontal | Azimuth clockwise from north |
| --- | ---: | ---: | ---: | ---: |
| South roof | 12 | 500 | 25° | 180° |
| East roof | 8 | 500 | 25° | 90° |
| West façade | 6 | 500 | 90° | 270° |

A sample run for these inputs estimated **19,190.27 kWh/year** in total. The previews show the filled form and extracts from the results.

![Filled form with three PV surfaces in Ierapetra](images/example-inputs.png)

![Monthly production totals and the annual summary for the Ierapetra example](images/example-results.png)

## Method and assumptions

The notebook runs a PVGIS 5.3 `PVcalc` request for each surface, then adds the surface estimates for each month. The model uses PVGIS-SARAH3, crystalline silicon (2025), horizon shading, ventilated mounting, and 14% system losses.

Annual production is the sum of the 12 monthly estimates. Average monthly production is annual production divided by 12, and average daily production uses a 365-day reference year.

Data and calculation model provided by the European Commission’s Joint Research Centre. [PVGIS API documentation](https://joint-research-centre.ec.europa.eu/photovoltaic-geographical-information-system-pvgis/using-pvgis-5/api-non-interactive-service_en) · [Grid-connected PV calculation](https://joint-research-centre.ec.europa.eu/photovoltaic-geographical-information-system-pvgis/using-pvgis-5/pvgis-5-tools/grid-connected-pv_en)
