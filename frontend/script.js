
/* =========================================
   1. LOAD CSV FILES
========================================= */

async function loadCSV(filename) {

    const response = await fetch(filename);

    if (!response.ok) {
        throw new Error("Unable to load " + filename);
    }

    const csvText = await response.text();

    return parseCSV(csvText);
}


/* =========================================
   2. CONVERT CSV TEXT INTO JAVASCRIPT DATA
========================================= */

function parseCSV(csvText) {

    const lines = csvText.trim().split(/\r?\n/);

    if (lines.length < 2) {
        return [];
    }

    // Read column names
    const headers = splitCSVLine(lines[0]).map(header =>
        header.replace(/^\uFEFF/, "").trim()
    );

    // Convert each row into an object
    return lines.slice(1).filter(line => line.trim() !== "").map(line => {

        const values = splitCSVLine(line);

        const row = {};

        headers.forEach((header, index) => {
            row[header] = (values[index] || "").trim();
        });

        return row;

    });
}


/* =========================================
   3. HANDLE CSV VALUES
========================================= */

function splitCSVLine(line) {

    const values = [];

    let currentValue = "";
    let insideQuotes = false;

    for (let i = 0; i < line.length; i++) {

        const character = line[i];

        if (character === '"') {

            if (insideQuotes && line[i + 1] === '"') {
                currentValue += '"';
                i++;
            } else {
                insideQuotes = !insideQuotes;
            }

        } else if (character === "," && !insideQuotes) {

            values.push(currentValue);
            currentValue = "";

        } else {

            currentValue += character;

        }
    }

    values.push(currentValue);

    return values;
}


/* =========================================
   4. HELPER FUNCTIONS
========================================= */

function getElement(id) {
    return document.getElementById(id);
}


function getNumber(value) {

    const number = Number(value);

    return Number.isFinite(number) ? number : null;
}


function formatNumber(value) {

    const number = getNumber(value);

    return number === null ? "N/A" : number.toFixed(2);
}


function showValue(id, value) {

    const element = getElement(id);

    if (element) {
        element.textContent = value;
    }
}


/* =========================================
   5. DISPLAY TEMPERATURE INFORMATION
========================================= */

function displayTemperature(results) {

    if (results.length === 0) {
        throw new Error("Temperature results are empty.");
    }

    // Get the latest available record
    const latest = results[results.length - 1];

    showValue(
        "temperature",
        formatNumber(latest.temperature) + " °C"
    );

    showValue(
        "humidity",
        formatNumber(latest.humidity) + " %"
    );


    // Convert AC status into readable text
    const ac = String(latest.ac_status).trim().toLowerCase();

    let acText = "N/A";

    if (["1", "on", "true", "yes"].includes(ac)) {
        acText = "ON";
    } else if (["0", "off", "false", "no"].includes(ac)) {
        acText = "OFF";
    }

    showValue("acStatus", acText);
}


/* =========================================
   6. DISPLAY ALGORITHM PERFORMANCE
========================================= */

function displayAlgorithmMetrics(comparison) {

    const algorithms = {

    "kalman filter": {
        mae: "kalmanMAE",
        rmse: "kalmanRMSE"
    },

    "hmm": {
        mae: "hmmMAE",
        rmse: "hmmRMSE"
    },

    "hidden markov model": {
        mae: "hmmMAE",
        rmse: "hmmRMSE"
    },

    "dbn": {
        mae: "dbnMAE",
        rmse: "dbnRMSE"
    },

    "dynamic bayesian network": {
        mae: "dbnMAE",
        rmse: "dbnRMSE"
    }

};


    let bestAlgorithm = null;
    let lowestRMSE = Infinity;


    comparison.forEach(row => {

        const algorithmName = String(row["Algorithm"] || "")
            .trim()
            .toLowerCase();

        const algorithm = algorithms[algorithmName];

        if (!algorithm) {
            return;
        }

        const mae = getNumber(row["MAE (°C)"]);
        const rmse = getNumber(row["RMSE (°C)"]);


        // Display MAE and RMSE
        showValue(
            algorithm.mae,
            mae === null ? "N/A" : formatNumber(mae)
        );

        showValue(
            algorithm.rmse,
            rmse === null ? "N/A" : formatNumber(rmse)
        );


        // Find the algorithm with the lowest RMSE
        if (rmse !== null && rmse < lowestRMSE) {

            lowestRMSE = rmse;

            bestAlgorithm = row["Algorithm"];

        }

    });


    // Display the best-performing algorithm
    showValue(
        "bestAlgorithm",
        bestAlgorithm || "N/A"
    );

}


/* =========================================
   7. TEMPERATURE PREDICTION CHART
========================================= */

function displayTemperatureChart(predictions) {

    const canvas = getElement("temperatureChart");

    if (!canvas) {
        throw new Error("Temperature chart canvas not found.");
    }

    if (typeof Chart === "undefined") {
        throw new Error("Chart.js library is not loaded.");
    }

    if (predictions.length === 0) {
        throw new Error("Prediction data is empty.");
    }


    // Extract chart labels
    const labels = predictions.map(row => row.time);


    // Extract actual temperature
    const actualTemperature = predictions.map(row =>
        getNumber(row.temperature)
    );


    // Extract algorithm predictions
    const kalmanPrediction = predictions.map(row =>
        getNumber(row.kalman_prediction)
    );

    const hmmPrediction = predictions.map(row =>
        getNumber(row.hmm_prediction)
    );

    const dbnPrediction = predictions.map(row =>
        getNumber(row.dbn_prediction)
    );


    // Create the chart
    new Chart(canvas, {

        type: "line",

        data: {

            labels: labels,

            datasets: [

                {
                    label: "Actual Temperature",
                    data: actualTemperature,
                    borderColor: "#38bdf8",
                    backgroundColor: "#38bdf8",
                    borderWidth: 2,
                    pointRadius: 0,
                    tension: 0.3
                },

                {
                    label: "Kalman Filter",
                    data: kalmanPrediction,
                    borderColor: "#22c55e",
                    backgroundColor: "#22c55e",
                    borderWidth: 2,
                    pointRadius: 0,
                    tension: 0.3
                },

                {
                    label: "Hidden Markov Model",
                    data: hmmPrediction,
                    borderColor: "#f59e0b",
                    backgroundColor: "#f59e0b",
                    borderWidth: 2,
                    pointRadius: 0,
                    tension: 0.3
                },

                {
                    label: "Dynamic Bayesian Network",
                    data: dbnPrediction,
                    borderColor: "#f472b6",
                    backgroundColor: "#f472b6",
                    borderWidth: 2,
                    pointRadius: 0,
                    tension: 0.3
                }

            ]

        },


        options: {

            responsive: true,

            maintainAspectRatio: false,

            interaction: {
                mode: "index",
                intersect: false
            },

            plugins: {

                legend: {
                    labels: {
                        color: "#cbd5e1"
                    }
                },

                tooltip: {
                    enabled: true
                }

            },

            scales: {

                x: {

                    ticks: {
                        color: "#cbd5e1",
                        maxTicksLimit: 10
                    },

                    grid: {
                        color: "#334155"
                    },

                    title: {
                        display: true,
                        text: "Time",
                        color: "#cbd5e1"
                    }

                },

                y: {

                    ticks: {
                        color: "#cbd5e1"
                    },

                    grid: {
                        color: "#334155"
                    },

                    title: {
                        display: true,
                        text: "Temperature (°C)",
                        color: "#cbd5e1"
                    }

                }

            }

        }

    });

}


/* =========================================
   8. LOAD ALL PROJECT DATA
========================================= */

async function loadDashboard() {

    try {

        console.log("Loading room temperature data...");


        // Load all three CSV files
        // ../ means go one folder level up

        const [comparison, predictions, results] = await Promise.all([

            loadCSV("../model_comparison.csv"),

            loadCSV("../room_temperature_test_predictions.csv"),

            loadCSV("../room_temperature_results.csv")

        ]);


        // Update dashboard
        displayTemperature(results);

        displayAlgorithmMetrics(comparison);

        displayTemperatureChart(predictions);


        console.log("Dashboard loaded successfully!");

    }

    catch (error) {

        console.error("Dashboard loading error:", error);

        showValue(
            "temperature",
            "Data unavailable"
        );

        showValue(
            "humidity",
            "Data unavailable"
        );

        showValue(
            "acStatus",
            "Data unavailable"
        );

        showValue(
            "bestAlgorithm",
            "Data unavailable"
        );

    }

}


/* =========================================
   9. START DASHBOARD
========================================= */

document.addEventListener("DOMContentLoaded", function () {

    loadDashboard();

});

/* =========================================
   10. LIVE TEMPERATURE PREDICTION
========================================= */

const predictionForm = document.getElementById("predictionForm");

if (predictionForm) {

    predictionForm.addEventListener("submit", async function(event) {

        event.preventDefault();

        const temperature = Number(
            document.getElementById("inputTemperature").value
        );

        const humidity = Number(
            document.getElementById("inputHumidity").value
        );

        const ac_status = Number(
            document.getElementById("inputAC").value
        );

        const button = document.getElementById("predictButton");
        const message = document.getElementById("predictionMessage");

        button.disabled = true;
        button.textContent = "Predicting...";

        message.textContent = "Generating predictions...";

        try {

            const response = await fetch(
                "http://127.0.0.1:5000/predict",
                {
                    method: "POST",

                    headers: {
                        "Content-Type": "application/json"
                    },

                    body: JSON.stringify({
                        temperature: temperature,
                        humidity: humidity,
                        ac_status: ac_status
                    })
                }
            );

            const result = await response.json();

            if (!response.ok) {
                throw new Error(result.error || "Prediction failed");
            }

            // Display all three predictions

            document.getElementById("liveKalman").textContent =
                result.predictions.kalman_filter.toFixed(2) + " °C";

            document.getElementById("liveHMM").textContent =
                result.predictions.hmm.toFixed(2) + " °C";

            document.getElementById("liveDBN").textContent =
                result.predictions.dbn.toFixed(2) + " °C";

            message.textContent =
                "Predictions generated successfully! Best algorithm: " +
                result.best_algorithm;

        }

        catch (error) {

            console.error("Prediction error:", error);

            message.textContent = "Error: " + error.message;

        }

        finally {

            button.disabled = false;
            button.textContent = "Predict Temperature";

        }

    });

}
