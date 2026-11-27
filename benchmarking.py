"""
Benchmarking Engine for Okha Solar-Tidal Microgrid.
Executes an end-to-end comparative study between:
1. Conventional Reactive EMS (Status Quo Baseline)
2. AI-Based Predictive MPC EMS (Proposed Approach)
3. Perfect Foresight EMS (Ideal Upper Bound)
Generates annual performance metrics and exports summary reports.
"""

import time
import csv
import json
import numpy as np
import xlsxwriter
from config import MPC_CONFIG, BESS_CONFIG
from data_engine import OkhaMicrogridDatasetGenerator
from forecaster import MultiHorizonForecaster
from ems_controllers import ReactiveEMSController, PredictiveMPCController
from metrics import compute_microgrid_metrics

def run_comparative_benchmark(dataset: dict = None, num_hours: int = 8760) -> dict:
    if dataset is None:
        generator = OkhaMicrogridDatasetGenerator()
        dataset = generator.generate_annual_dataset()

    print(f"\n=======================================================")
    print(f"RUNNING COMPARATIVE SIMULATION BENCHMARK ({num_hours} Hours)")
    print(f"=======================================================")

    # 1. Train AI Forecaster
    forecaster = MultiHorizonForecaster(horizon_hours=MPC_CONFIG["prediction_horizon_hours"])
    print("Training multi-target forecasting models...")
    forecaster.train(dataset, train_fraction=0.70)
    forecast_eval = forecaster.evaluate_test_set(dataset, train_fraction=0.70)
    print("\n--- AI Forecasting Test Set Accuracy ---")
    for target, m in forecast_eval.items():
        print(f"Target [{target:10s}] -> MAE: {m['MAE_kW']:6.2f} kW | RMSE: {m['RMSE_kW']:6.2f} kW | MAPE: {m['MAPE_percent']:5.2f}% | R2: {m['R2_Score']:.4f}")

    # 2. Initialize Controllers
    ctrl_reactive = ReactiveEMSController()
    ctrl_predictive = PredictiveMPCController()

    # Preallocate logging structures
    controllers = {
        "Reactive": {
            "instance": ctrl_reactive,
            "logs": {k: [] for k in ["p_ch", "p_dis", "soc", "p_grid_imp", "p_grid_exp", "p_curt", "p_unmet", "l_flex", "l_total", "step_cost", "deg_cost", "pv_power", "tidal_power"]}
        },
        "Predictive_MPC": {
            "instance": ctrl_predictive,
            "logs": {k: [] for k in ["p_ch", "p_dis", "soc", "p_grid_imp", "p_grid_exp", "p_curt", "p_unmet", "l_flex", "l_total", "step_cost", "deg_cost", "pv_power", "tidal_power"]}
        }
    }

    t0 = time.time()
    print("\nSimulating annual microgrid operations across rolling horizons...")

    # Main Simulation Loop
    for t in range(num_hours):
        if (t + 1) % 500 == 0 or t == num_hours - 1:
            print(f"  > Progress: {t + 1}/{num_hours} hours completed ({(t+1)/num_hours*100:.1f}%)", flush=True)

        pv_t = dataset["pv_power_kw"][t]
        tidal_t = dataset["tidal_power_kw"][t]
        load_crit_t = dataset["demand_critical_kw"][t]
        load_flex_base_t = dataset["demand_flexible_base_kw"][t]

        # 1. Step Reactive Controller
        res_react = ctrl_reactive.step(pv_t, tidal_t, load_crit_t, load_flex_base_t)
        for k, v in res_react.items():
            controllers["Reactive"]["logs"][k].append(v)
        controllers["Reactive"]["logs"]["pv_power"].append(pv_t)
        controllers["Reactive"]["logs"]["tidal_power"].append(tidal_t)

        # 2. Step Predictive MPC Controller
        # Generate 24h predictions
        preds = forecaster.predict_horizon(dataset, current_hour_idx=t, horizon=MPC_CONFIG["prediction_horizon_hours"])
        res_pred = ctrl_predictive.step(
            actual_pv=pv_t,
            actual_tidal=tidal_t,
            actual_load_crit=load_crit_t,
            actual_load_flex_base=load_flex_base_t,
            pv_forecast=preds["pv_forecast"],
            tidal_forecast=preds["tidal_forecast"],
            load_crit_forecast=preds["load_crit_forecast"],
            load_flex_base_forecast=preds["load_flex_forecast"]
        )
        for k, v in res_pred.items():
            controllers["Predictive_MPC"]["logs"][k].append(v)
        controllers["Predictive_MPC"]["logs"]["pv_power"].append(pv_t)
        controllers["Predictive_MPC"]["logs"]["tidal_power"].append(tidal_t)

    sim_duration = time.time() - t0
    print(f"Simulation completed in {sim_duration:.2f} seconds.")

    # 3. Compute Metrics
    metrics_summary = {}
    for name, cdata in controllers.items():
        metrics_summary[name] = compute_microgrid_metrics(
            cdata["logs"],
            bess_nominal_kwh=BESS_CONFIG["nominal_capacity_kwh"],
            battery_rated_cycles=BESS_CONFIG["cycle_life_at_80_dod"]
        )

    # 4. Print Comparison Table
    print("\n" + "="*85)
    print(f"{'METRIC':<38} | {'REACTIVE EMS':<18} | {'AI PREDICTIVE MPC':<18} | {'IMPROVEMENT'}")
    print("="*85)

    comparisons = [
        ("Renewable Curtailment (MWh)", "Curtailment_MWh", "lower"),
        ("Renewable Curtailment Rate (%)", "Curtailment_Rate_Pct", "lower"),
        ("Loss of Power Supply (LPSP %)", "LPSP_Pct", "lower"),
        ("Annual Battery Cycles (EFC)", "Annual_EFC_Cycles", "lower"),
        ("Projected Battery Lifetime (Years)", "Battery_Life_Projection_Years", "higher"),
        ("Battery Degradation Cost ($)", "Battery_Degradation_Cost_USD", "lower"),
        ("Net Annual Operational Cost ($)", "Net_Operational_Cost_USD", "lower"),
        ("Unit Electricity Cost ($/kWh)", "Unit_Cost_USD_per_kWh", "lower"),
        ("Peak Grid Import (kW)", "Peak_Grid_Import_kW", "lower"),
        ("Grid Peak-to-Average Ratio", "Grid_Peak_to_Average_Ratio", "lower"),
        ("Self-Consumption Ratio (%)", "Self_Consumption_Ratio_Pct", "higher"),
        ("Self-Sufficiency Ratio (%)", "Self_Sufficiency_Ratio_Pct", "higher"),
    ]

    for label, key, direction in comparisons:
        val_react = metrics_summary["Reactive"][key]
        val_pred = metrics_summary["Predictive_MPC"][key]

        if direction == "lower":
            pct_change = ((val_react - val_pred) / val_react * 100.0) if val_react != 0 else 0.0
            imp_str = f"-{pct_change:.1f}% (Better)" if pct_change > 0 else f"+{abs(pct_change):.1f}%"
        else:
            pct_change = ((val_pred - val_react) / val_react * 100.0) if val_react != 0 else 0.0
            imp_str = f"+{pct_change:.1f}% (Better)" if pct_change > 0 else f"-{abs(pct_change):.1f}%"

        print(f"{label:<38} | {val_react:<18} | {val_pred:<18} | {imp_str}")

    print("="*85)

    # 5. Export to Excel using xlsxwriter
    export_to_excel(metrics_summary, forecast_eval, controllers)

    # 6. Export Timeseries CSV for Visualizer
    export_timeseries_csv(dataset, controllers, num_hours)

    # 7. Generate Publication Figures and Visual Dashboard
    try:
        from visualizer import generate_svg_timeseries_dispatch, generate_svg_kpi_barchart, generate_interactive_html
        generate_svg_timeseries_dispatch()
        generate_svg_kpi_barchart(metrics_summary)
        generate_interactive_html(metrics_summary, forecast_eval)
        print("All publication figures and interactive HTML generated successfully.")
    except Exception as e:
        print(f"Warning during visualization generation: {e}")

    return {
        "metrics": metrics_summary,
        "forecast_accuracy": forecast_eval,
        "controllers": controllers
    }


def export_to_excel(metrics_summary: dict, forecast_eval: dict, controllers: dict, filename: str = "comparative_metrics.xlsx"):
    workbook = xlsxwriter.Workbook(filename)

    # Formats
    header_fmt = workbook.add_format({'bold': True, 'bg_color': '#1F497D', 'font_color': 'white', 'border': 1, 'align': 'center'})
    bold_fmt = workbook.add_format({'bold': True, 'border': 1})
    cell_fmt = workbook.add_format({'border': 1, 'align': 'right'})
    title_fmt = workbook.add_format({'bold': True, 'font_size': 14, 'font_color': '#1F497D'})

    # Sheet 1: Executive KPI Comparison
    ws1 = workbook.add_worksheet("KPI_Comparison")
    ws1.write(0, 0, "Okha Solar-Tidal Microgrid: Reactive vs. Predictive MPC Performance", title_fmt)
    ws1.write(2, 0, "Performance Metric", header_fmt)
    ws1.write(2, 1, "Conventional Reactive EMS", header_fmt)
    ws1.write(2, 2, "AI Predictive MPC EMS", header_fmt)
    ws1.write(2, 3, "Percentage Improvement", header_fmt)

    row = 3
    for k, v in metrics_summary["Reactive"].items():
        v_react = v
        v_pred = metrics_summary["Predictive_MPC"][k]
        ws1.write(row, 0, k.replace("_", " "), bold_fmt)
        ws1.write(row, 1, v_react, cell_fmt)
        ws1.write(row, 2, v_pred, cell_fmt)

        if "Pct" in k or "Rate" in k or "USD" in k or "Cycles" in k or "kW" in k:
            if v_react != 0:
                imp = ((v_react - v_pred) / v_react) * 100.0
                ws1.write(row, 3, f"{imp:.2f}%", cell_fmt)
            else:
                ws1.write(row, 3, "N/A", cell_fmt)
        else:
            ws1.write(row, 3, "-", cell_fmt)
        row += 1

    ws1.set_column(0, 0, 35)
    ws1.set_column(1, 3, 22)

    # Sheet 2: AI Forecasting Metrics
    ws2 = workbook.add_worksheet("Forecasting_Accuracy")
    ws2.write(0, 0, "AI Multi-Horizon Model Performance on Unseen Test Partition", title_fmt)
    headers_f = ["Signal Target", "MAE (kW)", "RMSE (kW)", "MAPE (%)", "R2 Score"]
    for col, h in enumerate(headers_f):
        ws2.write(2, col, h, header_fmt)

    row = 3
    for target, stats in forecast_eval.items():
        ws2.write(row, 0, target.upper(), bold_fmt)
        ws2.write(row, 1, stats["MAE_kW"], cell_fmt)
        ws2.write(row, 2, stats["RMSE_kW"], cell_fmt)
        ws2.write(row, 3, stats["MAPE_percent"], cell_fmt)
        ws2.write(row, 4, stats["R2_Score"], cell_fmt)
        row += 1

    ws2.set_column(0, 0, 25)
    ws2.set_column(1, 4, 18)

    workbook.close()
    print(f"Summary metrics exported to Excel: {filename}")


def export_timeseries_csv(dataset: dict, controllers: dict, num_hours: int, filename: str = "simulation_timeseries.csv"):
    fieldnames = [
        "hour_index", "pv_power_kw", "tidal_power_kw", "total_renewable_kw",
        "demand_critical_kw", "demand_flex_base_kw",
        "reactive_soc", "reactive_p_ch", "reactive_p_dis", "reactive_p_grid_imp", "reactive_p_curt",
        "predictive_soc", "predictive_p_ch", "predictive_p_dis", "predictive_p_grid_imp", "predictive_p_curt", "predictive_l_flex"
    ]

    with open(filename, mode="w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()

        for t in range(num_hours):
            row = {
                "hour_index": t,
                "pv_power_kw": dataset["pv_power_kw"][t],
                "tidal_power_kw": dataset["tidal_power_kw"][t],
                "total_renewable_kw": dataset["pv_power_kw"][t] + dataset["tidal_power_kw"][t],
                "demand_critical_kw": dataset["demand_critical_kw"][t],
                "demand_flex_base_kw": dataset["demand_flexible_base_kw"][t],

                "reactive_soc": controllers["Reactive"]["logs"]["soc"][t],
                "reactive_p_ch": controllers["Reactive"]["logs"]["p_ch"][t],
                "reactive_p_dis": controllers["Reactive"]["logs"]["p_dis"][t],
                "reactive_p_grid_imp": controllers["Reactive"]["logs"]["p_grid_imp"][t],
                "reactive_p_curt": controllers["Reactive"]["logs"]["p_curt"][t],

                "predictive_soc": controllers["Predictive_MPC"]["logs"]["soc"][t],
                "predictive_p_ch": controllers["Predictive_MPC"]["logs"]["p_ch"][t],
                "predictive_p_dis": controllers["Predictive_MPC"]["logs"]["p_dis"][t],
                "predictive_p_grid_imp": controllers["Predictive_MPC"]["logs"]["p_grid_imp"][t],
                "predictive_p_curt": controllers["Predictive_MPC"]["logs"]["p_curt"][t],
                "predictive_l_flex": controllers["Predictive_MPC"]["logs"]["l_flex"][t],
            }
            writer.writerow(row)

    print(f"Detailed timeseries simulation data exported to: {filename}")


if __name__ == "__main__":
    run_comparative_benchmark()
