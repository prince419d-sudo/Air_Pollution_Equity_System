"""
Synthetic Environmental Dataset Generator
Simulates realistic urban environmental, meteorological, and pollutant dynamics
across diverse monitoring station densities for equity and fairness analysis.
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import sys
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import RAW_DATA_PATH, RANDOM_SEED

def generate_environmental_dataset(num_days: int = 120, samples_per_day: int = 24) -> pd.DataFrame:
    """
    Generates a high-fidelity synthetic benchmark dataset of urban air quality.
    
    Localities are stratified across three monitoring density tiers:
      - High Density (>= 3.5 stations/sqkm): dense sensor coverage, low spatial interpolation noise.
      - Medium Density (1.5 - 3.0 stations/sqkm): moderate coverage, typical urban noise.
      - Low Density (<= 1.0 station/sqkm): sparse coverage, higher microclimatic variance.
    """
    np.random.seed(RANDOM_SEED)

    # 12 Distinct Urban Localities with defined geographic and monitoring characteristics
    localities = [
        # High Density Localities (Central Business District, Tech Park, Industrial Corridor)
        {"id": "LOC-01", "name": "Connaught Central Core", "lat": 28.6315, "lon": 77.2167, "density": 5.4, "tier": "High", "base_pollution": 1.25},
        {"id": "LOC-02", "name": "Okhla Industrial Phase-III", "lat": 28.5355, "lon": 77.2728, "density": 4.8, "tier": "High", "base_pollution": 1.45},
        {"id": "LOC-03", "name": "Cyber City Tech Corridor", "lat": 28.4950, "lon": 77.0895, "density": 4.1, "tier": "High", "base_pollution": 1.15},
        {"id": "LOC-04", "name": "Diplomatic Chanakya Enclave", "lat": 28.5983, "lon": 77.1925, "density": 5.8, "tier": "High", "base_pollution": 0.85},

        # Medium Density Localities (Residential, Institutional, Commercial Transit)
        {"id": "LOC-05", "name": "North Campus University Belt", "lat": 28.6900, "lon": 77.2100, "density": 2.6, "tier": "Medium", "base_pollution": 1.05},
        {"id": "LOC-06", "name": "East Mayur Mixed Ward", "lat": 28.6080, "lon": 77.2980, "density": 2.2, "tier": "Medium", "base_pollution": 1.20},
        {"id": "LOC-07", "name": "South Saket Metro Suburb", "lat": 28.5244, "lon": 77.2066, "density": 2.8, "tier": "Medium", "base_pollution": 0.95},
        {"id": "LOC-08", "name": "West Janakpuri Residential Sector", "lat": 28.6219, "lon": 77.0878, "density": 1.8, "tier": "Medium", "base_pollution": 1.10},

        # Low Density Localities (Peri-urban, Riverbed settlements, Rural fringe, Brick kiln belt)
        {"id": "LOC-09", "name": "Narela Peri-Urban Edge", "lat": 28.8527, "lon": 77.0934, "density": 0.7, "tier": "Low", "base_pollution": 1.35},
        {"id": "LOC-10", "name": "Yamuna Khadar Riverbed Hamlet", "lat": 28.6710, "lon": 77.2650, "density": 0.4, "tier": "Low", "base_pollution": 1.10},
        {"id": "LOC-11", "name": "Bawana Rural-Industrial Border", "lat": 28.7980, "lon": 77.0320, "density": 0.8, "tier": "Low", "base_pollution": 1.50},
        {"id": "LOC-12", "name": "Najafgarh Western Agricultural Fringe", "lat": 28.6120, "lon": 76.9850, "density": 0.5, "tier": "Low", "base_pollution": 0.90},
    ]

    records = []
    start_date = datetime(2026, 1, 1, 0, 0)
    total_time_steps = 250  # 250 temporal observation intervals per locality = 3000 rows total

    for t_step in range(total_time_steps):
        current_time = start_date + timedelta(hours=t_step * 3)
        hour = current_time.hour
        day_of_year = current_time.timetuple().tm_yday

        # Meteorological seasonal & diurnal baselines
        # Seasonal temp cycle (cool in Jan/Feb, peak in May/June)
        seasonal_temp = 18.0 + 15.0 * np.sin(2 * np.pi * (day_of_year - 20) / 365)
        # Diurnal temp cycle (coldest at 4 AM, hottest at 2 PM)
        diurnal_temp = 6.0 * np.sin(2 * np.pi * (hour - 8) / 24)
        base_temp = seasonal_temp + diurnal_temp

        # Diurnal humidity (inversely correlated with temperature)
        base_rh = np.clip(85.0 - (base_temp - 10.0) * 1.8 + np.random.normal(0, 5.0), 20.0, 95.0)

        # Wind speed (breezier in afternoon, calm at night)
        diurnal_wind = 1.5 + 2.0 * max(0, np.sin(np.pi * (hour - 6) / 14))
        base_wind_speed = np.clip(diurnal_wind + np.random.exponential(1.5), 0.5, 14.0)

        # Wind direction (predominant north-westerly with fluctuations)
        base_wind_dir = (300.0 + np.random.normal(0, 45.0)) % 360.0

        # Periodic rainfall events (mostly dry winter/pre-monsoon, occasional downpours)
        is_rain_day = (day_of_year % 14 == 0) and (np.random.rand() > 0.4)
        base_rain = np.random.exponential(8.0) if is_rain_day else 0.0
        base_rain = round(float(np.clip(base_rain, 0.0, 75.0)), 1)

        for loc in localities:
            # Add microclimate locality-specific perturbations
            loc_temp = round(float(np.clip(base_temp + np.random.normal(0, 1.2), 5.0, 48.0)), 1)
            loc_rh = round(float(np.clip(base_rh + np.random.normal(0, 3.0), 15.0, 98.0)), 1)
            loc_wind = round(float(np.clip(base_wind_speed + np.random.normal(0, 0.6), 0.4, 15.0)), 2)
            loc_wind_dir = round(float((base_wind_dir + np.random.normal(0, 15.0)) % 360.0), 1)
            loc_rain = base_rain if np.random.rand() > 0.2 else 0.0

            # Atmospheric dispersion factor: High wind & high temp disperse pollutants
            # Inversion / stagnation: Low wind (<2 m/s) + high humidity (>75%) traps pollutants
            dispersion_factor = max(0.3, (loc_wind / 3.0) * (loc_temp / 25.0))
            stagnation_factor = 1.6 if (loc_wind < 2.0 and loc_rh > 70.0) else 1.0
            wet_scavenging = np.exp(-loc_rain / 8.0)  # Rain washes particulates

            # Pollutant generation based on emission base, meteorology, and traffic peak hours
            traffic_rush = 1.5 if (hour in [8, 9, 10, 18, 19, 20]) else 1.0

            pm2_5 = (
                45.0 * loc["base_pollution"] * traffic_rush * stagnation_factor * wet_scavenging
                / dispersion_factor
                + np.random.gamma(shape=3.0, scale=8.0)
            )
            pm10 = pm2_5 * np.random.uniform(1.6, 2.2) + np.random.gamma(shape=2.5, scale=12.0)
            no2 = (
                25.0 * loc["base_pollution"] * traffic_rush * stagnation_factor
                / dispersion_factor
                + np.random.gamma(shape=2.0, scale=6.0)
            )
            so2 = (
                12.0 * loc["base_pollution"] * stagnation_factor
                / dispersion_factor
                + np.random.gamma(shape=1.5, scale=4.0)
            )
            co = (
                0.8 * loc["base_pollution"] * traffic_rush * stagnation_factor
                / dispersion_factor
                + np.random.gamma(shape=1.2, scale=0.3)
            )
            # Ozone peaks during intense sunlight (high temp, low NO2 reaction window)
            o3 = (
                20.0 + (loc_temp * 1.5) * (1.0 - loc_rh / 150.0)
                + np.random.gamma(shape=2.0, scale=5.0)
            )

            # Sparing noise simulation (Objective 2: Fairness Evaluation):
            # In low-density monitoring areas, the lack of spatial sensor calibration
            # introduces higher unmodeled variance into measured/interpolated ground truth.
            tier_noise_scale = {"High": 1.0, "Medium": 1.4, "Low": 2.2}[loc["tier"]]

            pm2_5_meas = float(np.clip(pm2_5 + np.random.normal(0, 3.0 * tier_noise_scale), 5.0, 500.0))
            pm10_meas = float(np.clip(pm10 + np.random.normal(0, 5.0 * tier_noise_scale), 10.0, 750.0))
            no2_meas = float(np.clip(no2 + np.random.normal(0, 2.5 * tier_noise_scale), 2.0, 250.0))
            so2_meas = float(np.clip(so2 + np.random.normal(0, 2.0 * tier_noise_scale), 1.0, 180.0))
            co_meas = float(np.clip(co + np.random.normal(0, 0.15 * tier_noise_scale), 0.1, 15.0))
            o3_meas = float(np.clip(o3 + np.random.normal(0, 3.5 * tier_noise_scale), 5.0, 250.0))

            # Ground Truth AQI computation using piecewise linear sub-index logic (CPCB NAQI approximation)
            # Main drivers are PM2.5 and PM10 sub-indices
            def subindex_pm25(c):
                if c <= 30: return c * 50 / 30
                elif c <= 60: return 50 + (c - 30) * 50 / 30
                elif c <= 90: return 100 + (c - 60) * 100 / 30
                elif c <= 120: return 200 + (c - 90) * 100 / 30
                elif c <= 250: return 300 + (c - 120) * 100 / 130
                else: return 400 + (c - 250) * 100 / 130

            def subindex_pm10(c):
                if c <= 50: return c * 50 / 50
                elif c <= 100: return 50 + (c - 50) * 50 / 50
                elif c <= 250: return 100 + (c - 100) * 100 / 150
                elif c <= 350: return 200 + (c - 250) * 100 / 100
                elif c <= 430: return 300 + (c - 350) * 100 / 80
                else: return 400 + (c - 430) * 100 / 70

            def subindex_no2(c):
                if c <= 40: return c * 50 / 40
                elif c <= 80: return 50 + (c - 40) * 50 / 40
                elif c <= 180: return 100 + (c - 80) * 100 / 100
                else: return 200 + (c - 180) * 100 / 100

            sub_pm25 = subindex_pm25(pm2_5_meas)
            sub_pm10 = subindex_pm10(pm10_meas)
            sub_no2 = subindex_no2(no2_meas)
            
            # National AQI takes max of prominent sub-indices with environmental noise
            raw_aqi = max(sub_pm25, sub_pm10, sub_no2)
            # Realistic physical microclimate residual perturbation (higher in low density due to sparse monitoring uncertainty)
            density_residual_noise = np.random.normal(0, 4.0 * tier_noise_scale)
            aqi_target = round(float(np.clip(raw_aqi + density_residual_noise, 15.0, 500.0)), 1)

            records.append({
                "record_id": f"REC-{len(records) + 1:06d}",
                "locality_id": loc["id"],
                "locality_name": loc["name"],
                "latitude": loc["lat"],
                "longitude": loc["lon"],
                "timestamp": current_time.strftime("%Y-%m-%d %H:%M:%S"),
                "temperature_c": loc_temp,
                "relative_humidity_pct": loc_rh,
                "wind_speed_mps": loc_wind,
                "wind_direction_deg": loc_wind_dir,
                "rainfall_mm": loc_rain,
                "pm2_5_ugm3": round(pm2_5_meas, 2),
                "pm10_ugm3": round(pm10_meas, 2),
                "no2_ugm3": round(no2_meas, 2),
                "so2_ugm3": round(so2_meas, 2),
                "co_mgm3": round(co_meas, 2),
                "o3_ugm3": round(o3_meas, 2),
                "station_density_per_sqkm": loc["density"],
                "monitoring_density_category": loc["tier"],
                "aqi": aqi_target
            })

    df = pd.DataFrame(records)
    return df

def main():
    print("[*] Generating synthetic environmental benchmark dataset...")
    df = generate_environmental_dataset(num_days=120, samples_per_day=24)
    RAW_DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(RAW_DATA_PATH, index=False)
    print(f"[✓] Successfully generated {len(df)} records across {df['locality_id'].nunique()} localities.")
    print(f"[✓] Saved raw dataset to: {RAW_DATA_PATH}")
    print("\nSummary by Monitoring Density Tier:")
    print(df.groupby("monitoring_density_category")["aqi"].agg(["count", "mean", "std", "min", "max"]))

if __name__ == "__main__":
    main()
