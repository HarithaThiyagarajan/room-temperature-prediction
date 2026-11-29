# Room Temperature Prediction

## Project Overview

This project explores room temperature estimation using three AI and statistical approaches: **Kalman Filter, Hidden Markov Model (HMM), and Dynamic Bayesian Network (DBN).**

The project uses a simulated dataset containing room temperature, noisy temperature measurements, humidity, and air conditioner (AC) status.

It also includes a web-based frontend dashboard to present the project results and provide a user-friendly interface.

## Algorithms

- **Kalman Filter:** Estimates temperature by reducing sensor noise.
- **Hidden Markov Model (HMM):** Identifies hidden states from temperature and humidity observations.
- **Dynamic Bayesian Network (DBN):** Uses discretized temperature, humidity, and AC status to estimate temperature categories.

## Model Evaluation

The models are compared using:

- Mean Absolute Error (MAE)
- Root Mean Squared Error (RMSE)

### Performance Comparison

| Algorithm | MAE (°C) | RMSE (°C) |
|---|---:|---:|
| Kalman Filter | 0.2680 | 0.3314 |
| HMM | 2.2913 | 2.6204 |
| DBN | 1.2608 | 1.4640 |

**Best-performing model in this experiment:** Kalman Filter, with the lowest MAE and RMSE.

The results are specific to the simulated dataset and current implementation.

## Frontend Dashboard

The project includes a frontend interface developed using:

- HTML