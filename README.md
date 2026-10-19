# Room Temperature Prediction

## Project Overview
This project explores room temperature estimation using three AI and statistical approaches: Kalman Filter, Hidden Markov Model (HMM), and Dynamic Bayesian Network (DBN).

The project uses a simulated dataset containing room temperature, noisy temperature measurements, humidity, and air conditioner (AC) status.

## Algorithms
- **Kalman Filter:** Estimates temperature by reducing sensor noise.
- **Hidden Markov Model (HMM):** Identifies hidden states from temperature and humidity observations.
- **Dynamic Bayesian Network (DBN):** Uses discretized temperature, humidity, and AC status to estimate temperature categories.

## Model Evaluation
The models are compared using:
- Mean Absolute Error (MAE)
- Root Mean Squared Error (RMSE)

The results are specific to the simulated dataset and current implementation.

## Project Files
- `room_temperature_prediction.py` — main program containing the algorithms.
- `dataset.py` — dataset script.
- `room_temperature_results.csv` — generated dataset and estimates.
- `room_temperature_test_predictions.csv` — test-period predictions.
- `model_comparison.csv` — evaluation metrics.
- `requirements.txt` — required Python libraries.

## Installation

Install Python 3.13, then install the dependencies:

```bash
py -3.13 -m pip install -r requirements.txt
```

## Run the Project

```bash
py -3.13 room_temperature_prediction.py
```

## Note
The dataset is simulated for educational purposes. The comparison does not establish which algorithm is best for every real-world room-temperature prediction task.
