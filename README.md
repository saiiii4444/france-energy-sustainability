# France Energy & Sustainability Project

This repository analyzes energy consumption and sustainability in France using publicly available World Bank data. It focuses on indicators like electricity consumption per capita and the share of renewable energy in final energy consumption.

## Files

- `analysis.py`: Python script that fetches the latest data from the World Bank API, constructs a dataset and generates line charts for each indicator.
- `france_energy_data.csv`: Compiled dataset for France from 1990 onward with columns for electricity consumption per capita, renewable share of final energy consumption, energy intensity (MJ per $GDP), total energy use (kg of oil equivalent per capita) and an estimated CO2 emissions per capita metric.

## Running the analysis

1. Install dependencies: `pandas`, `matplotlib`, `requests`.
2. Run `analysis.py`. The script will download fresh data, update the CSV and output charts in the `plots` folder.
3. Open the generated charts in `plots/` to visually explore the trends.

## Key observations

- Electricity use per person has been declining since the mid-2000s, reflecting efficiency gains and economic shifts.
- The share of renewable energy in France's final energy consumption has risen gradually but remains below 20%, indicating continued reliance on other energy sources.
