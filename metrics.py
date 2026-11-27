"""
Comprehensive Academic Evaluation Metrics for Microgrid Energy Management Systems.
Computes:
- Renewable Curtailment Rate (%)
- Loss of Power Supply Probability (LPSP %)
- Equivalent Full Cycles (EFC) and Battery Life Projection (Years)
- Net Operational Cost ($/year) and Unit Energy Cost ($/kWh)
- Peak Grid Import (kW) and Peak-to-Average Ratio (PAR)
- Self-Consumption Ratio (SCR %) and Self-Sufficiency Ratio (SSR %)
"""

import numpy as np

def compute_microgrid_metrics(results_log: dict, bess_nominal_kwh: float = 400.0,
                              battery_rated_cycles: int = 4500) -> dict:
    """
    Computes standard journal publication metrics from a simulation run log.
    results_log is expected to contain numpy arrays or lists of:
    p_ch, p_dis, soc, p_grid_imp, p_grid_exp, p_curt, p_unmet, l_total, step_cost, deg_cost, pv_power, tidal_power
    """
    p_curt = np.array(results_log["p_curt"])
    p_unmet = np.array(results_log["p_unmet"])
    l_total = np.array(results_log["l_total"])
    p_grid_imp = np.array(results_log["p_grid_imp"])
    p_grid_exp = np.array(results_log["p_grid_exp"])
    step_cost = np.array(results_log["step_cost"])
    deg_cost = np.array(results_log["deg_cost"])
    p_ch = np.array(results_log["p_ch"])
    p_dis = np.array(results_log["p_dis"])
    pv = np.array(results_log["pv_power"])
    tidal = np.array(results_log["tidal_power"])

    total_hours = len(l_total)
    total_load_kwh = float(np.sum(l_total))
    total_pv_kwh = float(np.sum(pv))
    total_tidal_kwh = float(np.sum(tidal))
    total_ren_kwh = total_pv_kwh + total_tidal_kwh

    # 1. Renewable Curtailment
    total_curt_kwh = float(np.sum(p_curt))
    curtailment_rate_pct = (total_curt_kwh / total_ren_kwh * 100.0) if total_ren_kwh > 0 else 0.0

    # 2. Reliability / Loss of Power Supply Probability (LPSP)
    total_unmet_kwh = float(np.sum(p_unmet))
    lpsp_pct = (total_unmet_kwh / total_load_kwh * 100.0) if total_load_kwh > 0 else 0.0

    # 3. Battery Degradation & Lifetime
    total_throughput_kwh = float(np.sum(0.5 * (p_ch + p_dis)))
    efc_annual = total_throughput_kwh / bess_nominal_kwh
    projected_battery_life_years = (battery_rated_cycles / efc_annual) if efc_annual > 0 else 25.0
    total_deg_cost = float(np.sum(deg_cost))

    # 4. Economic Performance
    total_net_cost = float(np.sum(step_cost))
    total_grid_imp_kwh = float(np.sum(p_grid_imp))
    total_grid_exp_kwh = float(np.sum(p_grid_exp))
    unit_cost_usd_per_kwh = (total_net_cost / total_load_kwh) if total_load_kwh > 0 else 0.0

    # 5. Peak Demand & Grid Impact
    peak_grid_imp_kw = float(np.max(p_grid_imp))
    avg_grid_imp_kw = float(np.mean(p_grid_imp))
    par_grid = (peak_grid_imp_kw / avg_grid_imp_kw) if avg_grid_imp_kw > 0 else 1.0

    # 6. Self-Consumption & Self-Sufficiency
    # Renewable energy directly consumed by load or stored: Total Ren - Curtailment - Export
    ren_utilized_kwh = total_ren_kwh - total_curt_kwh - total_grid_exp_kwh
    scr_pct = (ren_utilized_kwh / total_ren_kwh * 100.0) if total_ren_kwh > 0 else 0.0

    # Fraction of load met by renewable generation and battery
    load_from_ren_and_bess = total_load_kwh - total_grid_imp_kwh - total_unmet_kwh
    ssr_pct = (load_from_ren_and_bess / total_load_kwh * 100.0) if total_load_kwh > 0 else 0.0

    return {
        "Total_Generation_Renewable_MWh": round(total_ren_kwh / 1000.0, 2),
        "Total_Load_MWh": round(total_load_kwh / 1000.0, 2),
        "Curtailment_MWh": round(total_curt_kwh / 1000.0, 2),
        "Curtailment_Rate_Pct": round(curtailment_rate_pct, 2),
        "Unmet_Load_MWh": round(total_unmet_kwh / 1000.0, 2),
        "LPSP_Pct": round(lpsp_pct, 4),
        "Annual_EFC_Cycles": round(efc_annual, 1),
        "Battery_Life_Projection_Years": round(projected_battery_life_years, 2),
        "Battery_Degradation_Cost_USD": round(total_deg_cost, 2),
        "Net_Operational_Cost_USD": round(total_net_cost, 2),
        "Unit_Cost_USD_per_kWh": round(unit_cost_usd_per_kwh, 4),
        "Peak_Grid_Import_kW": round(peak_grid_imp_kw, 2),
        "Grid_Peak_to_Average_Ratio": round(par_grid, 2),
        "Self_Consumption_Ratio_Pct": round(scr_pct, 2),
        "Self_Sufficiency_Ratio_Pct": round(ssr_pct, 2),
    }
