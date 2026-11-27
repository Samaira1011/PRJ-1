"""
Energy Management System (EMS) Controllers:
1. Conventional Reactive EMS (Baseline Heuristic)
2. AI-Based Predictive MPC Controller (Rolling Horizon Linear Programming via HiGHS)
"""

import numpy as np
from scipy.optimize import linprog
from config import BESS_CONFIG, DEMAND_CONFIG, ECONOMIC_CONFIG, MPC_CONFIG
from physical_models import BatteryStorageModel

class ReactiveEMSController:
    """
    Conventional Reactive Controller.
    Responds instantaneously to current renewable generation deficit or surplus.
    No forward-looking capability; flexible demand runs uncoordinated.
    """
    def __init__(self, bess_config=BESS_CONFIG, economic_config=ECONOMIC_CONFIG):
        self.bess = BatteryStorageModel(bess_config)
        self.econ = economic_config
        self.name = "Conventional_Reactive"

    def reset(self, initial_soc=0.5):
        self.bess.reset(initial_soc)

    def step(self, pv_power: float, tidal_power: float, load_crit: float, load_flex_base: float, dt: float = 1.0):
        # In conventional reactive control, flexible load is not shifted proactively
        l_flex_actual = load_flex_base
        l_total = load_crit + l_flex_actual
        p_ren = pv_power + tidal_power

        net_power = p_ren - l_total

        p_ch_cmd = 0.0
        p_dis_cmd = 0.0
        p_grid_imp = 0.0
        p_grid_exp = 0.0
        p_curt = 0.0
        p_unmet = 0.0

        if net_power >= 0.0:
            # Generation surplus: charge battery first
            p_ch_cmd = net_power
            p_ch_actual, p_dis_actual, new_soc, deg_cost = self.bess.step(p_ch_cmd, 0.0, dt)
            surplus_remaining = net_power - p_ch_actual

            # Export surplus to grid up to 50 kW tie limit; remainder is curtailed
            p_grid_exp = min(surplus_remaining, 50.0)
            p_curt = surplus_remaining - p_grid_exp
        else:
            # Generation deficit: discharge battery to meet load
            deficit = abs(net_power)
            p_dis_cmd = deficit
            p_ch_actual, p_dis_actual, new_soc, deg_cost = self.bess.step(0.0, p_dis_cmd, dt)
            unserved_deficit = deficit - p_dis_actual

            # Import remaining deficit from grid (up to 150 kW capacity)
            p_grid_imp = min(unserved_deficit, 150.0)
            p_unmet = unserved_deficit - p_grid_imp

        # Operating cost for this timestep ($)
        step_cost = (
            p_grid_imp * self.econ["grid_import_tariff_peak_usd_kwh"] -
            p_grid_exp * self.econ["grid_export_feedin_usd_kwh"] +
            deg_cost +
            p_curt * self.econ["curtailment_penalty_usd_kwh"] +
            p_unmet * self.econ["unmet_load_penalty_usd_kwh"]
        )

        return {
            "p_ch": p_ch_actual,
            "p_dis": p_dis_actual,
            "soc": new_soc,
            "p_grid_imp": p_grid_imp,
            "p_grid_exp": p_grid_exp,
            "p_curt": p_curt,
            "p_unmet": p_unmet,
            "l_flex": l_flex_actual,
            "l_total": load_crit + l_flex_actual,
            "step_cost": step_cost,
            "deg_cost": deg_cost,
        }


class PredictiveMPCController:
    """
    AI-Based Predictive Demand-Side and Battery Management Controller.
    Solves a rolling-horizon Linear Program (LP) over lookahead horizon H (24 hours)
    using HiGHS simplex/interior-point optimizer.
    Jointly optimizes:
    - Shiftable flexible loads into peak renewable generation windows
    - Battery charging and discharging schedules avoiding unnecessary micro-cycling
    - Grid peak shaving and renewable curtailment minimization
    """
    def __init__(self, bess_config=BESS_CONFIG, demand_config=DEMAND_CONFIG,
                 economic_config=ECONOMIC_CONFIG, mpc_config=MPC_CONFIG):
        self.bess = BatteryStorageModel(bess_config)
        self.bess_cfg = bess_config
        self.demand_cfg = demand_config
        self.econ = economic_config
        self.H = mpc_config["prediction_horizon_hours"]
        self.name = "AI_Predictive_MPC"

    def reset(self, initial_soc=0.5):
        self.bess.reset(initial_soc)

    def optimize_horizon(self, current_soc: float, pv_forecast: np.ndarray,
                         tidal_forecast: np.ndarray, load_crit_forecast: np.ndarray,
                         load_flex_base_forecast: np.ndarray):
        """
        Formulate and solve LP over horizon H.
        Decision variables vector x of length 7 * H:
        For k = 0 ... H-1:
        [P_ch(k), P_dis(k), P_grid_imp(k), P_grid_exp(k), P_curt(k), P_unmet(k), L_flex(k)]
        """
        H = self.H
        dt = 1.0
        n_vars_per_step = 7
        n_vars = n_vars_per_step * H

        idx = lambda step, v: step * n_vars_per_step + v

        # Objective vector c: minimize total operational cost over horizon H
        c = np.zeros(n_vars)
        for k in range(H):
            # Battery charging wear is small ($0.015/kWh), much cheaper than curtailment ($0.25)
            c[idx(k, 0)] = self.bess_cfg["degradation_cost_per_kwh_throughput_usd"] # P_ch
            c[idx(k, 1)] = self.bess_cfg["degradation_cost_per_kwh_throughput_usd"] # P_dis
            c[idx(k, 2)] = self.econ["grid_import_tariff_peak_usd_kwh"]             # P_grid_imp ($0.16)
            c[idx(k, 3)] = -self.econ["grid_export_feedin_usd_kwh"]                 # P_grid_exp revenue (-$0.04)
            c[idx(k, 4)] = self.econ["curtailment_penalty_usd_kwh"]                 # P_curt ($0.25)
            c[idx(k, 5)] = self.econ["unmet_load_penalty_usd_kwh"]                  # P_unmet ($3.50)
            c[idx(k, 6)] = 0.001                                                    # Small smoothing regularizer

        bounds = []
        for k in range(H):
            bounds.append((0.0, self.bess_cfg["max_charge_power_kw"]))
            bounds.append((0.0, self.bess_cfg["max_discharge_power_kw"]))
            bounds.append((0.0, 150.0))
            bounds.append((0.0, 50.0))
            bounds.append((0.0, None))
            bounds.append((0.0, None))
            base_flex = load_flex_base_forecast[k]
            # Operational flexibility: shiftable between 20% and 200% of nominal hourly load
            bounds.append((0.20 * base_flex, 2.00 * base_flex))

        # Equality Constraints:
        # 1. Power balance at each step k
        A_eq = []
        b_eq = []

        for k in range(H):
            row = np.zeros(n_vars)
            row[idx(k, 0)] = 1.0   # P_ch
            row[idx(k, 1)] = -1.0  # -P_dis
            row[idx(k, 2)] = -1.0  # -P_grid_imp
            row[idx(k, 3)] = 1.0   # P_grid_exp
            row[idx(k, 4)] = 1.0   # P_curt
            row[idx(k, 5)] = -1.0  # -P_unmet
            row[idx(k, 6)] = 1.0   # L_flex

            p_ren_k = pv_forecast[k] + tidal_forecast[k]
            l_crit_k = load_crit_forecast[k]
            A_eq.append(row)
            b_eq.append(p_ren_k - l_crit_k)

        # 2. Daily Energy Conservation for Flexible Load across 24h:
        row_flex = np.zeros(n_vars)
        for k in range(H):
            row_flex[idx(k, 6)] = 1.0
        A_eq.append(row_flex)
        b_eq.append(float(np.sum(load_flex_base_forecast)))

        # Inequality Constraints:
        # Battery SOC bounds over the horizon
        A_ub = []
        b_ub = []

        e_init = current_soc * self.bess_cfg["nominal_capacity_kwh"]
        e_max = self.bess_cfg["soc_max"] * self.bess_cfg["nominal_capacity_kwh"]
        e_min = self.bess_cfg["soc_min"] * self.bess_cfg["nominal_capacity_kwh"]
        eta_ch = self.bess_cfg["charge_efficiency"]
        eta_dis = self.bess_cfg["discharge_efficiency"]

        for j in range(H):
            row_max = np.zeros(n_vars)
            row_min = np.zeros(n_vars)

            for k in range(j + 1):
                row_max[idx(k, 0)] = eta_ch * dt
                row_max[idx(k, 1)] = -(1.0 / eta_dis) * dt

                row_min[idx(k, 0)] = -eta_ch * dt
                row_min[idx(k, 1)] = (1.0 / eta_dis) * dt

            A_ub.append(row_max)
            b_ub.append(e_max - e_init)

            A_ub.append(row_min)
            b_ub.append(e_init - e_min)

        res = linprog(
            c=c,
            A_ub=np.array(A_ub),
            b_ub=np.array(b_ub),
            A_eq=np.array(A_eq),
            b_eq=np.array(b_eq),
            bounds=bounds,
            method="highs",
        )

        if not res.success:
            p_ch_0 = 0.0
            p_dis_0 = 0.0
            l_flex_0 = load_flex_base_forecast[0]
        else:
            x_sol = res.x
            p_ch_0 = x_sol[idx(0, 0)]
            p_dis_0 = x_sol[idx(0, 1)]
            l_flex_0 = x_sol[idx(0, 6)]

        return p_ch_0, p_dis_0, l_flex_0

    def step(self, actual_pv: float, actual_tidal: float, actual_load_crit: float,
             actual_load_flex_base: float, pv_forecast: np.ndarray, tidal_forecast: np.ndarray,
             load_crit_forecast: np.ndarray, load_flex_base_forecast: np.ndarray, dt: float = 1.0):
        # 1. Optimize over lookahead horizon
        p_ch_opt, p_dis_opt, l_flex_opt = self.optimize_horizon(
            self.bess.soc, pv_forecast, tidal_forecast, load_crit_forecast, load_flex_base_forecast
        )

        # 2. Execute on actual physical system
        l_total = actual_load_crit + l_flex_opt
        p_ren = actual_pv + actual_tidal

        p_ch_actual, p_dis_actual, new_soc, deg_cost = self.bess.step(p_ch_opt, p_dis_opt, dt)

        net_after_bess = p_ren + p_dis_actual - (l_total + p_ch_actual)

        p_grid_imp = 0.0
        p_grid_exp = 0.0
        p_curt = 0.0
        p_unmet = 0.0

        if net_after_bess >= 0:
            p_grid_exp = min(net_after_bess, 50.0)
            p_curt = net_after_bess - p_grid_exp
        else:
            deficit = abs(net_after_bess)
            p_grid_imp = min(deficit, 150.0)
            p_unmet = deficit - p_grid_imp

        step_cost = (
            p_grid_imp * self.econ["grid_import_tariff_peak_usd_kwh"] -
            p_grid_exp * self.econ["grid_export_feedin_usd_kwh"] +
            deg_cost +
            p_curt * self.econ["curtailment_penalty_usd_kwh"] +
            p_unmet * self.econ["unmet_load_penalty_usd_kwh"]
        )

        return {
            "p_ch": p_ch_actual,
            "p_dis": p_dis_actual,
            "soc": new_soc,
            "p_grid_imp": p_grid_imp,
            "p_grid_exp": p_grid_exp,
            "p_curt": p_curt,
            "p_unmet": p_unmet,
            "l_flex": l_flex_opt,
            "l_total": l_total,
            "step_cost": step_cost,
            "deg_cost": deg_cost,
        }
