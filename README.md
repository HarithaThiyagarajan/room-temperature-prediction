# Room Temperature Prediction Using AI Algorithms

## 1. Project Overview

This project focuses on estimating room temperature using three AI and statistical approaches:

1. Kalman Filter
2. Hidden Markov Model (HMM)
3. Dynamic Bayesian Network (DBN)

The project uses a simulated dataset containing room temperature, noisy temperature measurements, humidity, and Air Conditioner (AC) status.

The main objective is to implement these three algorithms, compare their prediction performance, identify the best-performing algorithm using evaluation metrics, and visualize the results through graphs and a web-based frontend dashboard.

## 2. Objectives

- Generate a simulated room temperature dataset.
- Introduce sensor noise into temperature measurements.
- Estimate room temperature using three different algorithms.
- Compare the performance of the algorithms.
- Evaluate prediction accuracy using MAE and RMSE.
- Identify the best-performing algorithm.
- Visualize temperature predictions and comparison results.
- Develop a frontend dashboard to display the project results.

## 3. Dataset Description

The project uses simulated data representing room environmental conditions.

### Dataset Attributes

| Attribute | Description |
|---|---|
| Time | Time step of the observation |
| Temperature | Actual room temperature in °C |
| Measured Temperature | Temperature recorded with sensor noise |
| Humidity | Room humidity level |
| AC Status | Air conditioner status (ON/OFF) |

### Dataset Generation

The main Python program generates 1,000 simulated observations.

The simulated temperature is influenced by:
- Outside temperature effects.
- Air conditioner status.
- Natural temperature adjustment.
- Random variations.

Sensor noise is added to the actual temperature to simulate imperfect sensor readings.

The dataset is divided chronologically:

- Training Data: First 80% (800 observations).
- Testing Data: Final 20% (200 observations).

**Note:** `dataset.py` also contains a separate small sample dataset with 12 observations. The main prediction program independently generates its 1,000-observation dataset.

## 4. Algorithms Implemented

### 4.1 Kalman Filter

The Kalman Filter estimates the actual room temperature by reducing noise in sensor measurements.

It uses:
- Initial temperature estimate.
- Process noise.
- Measurement noise.
- Predicted uncertainty.
- Kalman Gain.

The Kalman Gain determines how much importance is given to the new sensor measurement compared with the previous estimate.

The estimated temperature is updated using the sensor measurement.

### 4.2 Hidden Markov Model (HMM)

The Hidden Markov Model identifies hidden temperature states using observed environmental conditions.

The implementation uses:
- Measured temperature.
- Humidity.

A Gaussian Hidden Markov Model with three hidden states is trained using the training dataset.

The mean actual temperature corresponding to each learned hidden state is calculated. The hidden states identified from the testing observations are then converted into temperature estimates using these learned mean values.

### 4.3 Dynamic Bayesian Network (DBN)

The Dynamic Bayesian Network approach estimates room temperature using probability-based relationships between environmental conditions.

The implementation uses:
- Measured temperature category.
- Humidity category.
- AC status.
- Actual temperature category.

Continuous temperature and humidity values are converted into discrete categories.

A conditional probability table is constructed using the training data.

Laplace smoothing is applied to avoid zero probabilities.

The probabilities are used to calculate the expected temperature estimate for each testing observation.

## 5. Project Workflow

The complete project follows these steps:

1. Generate the simulated room temperature dataset.
2. Add noise to the temperature sensor measurements.
3. Divide the dataset into training and testing data.
4. Apply the Kalman Filter for temperature estimation.
5. Train the Hidden Markov Model and estimate temperature using hidden states.
6. Construct conditional probabilities for the DBN approach and estimate temperature.
7. Compare the predicted temperatures with actual temperatures.
8. Calculate MAE and RMSE for all three algorithms.
9. Identify the algorithm with the lowest RMSE.
10. Generate temperature comparison and error comparison graphs.
11. Save the generated results into CSV files.
12. Display the results through the frontend dashboard.

## 6. Model Evaluation

The three algorithms are evaluated using the following metrics:

### Mean Absolute Error (MAE)

MAE calculates the average absolute difference between actual and predicted temperatures.

Lower MAE indicates better prediction accuracy.

### Root Mean Squared Error (RMSE)

RMSE calculates the square root of the average squared prediction errors.

Lower RMSE indicates better prediction accuracy and gives greater weight to larger errors.

### Performance Comparison

| Algorithm | MAE (°C) | RMSE (°C) |
|---|---:|---:|
| Kalman Filter | 0.2680 | 0.3314 |
| HMM | 2.2913 | 2.6204 |
| DBN | 1.2608 | 1.4640 |

### Best-Performing Algorithm

**Kalman Filter** achieved the lowest MAE and RMSE in this experiment.

Therefore, it is the best-performing algorithm among the three methods for the current simulated dataset and implementation.

## 7. Graphical Visualization

The Python program generates two graphs.

### 7.1 Temperature Estimation Comparison

This graph compares:
- Actual temperature.
- Kalman Filter estimation.
- HMM estimation.
- DBN estimation.

It helps visualize how closely each algorithm follows the actual room temperature.

### 7.2 Prediction Error Comparison

A bar chart is generated to compare the RMSE values of the three algorithms.

It helps identify which algorithm produces the lowest prediction error.

## 8. Frontend Dashboard

A web-based dashboard is developed using HTML, CSS, and JavaScript to present the generated project results.

### Dashboard Features

- Displays room temperature.
- Displays humidity level.
- Displays AC status.
- Identifies the best-performing algorithm based on RMSE.
- Displays MAE and RMSE for all three algorithms.
- Provides a temperature prediction comparison chart.
- Uses CSV files generated by the Python program.

### Frontend Technologies

- HTML – Structure of the dashboard.
- CSS – Styling and layout.
- JavaScript – Loading CSV data and displaying results.
- Chart.js – Graphical representation of temperature predictions.

### Frontend Files

- `frontend/index.html` – Dashboard structure.
- `frontend/style.css` – Dashboard design and styling.
- `frontend/script.js` – CSV loading, data processing, and dashboard functionality.

The JavaScript program reads the generated CSV files and updates the dashboard with the latest available environmental readings and model evaluation results.

## 9. Project Files

| File | Description |
|---|---|
| `room_temperature_prediction.py` | Main program implementing all three algorithms, evaluation, graphs, and result generation |
| `dataset.py` | Separate sample dataset generation script |
| `room_temperature_results.csv` | Complete generated dataset and available estimates |
| `room_temperature_test_predictions.csv` | Actual and predicted temperatures for the testing period |
| `model_comparison.csv` | MAE and RMSE comparison of all three algorithms |
| `requirements.txt` | Required Python libraries |
| `frontend/index.html` | Frontend dashboard structure |
| `frontend/style.css` | Frontend styling |
| `frontend/script.js` | Frontend functionality |
| `docs/` | Copy of frontend files retained for the GitHub Pages publishing setup |
| `README.md` | Project documentation |

## 10. Technologies and Libraries Used

### Programming Languages
- Python
- HTML
- CSS
- JavaScript

### Python Libraries
- NumPy
- Pandas
- Matplotlib
- hmmlearn

### Frontend Library
- Chart.js

### Development Tools
- Visual Studio Code
- Git
- GitHub

## 11. Installation and Requirements

Install Python 3.13.

Open the project folder in Visual Studio Code and open the terminal.

Install the required libraries:

```bash
py -3.13 -m pip install -r requirements.txt
```

The requirements file contains:

- numpy
- pandas
- matplotlib
- hmmlearn

## 12. Execution Procedure

### Step 1: Run the Main Python Program

```bash
py -3.13 room_temperature_prediction.py
```

The program generates the simulated dataset, applies all three algorithms, evaluates their performance, displays graphs, and saves the result files.

### Step 2: Run the Sample Dataset Script (Optional)

```bash
py -3.13 dataset.py
```

This displays the separate sample dataset.

### Step 3: Run the Frontend Dashboard

Open the terminal in the main project folder and execute:

```bash
py -3.13 -m http.server 8000
```

Open the following address in your browser:

```text
http://localhost:8000/frontend/
```

The local server allows the dashboard JavaScript to fetch the CSV files from the project folder.

The browser requires an internet connection to load the Chart.js library from its CDN.

## 13. Expected Output

After executing the main Python program, the following files are generated:

1. `room_temperature_results.csv`
2. `room_temperature_test_predictions.csv`
3. `model_comparison.csv`

The program also displays:
- Dataset information.
- Training and testing sample counts.
- Completion messages for all three algorithms.
- Learned HMM temperature states.
- MAE and RMSE comparison.
- Best-performing algorithm.
- Temperature estimation graph.
- Prediction error comparison graph.

The frontend dashboard presents the generated readings, performance metrics, and temperature prediction chart.

## 14. Conclusion

This project implements and compares three approaches for room temperature estimation: Kalman Filter, Hidden Markov Model, and Dynamic Bayesian Network.

The performance of the algorithms is evaluated using Mean Absolute Error and Root Mean Squared Error.

Based on the current experimental results, the Kalman Filter achieves the lowest prediction error among the three algorithms.

The project also demonstrates how Python-based prediction results can be presented through a web-based frontend dashboard.

## 15. Limitations

- The dataset is simulated and does not represent actual real-world sensor recordings.
- The results depend on the current dataset, parameters, and implementation.
- The frontend dashboard displays previously generated CSV results; it does not directly communicate with live temperature sensors.
- The comparison does not establish that one algorithm will perform best in every real-world environment.