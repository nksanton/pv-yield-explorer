"""Run PV Yield Explorer in an interactive terminal."""

import sys

from pv_yield_core import (
    ANNUAL_COLUMN,
    DAILY_COLUMN,
    FIXED_NOTE,
    MONTHLY_COLUMN,
    POWER_COLUMN,
    annual_production_table,
    read_study_inputs,
    simplified_study,
)


def print_results(power_table, production_table):
    total_rows = production_table["Surface"].eq("Total")
    monthly_total = production_table.loc[total_rows].drop(columns="Surface")
    monthly_by_surface = production_table.loc[~total_rows].copy()
    monthly_by_surface.loc[monthly_by_surface["Month"].duplicated(), "Month"] = ""
    annual_summary = annual_production_table(production_table)

    column_labels = {
        POWER_COLUMN: "Power (kWp)",
        MONTHLY_COLUMN: "Avg. kWh/month",
        DAILY_COLUMN: "Avg. kWh/day",
        ANNUAL_COLUMN: "Total kWh/year",
    }
    tables = (
        ("Installed power", power_table),
        ("Monthly and mean daily production (all surfaces)", monthly_total),
        ("Monthly and mean daily production by surface", monthly_by_surface),
        ("Annual production summary", annual_summary),
    )
    for heading, table in tables:
        print(f"\n{heading}")
        print(table.rename(columns=column_labels).to_string(
            index=False, float_format="{:.2f}".format
        ))


def main():
    print("PV Yield Explorer")
    print(FIXED_NOTE)
    try:
        latitude, longitude, surfaces = read_study_inputs()
        print("\nCalculating with PVGIS…", flush=True)
        power_table, production_table, _ = simplified_study(latitude, longitude, surfaces)
        print_results(power_table, production_table)
    except (ValueError, RuntimeError) as exc:
        print(f"\nError: {exc}", file=sys.stderr)
        return 2
    except (EOFError, KeyboardInterrupt):
        print("\nCalculation cancelled.", file=sys.stderr)
        return 130
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
