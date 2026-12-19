"""PVGIS calculations and input fields shared by the notebook and CLI."""

import json
import math
import time
from urllib import error, parse, request

import pandas as pd

PVGIS_URL = "https://re.jrc.ec.europa.eu/api/v5_3/PVcalc"
SELECTED_MONTHS = (
    (1, "January"),
    (2, "February"),
    (3, "March"),
    (4, "April"),
    (5, "May"),
    (6, "June"),
    (7, "July"),
    (8, "August"),
    (9, "September"),
    (10, "October"),
    (11, "November"),
    (12, "December"),
)
POWER_COLUMN = "Installed power (kWp)"
MONTHLY_COLUMN = "Avg. monthly production (kWh/month)"
DAILY_COLUMN = "Avg. daily production (kWh/day)"
ANNUAL_COLUMN = "Annual production (kWh/year)"
DAYS_PER_REFERENCE_YEAR = 365
PV_TECHNOLOGIES = {
    1: ("Crystalline silicon 2025", "crystSi2025"),
    2: ("Crystalline silicon", "crystSi"),
    3: ("CIS", "CIS"),
    4: ("CdTe", "CdTe"),
    5: ("Unknown technology", "Unknown"),
}
RADIATION_DATABASES = {
    1: ("PVGIS-SARAH3", "PVGIS-SARAH3"),
    2: ("PVGIS-ERA5", "PVGIS-ERA5"),
}
MOUNTING = {
    1: ("Ventilated mounting", "free"),
    2: ("Building-integrated", "building"),
}

# Only the five agreed settings are fixed.
FIXED_COMMON = {
    "pv_technology": "crystSi2025",
    "radiation_database": "PVGIS-SARAH3",
    "use_horizon": 1,
}
FIXED_SURFACE = {"mounting": "free", "loss_percent": 14}
SURFACE_FIELDS = (
    ("name", "Surface name (optional)"),
    ("panel_count", "Panel count"),
    ("panel_power_wp", "Power per panel (Wp)"),
    ("tilt_deg", "Tilt from horizontal (°)"),
    ("azimuth_deg", "Azimuth clockwise from North (°)"),
)
HINT = "Tilt: 0° horizontal, 90° vertical. Azimuth: 0° North, 90° East, 180° South, 270° West."
FIXED_NOTE = ("Fixed settings: Crystalline silicon 2025 · PVGIS-SARAH3 · horizon shading enabled · "
              "ventilated mounting · system losses 14%.")


def valid_number(value, label, minimum, maximum=None):
    if isinstance(value, bool) or not isinstance(value, (str, int, float)):
        raise ValueError(f"{label}: enter a number.")
    if isinstance(value, str):
        value = value.strip().replace(",", ".")
        if not value:
            raise ValueError(f"{label}: this field is required.")
    try:
        value = float(value)
    except (ValueError, OverflowError) as exc:
        raise ValueError(f"{label}: enter a valid number.") from exc
    if not math.isfinite(value):
        raise ValueError(f"{label}: enter a finite number.")
    if value < minimum or (maximum is not None and value > maximum):
        bounds = (
            f"{minimum:g} to {maximum:g}"
            if maximum is not None
            else f"at least {minimum:g}"
        )
        raise ValueError(f"{label}: allowed range: {bounds}.")
    return value


def make_parameters(common, surface):
    latitude = valid_number(common["latitude"], "Latitude", -90, 90)
    longitude = valid_number(common["longitude"], "Longitude", -180, 180)
    count = valid_number(surface["panel_count"], "Panel count", 1)
    if not count.is_integer():
        raise ValueError("Panel count must be an integer.")
    watts = valid_number(surface["panel_power_wp"], "Power per panel (Wp)", 0)
    if watts <= 0:
        raise ValueError("Power per panel must be greater than zero.")
    peakpower = count * watts / 1000
    if not math.isfinite(peakpower) or peakpower <= 0:
        raise ValueError("Installed power is outside the numeric range.")
    tilt = valid_number(surface["tilt_deg"], "Tilt", 0, 90)
    azimuth = valid_number(surface["azimuth_deg"], "Azimuth", 0, 360)
    losses = valid_number(surface["loss_percent"], "System losses (%)", 0, 100)
    if losses == 100:
        raise ValueError("System losses must be less than 100%.")
    if surface["mounting"] not in {item[1] for item in MOUNTING.values()}:
        raise ValueError("Select a mounting type.")
    if common["pv_technology"] not in {item[1] for item in PV_TECHNOLOGIES.values()}:
        raise ValueError("Select a panel technology.")
    if common["radiation_database"] not in {item[1] for item in RADIATION_DATABASES.values()}:
        raise ValueError("Select a radiation database.")
    horizon = common["use_horizon"]
    if isinstance(horizon, bool) or not isinstance(horizon, int) or horizon not in (0, 1):
        raise ValueError("Select whether to include horizon shading.")
    return {
        "lat": latitude,
        "lon": longitude,
        "peakpower": peakpower,
        "angle": tilt,
        "aspect": (azimuth % 360) - 180,
        "mountingplace": surface["mounting"],
        "loss": losses,
        "pvtechchoice": common["pv_technology"],
        "raddatabase": common["radiation_database"],
        "usehorizon": horizon,
        "fixed": 1,
        "optimalangles": 0,
        "optimalinclination": 0,
        "outputformat": "json",
    }


def fetch_pvgis(parameters):
    url = PVGIS_URL + "?" + parse.urlencode(parameters)
    retry_statuses = {429, 500, 502, 503, 504, 529}
    for attempt in range(3):
        try:
            with request.urlopen(url, timeout=30) as response:
                payload = json.loads(response.read().decode("utf-8"))
            if not isinstance(payload, dict):
                raise RuntimeError("PVGIS returned an unexpected response.")
            if "outputs" not in payload and "message" in payload:
                raise RuntimeError(f"PVGIS: {payload['message']}")
            return payload
        except error.HTTPError as exc:
            if exc.code in retry_statuses and attempt < 2:
                exc.close()
                time.sleep(attempt + 1)
                continue
            try:
                details = json.loads(exc.read().decode("utf-8")).get("message", "")
            except (ValueError, AttributeError, UnicodeDecodeError):
                details = ""
            finally:
                exc.close()
            raise RuntimeError(f"PVGIS HTTP error {exc.code}. {details}".strip()) from exc
        except (error.URLError, TimeoutError, ConnectionError) as exc:
            if attempt < 2:
                time.sleep(attempt + 1)
                continue
            raise RuntimeError("Could not connect to PVGIS. Check your internet connection.") from exc
        except (ValueError, UnicodeDecodeError) as exc:
            raise RuntimeError("PVGIS did not return valid JSON data.") from exc


def selected_yields(payload):
    try:
        rows = payload["outputs"]["monthly"]["fixed"]
        if not isinstance(rows, list) or len(rows) != 12:
            raise ValueError("Invalid monthly data.")
        values = {}
        for row in rows:
            month = row["month"]
            if isinstance(month, bool) or not isinstance(month, int) or not 1 <= month <= 12:
                raise ValueError("Invalid month.")
            if month in values:
                raise ValueError("Duplicate month.")
            values[month] = {
                "daily": valid_number(row["E_d"], "Daily production", 0),
                "monthly": valid_number(row["E_m"], "Monthly production", 0),
            }
        return {month: values[month] for month, _ in SELECTED_MONTHS}
    except (KeyError, TypeError, ValueError, OverflowError) as exc:
        raise RuntimeError("The PVGIS response does not contain valid monthly data.") from exc


def calculate_study(common, surfaces):
    if not isinstance(surfaces, (list, tuple)) or not surfaces:
        raise ValueError("Enter at least one surface.")

    labels, parameters = [], []
    for index, surface in enumerate(surfaces, start=1):
        label = f"Surface {index}"
        try:
            name = surface.get("name", "")
            if not isinstance(name, str):
                raise ValueError("Surface name must be text.")
            name = name.strip()
            if name:
                label = f"{label} — {name}"
            parameters.append(make_parameters(common, surface))
        except ValueError as exc:
            raise ValueError(f"{label}: {exc}") from exc
        labels.append(label)

    yields = []
    for label, item in zip(labels, parameters):
        try:
            yields.append(selected_yields(fetch_pvgis(item)))
        except RuntimeError as exc:
            raise RuntimeError(f"{label}: {exc}") from exc

    power_rows = [
        {"Surface": label, POWER_COLUMN: item["peakpower"]}
        for label, item in zip(labels, parameters)
    ]
    production_rows = []
    try:
        power_rows.append({
            "Surface": "Total",
            POWER_COLUMN: math.fsum(item["peakpower"] for item in parameters),
        })
        for month, name in SELECTED_MONTHS:
            for label, values in zip(labels, yields):
                production_rows.append({
                    "Month": name,
                    "Surface": label,
                    MONTHLY_COLUMN: values[month]["monthly"],
                    DAILY_COLUMN: values[month]["daily"],
                })
            production_rows.append({
                "Month": name,
                "Surface": "Total",
                MONTHLY_COLUMN: math.fsum(item[month]["monthly"] for item in yields),
                DAILY_COLUMN: math.fsum(item[month]["daily"] for item in yields),
            })
    except OverflowError as exc:
        raise RuntimeError("The total result is outside the numeric range.") from exc
    return pd.DataFrame(power_rows), pd.DataFrame(production_rows), parameters


def annual_production_table(production_table):
    monthly_yields = production_table.groupby("Surface", sort=False)[MONTHLY_COLUMN]
    try:
        annual_yields = monthly_yields.agg(math.fsum).rename(ANNUAL_COLUMN)
    except OverflowError as exc:
        raise RuntimeError("The annual result is outside the numeric range.") from exc

    summary = annual_yields.reset_index()
    summary[MONTHLY_COLUMN] = summary[ANNUAL_COLUMN] / len(SELECTED_MONTHS)
    summary[DAILY_COLUMN] = summary[ANNUAL_COLUMN] / DAYS_PER_REFERENCE_YEAR
    return summary[["Surface", MONTHLY_COLUMN, DAILY_COLUMN, ANNUAL_COLUMN]]


def simplified_study(latitude, longitude, surfaces):
    common = dict(latitude=latitude, longitude=longitude, **FIXED_COMMON)
    fixed_surfaces = [{**row, **FIXED_SURFACE} for row in surfaces]
    return calculate_study(common, fixed_surfaces)


def read_study_inputs():
    """Read a site and its PV surfaces from an interactive prompt."""
    def ask(label):
        value = input(f"{label}: ").strip()
        if not value:
            raise ValueError(f"{label}: enter a value.")
        return value

    latitude = ask("Latitude")
    longitude = ask("Longitude")
    count_error = "Enter a positive whole number of surfaces."
    try:
        count = int(ask("Number of surfaces"))
    except ValueError as exc:
        raise ValueError(count_error) from exc
    if count < 1:
        raise ValueError(count_error)
    print(HINT)
    surfaces = []
    for index in range(1, count + 1):
        print(f"Surface {index}")
        surfaces.append({
            key: input(f"{label}: ").strip() if key == "name" else ask(label)
            for key, label in SURFACE_FIELDS
        })
    return latitude, longitude, surfaces
