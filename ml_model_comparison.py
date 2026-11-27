"""
Comprehensive Machine Learning Model Comparison and Benchmarking.
Evaluates:
1. Ridge Regression (Baseline)
2. Support Vector Regression (SVR - RBF kernel, scaled features)
3. Random Forest Regressor (RF)
4. Gradient Boosting Regressor (GBR)
5. Multi-Layer Perceptron Neural Network (MLP)

Evaluated across all 4 microgrid signals:
- Solar PV Generation (kW)
- Tidal Stream Generation (kW)
- Critical Demand (kW)
- Flexible Demand (kW)
"""

import os
os.environ["LOKY_MAX_CPU_COUNT"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"

import time
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from sklearn.svm import SVR
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.neural_network import MLPRegressor
from sklearn.metrics import mean_absolute_error, root_mean_squared_error, r2_score

from data_engine import OkhaMicrogridDatasetGenerator

def run_ml_benchmark(dataset=None, train_fraction=0.70):
    if dataset is None:
        generator = OkhaMicrogridDatasetGenerator()
        dataset = generator.generate_annual_dataset()

    hours = dataset["hour_index"]
    hour_of_day = dataset["hour_of_day"]
    day_of_year = dataset["day_of_year"]
    n_total = len(hours)
    n_train = int(n_total * train_fraction)

    # 1. Feature Engineering:
    sin_h1 = np.sin(2.0 * np.pi * hour_of_day / 24.0)
    cos_h1 = np.cos(2.0 * np.pi * hour_of_day / 24.0)
    sin_h2 = np.sin(4.0 * np.pi * hour_of_day / 24.0)
    cos_h2 = np.cos(4.0 * np.pi * hour_of_day / 24.0)
    sin_h3 = np.sin(6.0 * np.pi * hour_of_day / 24.0)
    cos_h3 = np.cos(6.0 * np.pi * hour_of_day / 24.0)

    sin_d1 = np.sin(2.0 * np.pi * day_of_year / 365.25)
    cos_d1 = np.cos(2.0 * np.pi * day_of_year / 365.25)

    omega_M2 = 2.0 * np.pi / 12.4206012
    omega_S2 = 2.0 * np.pi / 12.0000000
    omega_N2 = 2.0 * np.pi / 12.6583482
    omega_spring_neap = omega_S2 - omega_M2

    sin_M2 = np.sin(omega_M2 * hours)
    cos_M2 = np.cos(omega_M2 * hours)
    sin_S2 = np.sin(omega_S2 * hours)
    cos_S2 = np.cos(omega_S2 * hours)

    sin_2M2 = np.sin(2.0 * omega_M2 * hours)
    cos_2M2 = np.cos(2.0 * omega_M2 * hours)
    sin_2S2 = np.sin(2.0 * omega_S2 * hours)
    cos_2S2 = np.cos(2.0 * omega_S2 * hours)

    sin_sn = np.sin(omega_spring_neap * hours)
    cos_sn = np.cos(omega_spring_neap * hours)

    t_amb = dataset["t_amb_c"] / 40.0
    ghi_proxy = np.maximum(0.0, np.sin(np.pi * (hour_of_day - 6.0) / 12.0))
    ghi_proxy = np.where((hour_of_day >= 6) & (hour_of_day <= 18), ghi_proxy, 0.0)

    X_raw = np.column_stack([
        sin_h1, cos_h1, sin_h2, cos_h2, sin_h3, cos_h3,
        sin_d1, cos_d1,
        sin_M2, cos_M2, sin_S2, cos_S2,
        sin_2M2, cos_2M2, sin_2S2, cos_2S2,
        sin_sn, cos_sn,
        t_amb, ghi_proxy
    ])

    scaler = StandardScaler()
    X_train = scaler.fit_transform(X_raw[:n_train])
    X_test = scaler.transform(X_raw[n_train:])

    target_keys = {
        "Solar_PV": "pv_power_kw",
        "Tidal_Stream": "tidal_power_kw",
        "Critical_Load": "demand_critical_kw",
        "Flexible_Load": "demand_flexible_base_kw"
    }

    # Tuned fast ML Models
    models_to_test = {
        "Ridge_Regression": lambda: Ridge(alpha=1.0),
        "Support_Vector_Regression_SVR": lambda: SVR(C=20.0, epsilon=0.5, kernel='rbf', max_iter=2500),
        "Random_Forest": lambda: RandomForestRegressor(n_estimators=35, max_depth=10, random_state=42, n_jobs=1),
        "Gradient_Boosting": lambda: GradientBoostingRegressor(n_estimators=45, max_depth=4, learning_rate=0.15, random_state=42),
        "MLP_Neural_Network": lambda: MLPRegressor(hidden_layer_sizes=(48, 24), max_iter=180, random_state=42, early_stopping=True)
    }

    results = {}

    print("\n" + "="*95, flush=True)
    print("RUNNING MACHINE LEARNING BENCHMARK ACROSS MICROGRID TARGET SIGNALS", flush=True)
    print("="*95, flush=True)

    for target_name, col_name in target_keys.items():
        y_train = dataset[col_name][:n_train]
        y_test = dataset[col_name][n_train:]
        results[target_name] = {}

        print(f"\n--- Target: {target_name.upper()} (Test Mean: {np.mean(y_test):.2f} kW, Std: {np.std(y_test):.2f} kW) ---", flush=True)
        print(f"{'Model Architecture':<32} | {'MAE (kW)':<10} | {'RMSE (kW)':<10} | {'MAPE (%)':<10} | {'R² Score':<10} | {'Train Time (s)':<14}", flush=True)
        print("-" * 95, flush=True)

        for model_name, model_fn in models_to_test.items():
            t0 = time.time()
            m = model_fn()
            m.fit(X_train, y_train)
            train_time = time.time() - t0

            y_pred = m.predict(X_test)
            if "Solar" in target_name or "Tidal" in target_name:
                y_pred = np.maximum(0.0, y_pred)
            else:
                y_pred = np.maximum(5.0, y_pred)

            mae = mean_absolute_error(y_test, y_pred)
            rmse = root_mean_squared_error(y_test, y_pred)
            r2 = r2_score(y_test, y_pred)

            nonzero = y_test > 1.0
            mape = np.mean(np.abs((y_test[nonzero] - y_pred[nonzero]) / y_test[nonzero])) * 100.0 if np.sum(nonzero) > 0 else 0.0

            results[target_name][model_name] = {
                "MAE": round(float(mae), 2),
                "RMSE": round(float(rmse), 2),
                "MAPE": round(float(mape), 2),
                "R2": round(float(r2), 4),
                "train_time_s": round(train_time, 2)
            }

            print(f"{model_name:<32} | {mae:<10.2f} | {rmse:<10.2f} | {mape:<10.2f} | {r2:<10.4f} | {train_time:<14.2f}", flush=True)

    return results

if __name__ == "__main__":
    run_ml_benchmark()
