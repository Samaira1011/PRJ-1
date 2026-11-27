"""
System Configuration and Technical Specifications for the Okha Solar-Tidal Microgrid
Location: Okha, Gulf of Kutch, Gujarat, India (Lat: 22.464° N, Lon: 69.072° E)
Year: 2023 (8,760 hourly timesteps)
"""

# Geographic Coordinates for Okha, Gujarat
LOCATION_CONFIG = {
    "name": "Okha_Gujarat",
    "latitude": 22.464,
    "longitude": 69.072,
    "timezone": "Asia/Kolkata",
    "utc_offset": 5.5,
    "year": 2023,
    "timesteps": 8760,
    "dt_hours": 1.0,
}

# Solar Photovoltaic (PV) Plant Specifications
PV_CONFIG = {
    "rated_capacity_kw": 250.0,       # 250 kWp PV array
    "module_efficiency": 0.205,       # 20.5% high-efficiency monocrystalline
    "temp_coefficient_pmax": -0.0035, # -0.35%/°C
    "t_noct": 45.0,                   # Nominal Operating Cell Temp (°C)
    "system_derate": 0.88,            # Inverter, soiling, wiring losses (12%)
    "inverter_efficiency": 0.96,      # 96%
}

# Tidal Stream Turbine (TST) Specifications
# Calibrated to Gulf of Kutch / Okha tidal dynamics
TIDAL_CONFIG = {
    "num_turbines": 2,                # 2 x 100 kW dual-rotor tidal turbines
    "rated_capacity_kw": 200.0,       # 200 kW total rated tidal capacity
    "rotor_diameter_m": 10.0,         # 10 m rotor diameter
    "swept_area_m2": 78.54,           # per turbine: pi * (5)^2 = 78.54 m^2
    "water_density_kg_m3": 1025.0,    # Seawater density
    "power_coefficient_cp": 0.42,     # Hydrodynamic Betz-limited Cp
    "mechanical_electrical_eff": 0.88,# Generator and powertrain efficiency
    "v_cut_in": 0.7,                  # m/s
    "v_rated": 2.2,                   # m/s
    "v_cut_out": 3.5,                 # m/s
}

# Battery Energy Storage System (BESS) Specifications
# Lithium Iron Phosphate (LFP) chemistry
BESS_CONFIG = {
    "nominal_capacity_kwh": 400.0,    # 400 kWh storage capacity
    "soc_min": 0.20,                  # 20% minimum SOC (depth of discharge limit 80%)
    "soc_max": 0.95,                  # 95% maximum SOC (prevent overcharge)
    "initial_soc": 0.50,              # Initial 50% SOC
    "max_charge_power_kw": 120.0,     # 0.3C charging limit
    "max_discharge_power_kw": 120.0,  # 0.3C discharging limit
    "charge_efficiency": 0.94,        # 94% Coulombic efficiency
    "discharge_efficiency": 0.94,     # Round-trip ~88.4%
    "self_discharge_rate_per_hr": 0.00005,
    "capital_cost_per_kwh_usd": 180.0,
    "cycle_life_at_80_dod": 5000,     # Modern LFP standard cycle life
    "degradation_cost_per_kwh_throughput_usd": 0.015, # Realistic $0.015/kWh wear cost
}

# Electrical Demand & Demand-Side Management (DSM) Configuration
DEMAND_CONFIG = {
    "peak_demand_kw": 180.0,          # 180 kW peak microgrid load
    "base_average_demand_kw": 95.0,   # ~95 kW average load
    "critical_load_fraction": 0.70,   # 70% non-deferrable critical load (lighting, medical, essential)
    "flexible_load_fraction": 0.30,   # 30% deferrable/shiftable load (desalination RO plant, ice storage)
    "max_shift_hours": 6,             # Maximum load shifting window (±6 hours)
}

# Economic & Grid Interaction Parameters
ECONOMIC_CONFIG = {
    "grid_import_tariff_peak_usd_kwh": 0.16,    # Peak grid tariff ($0.16/kWh)
    "grid_import_tariff_offpeak_usd_kwh": 0.08, # Off-peak tariff ($0.08/kWh)
    "grid_export_feedin_usd_kwh": 0.04,         # Feed-in compensation ($0.04/kWh)
    "curtailment_penalty_usd_kwh": 0.25,        # Substantial penalty to prioritize renewable absorption
    "unmet_load_penalty_usd_kwh": 3.50,         # Heavy penalty for Loss of Power Supply
}

# Predictive Control (MPC) Horizon Parameters
MPC_CONFIG = {
    "prediction_horizon_hours": 24,   # 24-hour lookahead
    "control_horizon_hours": 24,
    "execution_step_hours": 1,        # 1-hour rolling resolution
}
