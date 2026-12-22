# PV Surface Yield

A Python tool that estimates solar electricity production for a photovoltaic installation with several surfaces at one location. Model a roof, facade, canopy, or greenhouse section with its own panel count, module power, tilt, and azimuth.

The project grew out of a university thesis case study on greenhouse photovoltaics. The same workflow applies to other fixed-mount PV installations.

## What you get

| Output | What it shows |
| --- | --- |
| Total production | Average monthly production (kWh/month) and average daily production (kWh/day) for the whole installation, from January through December |
| Production by surface | Installed power (kWp) and the two production figures for each surface and month |
| Annual production summary | Annual energy (kWh/year), average monthly energy, and average daily energy for each surface and the whole installation |

## How to run PV Surface Yield

### Google Colab

1. [Open the notebook in Google Colab](https://colab.research.google.com/github/nksanton/pv-surface-yield/blob/main/pv_surface_yield.ipynb). You can also download [the notebook](pv_surface_yield.ipynb) and upload it using **File → Upload notebook**.
2. Choose **Runtime → Run all**.
3. Enter the location. Use **Add surface** for each additional surface, then choose **Calculate**.

### Python terminal

Download or clone this repository. Open a terminal in the repository folder and run the following commands.

```bash
python -m pip install -r requirements.txt
python pv_yield_cli.py
```

Follow the prompts using the [input guide](#what-to-enter). The terminal prints the installed power, monthly and mean daily results, and annual summary for the surfaces and the whole installation.

Both methods require an internet connection to PVGIS and a location covered by PVGIS-SARAH3.

## What to enter

Enter the site coordinates once. Use a separate surface for each group of panels that has a different tilt, azimuth, or rated power per panel.

| Field | What to enter | Example |
| --- | --- | --- |
| Latitude (°) | Site latitude in decimal degrees from −90 to 90. Use positive values for north and negative values for south. | `35.02381` |
| Longitude (°) | Site longitude in decimal degrees from −180 to 180. Use positive values for east and negative values for west. | `25.77396` |
| Number of surfaces | In the terminal, enter a positive whole number. In Colab, use **Add surface** for each surface after the first. | `3` for the two roof slopes and the west facade |
| Surface name (optional) | A label that helps you identify the surface in the results. You can leave this field blank. | `South roof` |
| Panel count | The number of panels on this surface. Enter a whole number of at least 1. | `12` |
| Power per panel (Wp) | The rated power of one panel in watts-peak (Wp), as shown on its datasheet. | `500` |
| Tilt from horizontal (°) | The angle of the panels from horizontal. Use `0` for flat panels and `90` for vertical panels. | `25` |
| Azimuth clockwise from North (°) | The direction the panels face, measured clockwise from north. Enter `0` or `360` for north, `90` for east, `180` for south, and `270` for west. | `180` for the south roof |

For the south roof in the example, 12 panels rated at 500 Wp each give an installed power of **6 kWp**. Enter `12` and `500` in their respective fields.

## Example · Ierapetra, Greece

This hypothetical 13 kWp installation uses a shared location at **35.02381° N, 25.77396° E**.

| Surface | Panel count | Power per panel (Wp) | Tilt from horizontal | Azimuth clockwise from north |
| --- | ---: | ---: | ---: | ---: |
| South roof | 12 | 500 | 25° | 180° |
| East roof | 8 | 500 | 25° | 90° |
| West facade | 6 | 500 | 90° | 270° |

A sample run for these inputs estimated **19,190.27 kWh/year** in total. The previews show the filled form and the full results.

### Input data · PV surface settings

![Filled form with three PV surfaces in Ierapetra](images/colab/example-inputs.png)

---

### Output data · Production results

![Monthly and mean daily production for each surface and the whole installation, plus the annual summary for the Ierapetra example](images/colab/example-results.png)

## Method and assumptions

Both interfaces run a PVGIS 5.3 `PVcalc` request for each surface, then add the surface estimates for each month. The model uses PVGIS-SARAH3, crystalline silicon (2025), horizon shading, ventilated mounting, and 14% system losses.

Annual production is the sum of the 12 monthly estimates. Average monthly production is annual production divided by 12, and average daily production uses a 365-day reference year.

The shared calculations live in [`pv_yield/core.py`](pv_yield/core.py). After editing that file, run `python tools/sync_notebook.py` to bundle the updated code into the standalone Colab notebook.

Data and calculation model provided by the European Commission’s Joint Research Centre. [PVGIS API documentation](https://joint-research-centre.ec.europa.eu/photovoltaic-geographical-information-system-pvgis/using-pvgis-5/api-non-interactive-service_en) · [Grid-connected PV calculation](https://joint-research-centre.ec.europa.eu/photovoltaic-geographical-information-system-pvgis/using-pvgis-5/pvgis-5-tools/grid-connected-pv_en)
