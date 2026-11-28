# Environmental Dataset Documentation & Data Dictionary

**Project Title:** Weather-Aware Air-Pollution Exposure Equity Analysis System for Decision Support  
**Problem ID:** SIH26082 | **Course Outcomes:** CO3, CO4, CO5  
**Target Variable:** `aqi` (Air Quality Index, continuous 0–500)

---

## 1. Dataset Overview

This dataset captures multi-pollutant environmental telemetry alongside localized meteorological observations across 12 distinct urban micro-environments. The localities are stratified into three distinct **Monitoring Station Density Tiers** (High, Medium, and Low) to facilitate both localized AQI prediction (Objective 1) and empirical Environmental Justice & Fairness Evaluation (Objective 2).

> [!IMPORTANT]
> **Synthetic Data Disclosure**: In strict accordance with the project guidelines, this dataset is a high-fidelity synthetic benchmark calibrated to real-world urban atmospheric physics (dispersion dynamics, wet scavenging, thermal stagnation) and Indian Central Pollution Control Board (CPCB) NAQI formulations. Synthetic benchmarks guarantee reproducible experimentation and evaluation of algorithmic equity without misrepresenting unverified sensors as real field observations. Synthetic data cannot establish real-world environmental fairness outcomes in live communities without ground-truth sensor telemetry validation.

---

## 2. Complete Data Dictionary

| Column Name | Data Type | Units / Format | Physical Meaning / Description | Range / Values |
| :--- | :--- | :--- | :--- | :--- |
| `record_id` | String | `REC-XXXXXX` | Unique sequential observation identifier | `REC-000001` to `REC-003000` |
| `locality_id` | String | Categorical | Unique administrative locality identifier | `LOC-01` to `LOC-12` |
| `locality_name` | String | Text | Descriptive name of Punjab / LPU locality | e.g. LPU Campus (Chaheru, Phagwara), Jalandhar Civil Lines |
| `latitude` | Float | Decimal Degrees (°N) | Geographic latitude coordinate (Doaba Punjab) | 31.0180° to 31.4410° |
| `longitude` | Float | Decimal Degrees (°E) | Geographic longitude coordinate (Doaba Punjab) | 75.3821° to 75.7880° |
| `timestamp` | Datetime | `YYYY-MM-DD HH:MM:SS` | Timestamp of observation | 2026-01-01 to 2026-04-03 |
| `temperature_c` | Float | Celsius (°C) | Ambient dry-bulb air temperature | 5.0 to 48.0 °C |
| `relative_humidity_pct` | Float | Percentage (%) | Relative humidity of air | 15.0% to 98.0% |
| `wind_speed_mps` | Float | Meters per second (m/s) | Surface wind speed | 0.4 to 15.0 m/s |
| `wind_direction_deg` | Float | Degrees (°) | Wind azimuth angle (0° = North) | 0.0° to 359.9° |
| `rainfall_mm` | Float | Millimeters (mm) | Precipitation accumulated in interval | 0.0 to 75.0 mm |
| `pm2_5_ugm3` | Float | $\mu g / m^3$ | Fine inhalable particles ($\le 2.5 \mu m$) | 5.0 to 500.0 $\mu g/m^3$ |
| `pm10_ugm3` | Float | $\mu g / m^3$ | Inhalable particulate matter ($\le 10 \mu m$) | 10.0 to 750.0 $\mu g/m^3$ |
| `no2_ugm3` | Float | $\mu g / m^3$ | Nitrogen Dioxide gas concentration | 2.0 to 250.0 $\mu g/m^3$ |
| `so2_ugm3` | Float | $\mu g / m^3$ | Sulfur Dioxide gas concentration | 1.0 to 180.0 $\mu g/m^3$ |
| `co_mgm3` | Float | $mg / m^3$ | Carbon Monoxide concentration | 0.1 to 15.0 $mg/m^3$ |
| `o3_ugm3` | Float | $\mu g / m^3$ | Surface Tropospheric Ozone concentration | 5.0 to 250.0 $\mu g/m^3$ |
| `station_density_per_sqkm` | Float | Stations / $km^2$ | Active continuous monitoring sensors per area | 0.4 to 5.8 stations/$km^2$ |
| `monitoring_density_category`| String | Categorical | Monitoring tier: Low ($\le 1.2$), Medium (1.2–3.0), High ($> 3.0$) | `High`, `Medium`, `Low` |
| `aqi` | Float | Index (0–500) | **Target Variable**: Continuous Air Quality Index | 15.0 to 500.0 |

---

## 3. Monitoring Density Stratification

- **High Density ($\ge 3.0$ stations/$km^2$)**: 4 Localities (`LOC-01`, `LOC-02`, `LOC-03`, `LOC-04`). Characterized by dense commercial/industrial sensor grids, real-time spatial calibration, and low interpolation variance.
- **Medium Density ($1.2$ to $3.0$ stations/$km^2$)**: 4 Localities (`LOC-05`, `LOC-06`, `LOC-07`, `LOC-08`). Residential and institutional corridors with standard urban telemetry coverage.
- **Low Density ($< 1.2$ stations/$km^2$)**: 4 Localities (`LOC-09`, `LOC-10`, `LOC-11`, `LOC-12`). Peri-urban edges, informal riverbed settlements, and agrarian boundaries with sparse sensor coverage and elevated spatial uncertainty.
