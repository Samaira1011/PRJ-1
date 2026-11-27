"""
Physical Conversion and Device Models for Solar PV, Tidal Stream Turbine, BESS, and Demand Response.
"""

import numpy as np
from config import PV_CONFIG, TIDAL_CONFIG, BESS_CONFIG, DEMAND_CONFIG

class SolarPVModel:
    """
    Monocrystalline Photovoltaic Generator with Cell Temperature Derating.
    Converts GHI (W/m^2) and Ambient Temperature (°C) into AC Electric Power (kW).
    """
    def __init__(self, config=PV_CONFIG):
        self.p_rated = config["rated_capacity_kw"]
        self.gamma_pmax = config["temp_coefficient_pmax"]
        self.t_noct = config["t_noct"]
        self.derate = config["system_derate"]
        self.inv_eff = config["inverter_efficiency"]

    def calculate_power(self, ghi: float, t_amb: float) -> float:
        """Calculate solar PV generation in kW for a single timestep."""
        if ghi <= 1.0:
            return 0.0

        # Nominal Operating Cell Temperature (NOCT) model
        t_cell = t_amb + ((self.t_noct - 20.0) / 800.0) * ghi

        # Temperature derating factor relative to standard test conditions (25°C)
        temp_factor = 1.0 + self.gamma_pmax * (t_cell - 25.0)
        temp_factor = max(0.65, min(1.10, temp_factor))

        # AC Output power
        p_dc = self.p_rated * (ghi / 1000.0) * temp_factor * self.derate
        p_ac = p_dc * self.inv_eff

        # Cap at rated capacity
        return float(np.clip(p_ac, 0.0, self.p_rated))

    def calculate_timeseries(self, ghi_array: np.ndarray, t_amb_array: np.ndarray) -> np.ndarray:
        """Vectorized power computation for timeseries arrays."""
        powers = np.zeros_like(ghi_array, dtype=float)
        for i in range(len(ghi_array)):
            powers[i] = self.calculate_power(ghi_array[i], t_amb_array[i])
        return powers


class TidalStreamModel:
    """
    Hydrodynamic Tidal Stream Turbine Model.
    Converts water velocity (m/s) into Electric Power (kW) using cubic velocity kinetic conversion
    with Betz limit Cp, pitch-controlled plateau, and cut-in/cut-out thresholds.
    """
    def __init__(self, config=TIDAL_CONFIG):
        self.num_turbines = config["num_turbines"]
        self.rated_capacity_kw = config["rated_capacity_kw"]
        self.rated_single_kw = config["rated_capacity_kw"] / config["num_turbines"]
        self.area = config["swept_area_m2"]
        self.rho = config["water_density_kg_m3"]
        self.cp = config["power_coefficient_cp"]
        self.eff = config["mechanical_electrical_eff"]
        self.v_ci = config["v_cut_in"]
        self.v_r = config["v_rated"]
        self.v_co = config["v_cut_out"]

    def calculate_power(self, velocity: float) -> float:
        """Calculate tidal generation in kW for a given water velocity magnitude (m/s)."""
        v = abs(velocity)

        if v < self.v_ci or v > self.v_co:
            return 0.0

        if self.v_ci <= v < self.v_r:
            # Hydrodynamic kinetic power: 0.5 * rho * A * Cp * eff * v^3 (in Watts -> convert to kW)
            p_single_kw = 0.5 * self.rho * self.area * self.cp * self.eff * (v ** 3) / 1000.0
            p_single_kw = min(p_single_kw, self.rated_single_kw)
            return float(p_single_kw * self.num_turbines)

        # Region III: Pitch regulation / power limiting at rated output
        return float(self.rated_capacity_kw)

    def calculate_timeseries(self, velocity_array: np.ndarray) -> np.ndarray:
        """Vectorized tidal generation timeseries."""
        powers = np.zeros_like(velocity_array, dtype=float)
        for i in range(len(velocity_array)):
            powers[i] = self.calculate_power(velocity_array[i])
        return powers


class BatteryStorageModel:
    """
    Lithium Iron Phosphate (LiFePO4) Battery Energy Storage System (BESS).
    Models charge/discharge efficiencies, SOC bounds, C-rate constraints, and degradation throughput.
    """
    def __init__(self, config=BESS_CONFIG):
        self.e_nom = config["nominal_capacity_kwh"]
        self.soc_min = config["soc_min"]
        self.soc_max = config["soc_max"]
        self.p_ch_max = config["max_charge_power_kw"]
        self.p_dis_max = config["max_discharge_power_kw"]
        self.eta_ch = config["charge_efficiency"]
        self.eta_dis = config["discharge_efficiency"]
        self.sigma = config["self_discharge_rate_per_hr"]
        self.deg_cost_kwh = config["degradation_cost_per_kwh_throughput_usd"]

        self.soc = config["initial_soc"]
        self.cumulative_energy_throughput_kwh = 0.0
        self.cumulative_deg_cost = 0.0

    def reset(self, initial_soc=None):
        """Reset battery state."""
        self.soc = initial_soc if initial_soc is not None else BESS_CONFIG["initial_soc"]
        self.cumulative_energy_throughput_kwh = 0.0
        self.cumulative_deg_cost = 0.0

    def step(self, p_ch_cmd: float, p_dis_cmd: float, dt: float = 1.0):
        """
        Execute one operational step with physical boundary enforcement.
        Returns actual (p_ch_actual, p_dis_actual, new_soc, degradation_cost).
        """
        # Ensure non-negative and enforce maximum inverter/C-rate power limits
        p_ch_req = max(0.0, min(p_ch_cmd, self.p_ch_max))
        p_dis_req = max(0.0, min(p_dis_cmd, self.p_dis_max))

        # Check SOC boundary limits
        # Max energy that can be absorbed before reaching soc_max:
        max_energy_can_charge = max(0.0, (self.soc_max - self.soc) * self.e_nom)
        max_p_ch_allowed = (max_energy_can_charge / (self.eta_ch * dt)) if dt > 0 else 0.0
        p_ch_actual = min(p_ch_req, max_p_ch_allowed)

        # Max energy that can be delivered before reaching soc_min:
        max_energy_can_discharge = max(0.0, (self.soc - self.soc_min) * self.e_nom)
        max_p_dis_allowed = (max_energy_can_discharge * self.eta_dis / dt) if dt > 0 else 0.0
        p_dis_actual = min(p_dis_req, max_p_dis_allowed)

        # Prevent simultaneous charge and discharge
        if p_ch_actual > 0.0 and p_dis_actual > 0.0:
            net = p_ch_actual - p_dis_actual
            if net > 0:
                p_ch_actual = net
                p_dis_actual = 0.0
            else:
                p_dis_actual = -net
                p_ch_actual = 0.0

        # Update SOC
        delta_e = (p_ch_actual * self.eta_ch - (p_dis_actual / self.eta_dis)) * dt
        self.soc = self.soc * (1.0 - self.sigma * dt) + (delta_e / self.e_nom)
        self.soc = float(np.clip(self.soc, self.soc_min, self.soc_max))

        # Track throughput and battery wear cost
        throughput = 0.5 * (p_ch_actual + p_dis_actual) * dt
        self.cumulative_energy_throughput_kwh += throughput
        step_deg_cost = throughput * self.deg_cost_kwh
        self.cumulative_deg_cost += step_deg_cost

        return p_ch_actual, p_dis_actual, self.soc, step_deg_cost

    def get_equivalent_full_cycles(self) -> float:
        """Calculate cumulative Equivalent Full Cycles (EFC)."""
        return self.cumulative_energy_throughput_kwh / self.e_nom
