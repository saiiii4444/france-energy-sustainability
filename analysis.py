"""analysis.py
====================

This script fetches energy and sustainability indicators for France from the World Bank
API, compiles them into a single data frame, derives an estimated carbon emissions
per capita metric, and produces simple line charts for each indicator.  Run this
script directly with Python to regenerate the CSV data file and the charts stored
in the ``plots`` directory.  The script relies only on the standard ``requests``
and ``pandas`` libraries plus ``matplotlib`` for plotting.

Indicators collected
--------------------

- **Electricity consumption per capita** (kWh): indicator code ``EG.USE.ELEC.KH.PC``.
- **Renewable energy share of final energy consumption** (%): indicator code
  ``EG.FEC.RNEW.ZS``.
- **Energy intensity level of primary energy** (MJ per $2021 PPP GDP): indicator
  code ``EG.EGY.PRIM.PP.KD``.  Lower values indicate greater efficiency.
- **Energy use per capita** (kg of oil equivalent): indicator code
  ``EG.USE.PCAP.KG.OE``.

The estimated carbon emissions per capita are derived from the energy use per
capita by assuming each kilogram of oil equivalent contains 41.868 MJ of energy
and that burning a unit of energy releases approximately 70 g CO₂ per MJ
(0.07 kg CO₂/MJ).  This produces a rough, order‑of‑magnitude estimate of
emissions and should not be interpreted as an exact measure.

Usage
-----

Run this script directly from the repository root:

.. code-block:: console

    python analysis.py

The script creates a CSV file ``france_energy_data.csv`` in the project
directory and writes the charts into a ``plots`` subfolder.

"""
import os
import requests
import pandas as pd
import matplotlib.pyplot as plt



def fetch_indicator(country: str, indicator: str, per_page: int = 100) -> list[tuple[int, float]]:
    """Fetch indicator data for a given country from the World Bank API.

    Parameters
    ----------
    country: str
        ISO‑3 country code (e.g. ``FRA`` for France).
    indicator: str
        World Bank indicator code.
    per_page: int, optional
        Maximum number of records to return (World Bank defaults to 50).

    Returns
    -------
    list of tuple[int, float]
        A list of (year, value) pairs for which the indicator has data.
    """
    url = (
        f"https://api.worldbank.org/v2/country/{country}/indicator/{indicator}"
        f"?format=json&per_page={per_page}"
    )
    resp = requests.get(url, timeout=30)
    resp.raise_for_status()
    data = resp.json()
    # The second element of the response contains the records
    records = data[1]
    result: list[tuple[int, float]] = []
    for entry in records:
        year = int(entry["date"])
        value = entry["value"]
        if value is not None:
            result.append((year, float(value)))
    return result



def build_dataset(country: str) -> pd.DataFrame:
    """Aggregate multiple indicators into a single DataFrame with derived metrics."""
    indicators = {
        "electricity_kwh_per_capita": "EG.USE.ELEC.KH.PC",
        "renewable_share_final": "EG.FEC.RNEW.ZS",
        "energy_intensity_mj_per_gdp": "EG.EGY.PRIM.PP.KD",
        "energy_use_kg_per_capita": "EG.USE.PCAP.KG.OE",
    }
    results: dict[str, list[tuple[int, float]]] = {}
    for name, code in indicators.items():
        results[name] = fetch_indicator(country, code)

    # Collect all years present across indicators
    years: set[int] = set()
    for series in results.values():
        for y, _ in series:
            years.add(y)
    rows: list[dict] = []
    for year in sorted(years):
        row: dict[str, float | int | None] = {"year": year}
        for name, series in results.items():
            # look up value for this year if present
            value = next((v for y, v in series if y == year), None)
            row[name] = value
        # derive estimated CO₂ emissions per capita (tonnes)
        kg_per_capita = row.get("energy_use_kg_per_capita")
        if kg_per_capita is not None:
            # conversion factor: 1 kg oil eq = 41.868 MJ; 0.07 kg CO₂/MJ; convert kg to tonnes
            factor = 41.868 * 0.07 / 1000
            row["estimated_co2_tonnes_per_capita"] = kg_per_capita * factor
        else:
            row["estimated_co2_tonnes_per_capita"] = None
        rows.append(row)
    return pd.DataFrame(rows)



def save_charts(df: pd.DataFrame, out_dir: str) -> None:
    """Generate line charts for each indicator and save them to out_dir."""
    os.makedirs(out_dir, exist_ok=True)
    plots = [
        ("electricity_kwh_per_capita", "Electric Power Consumption per Capita (kWh)"),
        ("renewable_share_final", "Renewable Energy Share (% of Final Energy Consumption)"),
        ("energy_intensity_mj_per_gdp", "Energy Intensity (MJ per $ PPP GDP)"),
        ("energy_use_kg_per_capita", "Energy Use per Capita (kg oil equivalent)"),
        ("estimated_co2_tonnes_per_capita", "Estimated CO₂ Emissions per Capita (tonnes)"),
    ]
    for col, title in plots:
        plt.figure()
        plt.plot(df["year"], df[col])
        plt.title(f"{title} – France")
        plt.xlabel("Year")
        plt.ylabel(title)
        plt.tight_layout()
        path = os.path.join(out_dir, f"{col}.png")
        plt.savefig(path)
        plt.close()



def main() -> None:
    df = build_dataset("FRA")
    # Save CSV
    csv_path = os.path.join(os.path.dirname(__file__), "france_energy_data.csv")
    df.to_csv(csv_path, index=False)
    # Save plots
    save_charts(df, os.path.join(os.path.dirname(__file__), "plots"))
    print(f"Data and charts saved in {os.path.dirname(csv_path)}")


if __name__ == "__main__":
    main()
