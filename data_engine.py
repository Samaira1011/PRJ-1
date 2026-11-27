"""
Dataset Assembly Engine for the Okha Solar-Tidal Microgrid Benchmark (Year 2023).
Generates an 8,760-hour hourly dataset with realistic astronomical tidal dynamics (spring-neap cycles),
NASA POWER solar irradiance patterns (clear-sky vs monsoon cloud attenuation), and coastal load profiles.
"""

import math
import csv
import os
import numpy as np
from config import LOCATION_CONFIG, PV_CONFIG, TIDAL_CONFIG, DEMAND_CONFIG
from physical_models import SolarPVModel, TidalStreamModel

class OkhaMicrogridDatasetGenerator:
    """
    Synthesizes and exports a physically rigorous, hourly 2023 benchmark dataset
    for Okha, Gulf of Kutch, Gujarat (Lat: 22.464° N, Lon: 69.072° E).
    """
    def __init__(self, seed: int = 42):
        self.seed = seed
        np.random.seed(seed)
        self.pv_model = SolarPVModel(PV_CONFIG)
        self.tidal_model = TidalStreamModel(TIDAL_CONFIG)

    def generate_annual_dataset(self, filename: str = "okha_microgrid_2023.csv") -> dict:
        total_hours = LOCATION_CONFIG["timesteps"] # 8760
        lat = LOCATION_CONFIG["latitude"]
        lon = LOCATION_CONFIG["longitude"]

        # Time arrays
        hours = np.arange(total_hours)
        day_of_year = (hours // 24) + 1
        hour_of_day = hours % 24

        # -------------------------------------------------------------
        # 1. SOLAR RADIATION AND AMBIENT TEMPERATURE (NASA POWER PROFILE)
        # -------------------------------------------------------------
        # Solar declination angle delta (Spencer formula)
        day_angle = 2.0 * np.pi * (day_of_year - 1) / 365.0
        declination = 23.45 * np.sin(2.0 * np.pi * (284 + day_of_year) / 365.0) * (np.pi / 180.0)
        lat_rad = np.radians(lat)

        # Solar hour angle omega
        solar_noon_hour = 12.0 - (lon - 82.5) / 15.0 # Indian Standard Time meridian is 82.5° E
        hour_angle = (hour_of_day + 0.5 - solar_noon_hour) * 15.0 * (np.pi / 180.0)

        # Solar zenith angle / solar elevation
        sin_elev = np.sin(lat_rad) * np.sin(declination) + np.cos(lat_rad) * np.cos(declination) * np.cos(hour_angle)
        solar_elevation = np.maximum(0.0, sin_elev)

        # Extraterrestrial solar constant (W/m^2) with eccentricity
        i_sc = 1367.0 * (1.0 + 0.033 * np.cos(2.0 * np.pi * day_of_year / 365.0))
        clear_sky_ghi = np.zeros(total_hours)
        mask_day = solar_elevation > 0.01
        # Haurwitz clear-sky empirical formulation
        clear_sky_ghi[mask_day] = 1098.0 * solar_elevation[mask_day] * np.exp(-0.057 / solar_elevation[mask_day])

        # Gujarat / Okha Seasonal Cloudiness (Monsoon in Days 160-245 ~ June to August)
        cloud_factor = np.ones(total_hours)
        # Baseline stochastic cloudiness
        base_cloud = 0.92 + 0.06 * np.sin(2.0 * np.pi * day_of_year / 365.0)
        # Monsoon cloud suppression (strong attenuation in July-August)
        monsoon_mask = (day_of_year >= 160) & (day_of_year <= 250)
        cloud_factor[monsoon_mask] = np.random.uniform(0.18, 0.65, size=np.sum(monsoon_mask))
        # Non-monsoon high clear-sky retention
        non_monsoon = ~monsoon_mask
        cloud_factor[non_monsoon] = np.clip(np.random.normal(0.94, 0.08, size=np.sum(non_monsoon)), 0.45, 1.0)

        # GHI (Global Horizontal Irradiance) in W/m^2
        ghi = np.clip(clear_sky_ghi * cloud_factor, 0.0, 1150.0)

        # Ambient Temperature Profile (°C)
        # Seasonal base temperature + diurnal swing
        t_seasonal_base = 26.0 + 7.0 * np.sin(2.0 * np.pi * (day_of_year - 80) / 365.0)
        t_diurnal = 5.5 * np.sin(2.0 * np.pi * (hour_of_day - 9.0) / 24.0)
        t_noise = np.random.normal(0.0, 1.2, total_hours)
        t_amb = t_seasonal_base + t_diurnal + t_noise

        # Compute Solar PV Generation (kW)
        pv_power = self.pv_model.calculate_timeseries(ghi, t_amb)

        # -------------------------------------------------------------
        # 2. TIDAL CURRENT DYNAMICS (ASTRONOMICAL HARMONIC CONSTITUENTS)
        # -------------------------------------------------------------
        # Tidal stream velocities in Gulf of Kutch / Okha are dominated by:
        # M2 (Principal lunar semidiurnal, T = 12.4206 h)
        # S2 (Principal solar semidiurnal, T = 12.0000 h) -> Spring/Neap beat period = 14.77 days
        # N2 (Larger lunar elliptic, T = 12.6583 h)
        # K1 (Lunisolar diurnal, T = 23.9345 h)
        # O1 (Principal lunar diurnal, T = 25.8193 h)
        omega_M2 = 2.0 * np.pi / 12.4206012
        omega_S2 = 2.0 * np.pi / 12.0000000
        omega_N2 = 2.0 * np.pi / 12.6583482
        omega_K1 = 2.0 * np.pi / 23.9344696
        omega_O1 = 2.0 * np.pi / 25.8193417

        # Amplitude calibration for Okha (Peak spring currents up to ~2.6 m/s, neap ~1.1 m/s)
        A_M2 = 1.45
        A_S2 = 0.58
        A_N2 = 0.28
        A_K1 = 0.22
        A_O1 = 0.16

        phase_M2 = 0.45
        phase_S2 = 1.20
        phase_N2 = 2.10
        phase_K1 = 0.85
        phase_O1 = 1.95

        # Bidirectional current velocity (m/s)
        v_stream = (A_M2 * np.cos(omega_M2 * hours + phase_M2) +
                    A_S2 * np.cos(omega_S2 * hours + phase_S2) +
                    A_N2 * np.cos(omega_N2 * hours + phase_N2) +
                    A_K1 * np.cos(omega_K1 * hours + phase_K1) +
                    A_O1 * np.cos(omega_O1 * hours + phase_O1))

        # Add turbulent velocity fluctuation (shallow water turbulence)
        turbulence = np.random.normal(0.0, 0.08, total_hours)
        v_total = v_stream + turbulence
        speed = np.abs(v_total)

        # Compute Tidal Generation (kW)
        tidal_power = self.tidal_model.calculate_timeseries(speed)

        # -------------------------------------------------------------
        # 3. COASTAL ELECTRICAL DEMAND PROFILE (KW)
        # -------------------------------------------------------------
        # Scaled coastal microgrid: fishing port, domestic, small commercial, and RO desalination
        # Base daily shape with morning (08:00-11:00) and evening (18:00-22:00) peaks
        diurnal_load_shape = np.array([
            0.58, 0.52, 0.49, 0.48, 0.53, 0.64, 0.76, 0.88,
            0.94, 0.91, 0.86, 0.84, 0.83, 0.81, 0.82, 0.87,
            0.95, 1.05, 1.18, 1.22, 1.15, 1.02, 0.84, 0.69
        ])
        diurnal_load_factors = diurnal_load_shape[hour_of_day]

        # Seasonal variation: Higher summer cooling load (May-June), lower in winter
        seasonal_load_factor = 1.0 + 0.18 * np.sin(2.0 * np.pi * (day_of_year - 70) / 365.0)

        # Weekly pattern: Weekend slight variation
        day_of_week = (hours // 24) % 7
        weekend_factor = np.where(day_of_week >= 5, 0.93, 1.0)

        # Random load variation
        load_noise = np.random.normal(1.0, 0.05, total_hours)

        total_demand_nominal = (DEMAND_CONFIG["base_average_demand_kw"] *
                                diurnal_load_factors *
                                seasonal_load_factor *
                                weekend_factor *
                                load_noise)

        # Split into Critical Non-Deferrable (75%) and Flexible/Shiftable (25%)
        crit_fraction = DEMAND_CONFIG["critical_load_fraction"]
        flex_fraction = DEMAND_CONFIG["flexible_load_fraction"]

        demand_critical = total_demand_nominal * crit_fraction
        demand_flexible_base = total_demand_nominal * flex_fraction
        demand_total = demand_critical + demand_flexible_base

        # Package data into dictionary
        dataset = {
            "hour_index": hours,
            "day_of_year": day_of_year,
            "hour_of_day": hour_of_day,
            "ghi_w_m2": np.round(ghi, 2),
            "t_amb_c": np.round(t_amb, 2),
            "pv_power_kw": np.round(pv_power, 2),
            "tidal_velocity_m_s": np.round(speed, 3),
            "tidal_power_kw": np.round(tidal_power, 2),
            "total_renewable_kw": np.round(pv_power + tidal_power, 2),
            "demand_critical_kw": np.round(demand_critical, 2),
            "demand_flexible_base_kw": np.round(demand_flexible_base, 2),
            "demand_total_kw": np.round(demand_total, 2),
            "net_load_kw": np.round(demand_total - (pv_power + tidal_power), 2),
        }

        # Save to CSV
        fieldnames = list(dataset.keys())
        filepath = os.path.join(os.path.dirname(os.path.abspath(__file__)), filename)
        with open(filepath, mode="w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for i in range(total_hours):
                row = {k: dataset[k][i] for k in fieldnames}
                writer.writerow(row)

        print(f"Dataset successfully assembled and saved to: {filepath}")
        print(f"Total timesteps: {total_hours} hours | Solar peak: {pv_power.max():.1f} kW | Tidal peak: {tidal_power.max():.1f} kW | Demand peak: {demand_total.max():.1f} kW")
        return dataset


if __name__ == "__main__":
    generator = OkhaMicrogridDatasetGenerator()
    data = generator.generate_annual_dataset()
