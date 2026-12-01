
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from hmmlearn.hmm import GaussianHMM

# ==========================================
# 1. GENERATE THE SHARED DATASET
# ==========================================

np.random.seed(42)

n = 1000
time = np.arange(n)

# Simulated humidity
humidity = (
    60 + 10 * np.sin(time / 50)
    + np.random.normal(0, 2, n)
)
humidity = np.clip(humidity, 30, 85)

# AC status: 0 = OFF, 1 = ON
ac_status = np.array([
    1 if i % 100 < 50 else 0
    for i in range(n)
])

# Simulated actual room temperature
temperature = np.zeros(n)
temperature[0] = 29.0

for i in range(1, n):
    outside_effect = 0.08 * np.sin(time[i] / 80)
    ac_effect = -0.10 if ac_status[i] == 1 else 0.10
    natural_adjustment = 0.04 * (29 - temperature[i - 1])

    temperature[i] = (
        temperature[i - 1]
        + outside_effect
        + ac_effect
        + natural_adjustment
        + np.random.normal(0, 0.10)
    )

temperature = np.clip(temperature, 20, 36)

# Noisy sensor measurements
measured_temperature = (
    temperature + np.random.normal(0, 0.5, n)
)

data = pd.DataFrame({
    "time": time,
    "temperature": temperature,
    "measured_temperature": measured_temperature,
    "humidity": humidity,
    "ac_status": ac_status
})

# Training data: first 80%
# Testing data: final 20%
split = int(0.8 * n)

train = data.iloc[:split].copy()
test = data.iloc[split:].copy()

print("Dataset created:", data.shape)
print("Training samples:", len(train))
print("Testing samples:", len(test))


# ==========================================
# 2. KALMAN FILTER
# ==========================================

estimate = train["measured_temperature"].iloc[0]
uncertainty = 1.0

process_noise = 0.05
measurement_noise = 0.25

kalman_all = []

for measurement in data["measured_temperature"]:

    # Predict uncertainty
    predicted_uncertainty = uncertainty + process_noise

    # Calculate Kalman Gain
    gain = predicted_uncertainty / (
        predicted_uncertainty + measurement_noise
    )

    # Update estimate using the measurement
    estimate = estimate + gain * (measurement - estimate)

    # Update uncertainty
    uncertainty = (1 - gain) * predicted_uncertainty

    kalman_all.append(estimate)

data["kalman_estimate"] = kalman_all

kalman_predictions = data["kalman_estimate"].iloc[split:].to_numpy()

print("\nKalman Filter completed!")


# ==========================================
# 3. HIDDEN MARKOV MODEL (HMM)
# ==========================================

# HMM observes temperature and humidity
features = ["measured_temperature", "humidity"]

hmm = GaussianHMM(
    n_components=3,
    covariance_type="diag",
    n_iter=200,
    random_state=42
)

hmm.fit(train[features].to_numpy())

# Learn temperature means for each hidden state
train_states = hmm.predict(train[features].to_numpy())

state_temperature_means = {}

for state in range(3):
    mask = train_states == state

    if np.any(mask):
        state_temperature_means[state] = train["temperature"].to_numpy()[mask].mean()
    else:
        state_temperature_means[state] = train["temperature"].mean()

# Predict hidden states for test observations
test_states = hmm.predict(test[features].to_numpy())

# Convert hidden states to temperature estimates
hmm_predictions = np.array([
    state_temperature_means[state]
    for state in test_states
])

data["hmm_state"] = np.nan
data.loc[train.index, "hmm_state"] = train_states
data.loc[test.index, "hmm_state"] = test_states

print("\nHMM completed!")
print("Learned mean temperature for each state:")

for state, mean_temp in state_temperature_means.items():
    print(f"State {state}: {mean_temp:.2f} °C")


# ==========================================
# 4. DYNAMIC BAYESIAN NETWORK (DBN)
# ==========================================

# Discretize continuous readings into categories
temperature_edges = [0, 24, 28, 32, 40]
temperature_labels = [0, 1, 2, 3]

humidity_edges = [0, 45, 60, 75, 100]
humidity_labels = [0, 1, 2, 3]

for frame in (train, test):
    frame["measured_bin"] = pd.cut(
        frame["measured_temperature"],
        bins=temperature_edges,
        labels=temperature_labels,
        include_lowest=True
    ).astype(int)

    frame["humidity_bin"] = pd.cut(
        frame["humidity"],
        bins=humidity_edges,
        labels=humidity_labels,
        include_lowest=True
    ).astype(int)

    frame["temperature_bin"] = pd.cut(
        frame["temperature"],
        bins=temperature_edges,
        labels=temperature_labels,
        include_lowest=True
    ).astype(int)

# Learn the conditional probability table from training data.
# P(actual temperature category |
#   measured temperature category, humidity category, AC status)

cpt = train.groupby(
    ["measured_bin", "humidity_bin", "ac_status", "temperature_bin"],
    observed=True
).size().unstack(fill_value=0)

# Ensure all temperature categories exist
cpt = cpt.reindex(columns=temperature_labels, fill_value=0)

# Laplace smoothing avoids zero probabilities
cpt = cpt + 1

# Representative temperature for each category,
# learned using training data only
category_means = train.groupby(
    "temperature_bin",
    observed=True
)["temperature"].mean().to_dict()

# Fallback values if a category is absent
for category, midpoint in enumerate([22, 26, 30, 34]):
    category_means.setdefault(category, midpoint)

dbn_predictions = []

for _, row in test.iterrows():

    key = (
        row["measured_bin"],
        row["humidity_bin"],
        row["ac_status"]
    )

    # Find matching conditional probabilities
    if key in cpt.index:
        probabilities = cpt.loc[key].to_numpy(dtype=float)
    else:
        # Fallback when the combination was unseen
        probabilities = cpt.sum(axis=0).to_numpy(dtype=float)

    probabilities = probabilities / probabilities.sum()

    # Expected temperature using category probabilities
    predicted_temp = sum(
        probabilities[category] * category_means[category]
        for category in temperature_labels
    )

    dbn_predictions.append(predicted_temp)

dbn_predictions = np.array(dbn_predictions)

print("\nDBN completed!")


# ==========================================
# 5. EVALUATE ALL THREE METHODS
# ==========================================

actual = test["temperature"].to_numpy()

def calculate_mae(actual, predicted):
    return np.mean(np.abs(actual - predicted))

def calculate_rmse(actual, predicted):
    return np.sqrt(np.mean((actual - predicted) ** 2))

results = pd.DataFrame({
    "Algorithm": [
        "Kalman Filter",
        "HMM",
        "DBN"
    ],
    "MAE (°C)": [
        calculate_mae(actual, kalman_predictions),
        calculate_mae(actual, hmm_predictions),
        calculate_mae(actual, dbn_predictions)
    ],
    "RMSE (°C)": [
        calculate_rmse(actual, kalman_predictions),
        calculate_rmse(actual, hmm_predictions),
        calculate_rmse(actual, dbn_predictions)
    ]
})

print("\n==========================================")
print("MODEL COMPARISON")
print("==========================================")
print(results.round(4).to_string(index=False))

best_model = results.loc[
    results["RMSE (°C)"].idxmin(), "Algorithm"
]

print("\nLowest test RMSE:", best_model)


# ==========================================
# 6. GRAPH: TEMPERATURE ESTIMATION
# ==========================================

plt.figure(figsize=(12, 5))

plt.plot(
    test["time"],
    actual,
    label="Actual Temperature",
    linewidth=2
)

plt.plot(
    test["time"],
    kalman_predictions,
    label="Kalman Filter"
)

plt.plot(
    test["time"],
    hmm_predictions,
    label="HMM"
)

plt.plot(
    test["time"],
    dbn_predictions,
    label="DBN"
)

plt.xlabel("Time Step")
plt.ylabel("Temperature (°C)")
plt.title("Room Temperature: Model Comparison")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()


# ==========================================
# 7. GRAPH: ERROR COMPARISON
# ==========================================

plt.figure(figsize=(8, 5))

plt.bar(
    results["Algorithm"],
    results["RMSE (°C)"]
)

plt.ylabel("RMSE (°C)")
plt.title("Prediction Error Comparison")
plt.grid(axis="y")
plt.tight_layout()
plt.show()


# ==========================================
# 8. SAVE RESULTS
# ==========================================

data.to_csv("room_temperature_results.csv", index=False)

comparison = test[[
    "time",
    "temperature",
    "measured_temperature",
    "humidity",
    "ac_status"
]].copy()

comparison["kalman_prediction"] = kalman_predictions
comparison["hmm_prediction"] = hmm_predictions
comparison["dbn_prediction"] = dbn_predictions

comparison.to_csv(
    "room_temperature_test_predictions.csv",
    index=False
)

results.to_csv("model_comparison.csv", index=False)

print("\nFiles saved successfully:")
print("1. room_temperature_results.csv")
print("2. room_temperature_test_predictions.csv")
print("3. model_comparison.csv")
print("\nAll three algorithms completed!")

# ==========================================
# 9. SAVE TRAINED MODEL COMPONENTS
# ==========================================

import pickle

model_data = {
    "hmm": hmm,
    "state_temperature_means": state_temperature_means,
    "cpt": cpt,
    "category_means": category_means,
    "kalman_estimate": estimate,
    "kalman_uncertainty": uncertainty,
    "process_noise": process_noise,
    "measurement_noise": measurement_noise,
    "hmm_features": train[features].to_numpy()
}

with open("temperature_models.pkl", "wb") as file:
    pickle.dump(model_data, file)

print("\nTrained models saved successfully!")