
from flask import Flask, request, jsonify, send_from_directory  
from flask_cors import CORS
import pickle
import numpy as np
import pandas as pd
from pathlib import Path

app = Flask(__name__)
@app.route("/dashboard/")
def dashboard():
    return send_from_directory(
        Path(__file__).parent / "docs",
        "index.html"
    )


@app.route("/dashboard/<path:filename>")
def dashboard_files(filename):
    return send_from_directory(
        Path(__file__).parent / "docs",
        filename
    )
CORS(app)

# ==========================================
# 1. LOAD TRAINED MODELS
# ==========================================

MODEL_PATH = Path(__file__).parent / "temperature_models.pkl"

with open(MODEL_PATH, "rb") as file:
    model_data = pickle.load(file)

hmm = model_data["hmm"]
state_temperature_means = model_data["state_temperature_means"]
cpt = model_data["cpt"]
category_means = model_data["category_means"]

kalman_estimate = model_data["kalman_estimate"]
kalman_uncertainty = model_data["kalman_uncertainty"]

process_noise = model_data["process_noise"]
measurement_noise = model_data["measurement_noise"]

print("Trained models loaded successfully!")


# ==========================================
# 2. HOME ROUTE
# ==========================================

@app.route("/")
def home():

    return jsonify({
        "message": "Room Temperature Prediction API is running!",
        "models": [
            "Kalman Filter",
            "Hidden Markov Model",
            "Dynamic Bayesian Network"
        ]
    })


# ==========================================
# 3. TEMPERATURE PREDICTION API
# ==========================================

@app.route("/predict", methods=["POST"])
def predict():

    try:

        data = request.get_json()

        if not data:
            return jsonify({"error": "Please provide input data"}), 400

        temperature = float(data["temperature"])
        humidity = float(data["humidity"])
        ac_status = int(data["ac_status"])

        if not np.isfinite(temperature):
            return jsonify({"error": "Invalid temperature"}), 400

        if not np.isfinite(humidity) or not 0 <= humidity <= 100:
            return jsonify({
                "error": "Humidity must be between 0 and 100"
            }), 400

        if ac_status not in [0, 1]:
            return jsonify({
                "error": "AC status must be 0 or 1"
            }), 400


        # ==================================
        # 4. KALMAN FILTER PREDICTION
        # ==================================

        predicted_uncertainty = (
            kalman_uncertainty + process_noise
        )

        gain = predicted_uncertainty / (
            predicted_uncertainty + measurement_noise
        )

        kalman_prediction = (
            kalman_estimate
            + gain * (temperature - kalman_estimate)
        )


        # ==================================
        # 5. HIDDEN MARKOV MODEL PREDICTION
        # ==================================

        hmm_input = np.array([
            [temperature, humidity]
        ])

        hidden_state = int(hmm.predict(hmm_input)[0])

        hmm_prediction = float(
            state_temperature_means[hidden_state]
        )


        # ==================================
        # 6. DYNAMIC BAYESIAN NETWORK
        # ==================================

        temperature_edges = [0, 24, 28, 32, 40]
        humidity_edges = [0, 45, 60, 75, 100]

        measured_bin = int(pd.cut(
            [temperature],
            bins=temperature_edges,
            labels=[0, 1, 2, 3],
            include_lowest=True
        )[0])

        humidity_bin = int(pd.cut(
            [humidity],
            bins=humidity_edges,
            labels=[0, 1, 2, 3],
            include_lowest=True
        )[0])

        key = (
            measured_bin,
            humidity_bin,
            ac_status
        )

        if key in cpt.index:
            probabilities = cpt.loc[key].to_numpy(dtype=float)
        else:
            probabilities = cpt.sum(axis=0).to_numpy(dtype=float)

        probabilities = probabilities / probabilities.sum()

        dbn_prediction = sum(
            probabilities[category] * category_means[category]
            for category in [0, 1, 2, 3]
        )


        # ==================================
        # 7. RETURN ALL THREE PREDICTIONS
        # ==================================

        return jsonify({

            "message": "Temperature predictions generated successfully!",

            "input": {
                "temperature": temperature,
                "humidity": humidity,
                "ac_status": ac_status
            },

            "predictions": {
                "kalman_filter": round(float(kalman_prediction), 2),
                "hmm": round(float(hmm_prediction), 2),
                "dbn": round(float(dbn_prediction), 2)
            },

            "best_algorithm": "Kalman Filter"

        })


    except (KeyError, TypeError, ValueError) as error:

        return jsonify({
            "error": "Invalid input data",
            "details": str(error)
        }), 400

    except Exception as error:

        return jsonify({
            "error": "Prediction failed",
            "details": str(error)
        }), 500


# ==========================================
# 8. RUN FLASK APPLICATION
# ==========================================

if __name__ == "__main__":
    app.run(debug=True)
