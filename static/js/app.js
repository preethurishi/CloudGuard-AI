
const API = "/api";

let resourceChart = null;
let analyticsChart = null;
let currentMetrics = {};
let refreshTimer = null;

// -------------------------------
// Navigation
// -------------------------------


function navigateTo(pageId) {
    // Hide all dashboard sections
    document.querySelectorAll(".page-section").forEach(section => {
        section.classList.remove("active");
        section.classList.add("hidden");
    });

    // Reset sidebar navigation
    document.querySelectorAll(".nav-link").forEach(link => {
        link.classList.remove("active");
    });

    // Activate selected page
    const page = document.getElementById(pageId);

    if (page) {
        page.classList.remove("hidden");
        page.classList.add("active");
    } else {
        console.error("Page not found:", pageId);
        return;
    }

    // Activate selected sidebar link
    const activeLink = document.querySelector(
        `.nav-link[data-page="${pageId}"]`
    );

    if (activeLink) {
        activeLink.classList.add("active");
    }

    // Update page heading
    const heading = document.getElementById("pageTitle");

    if (heading && activeLink) {
        heading.textContent = activeLink.textContent.trim();
    }

    // Load page-specific information
    if (pageId === "analytics") {
        loadAnalytics();
    }

    if (pageId === "events") {
        loadEvents();
    }
}

// -------------------------------
// Notifications
// -------------------------------

function notify(message, type = "info") {
    let container = document.getElementById("notificationContainer");

    if (!container) {
        container = document.createElement("div");
        container.id = "notificationContainer";
        container.style.cssText = `
            position:fixed;
            top:20px;
            right:20px;
            z-index:9999;
            display:flex;
            flex-direction:column;
            gap:10px;
        `;
        document.body.appendChild(container);
    }

    const item = document.createElement("div");

    const colors = {
        success: "#15803d",
        error: "#dc2626",
        warning: "#d97706",
        info: "#4f46e5"
    };

    item.textContent = message;

    item.style.cssText = `
        background:${colors[type] || colors.info};
        color:white;
        padding:14px 18px;
        border-radius:9px;
        box-shadow:0 5px 20px rgba(0,0,0,.15);
        font-size:12px;
        max-width:320px;
    `;

    container.appendChild(item);

    setTimeout(() => item.remove(), 4000);
}

// -------------------------------
// API helper
// -------------------------------

async function apiRequest(endpoint, options = {}) {
    const response = await fetch(API + endpoint, {
        headers: {
            "Content-Type": "application/json"
        },
        ...options
    });

    const result = await response.json();

    if (!response.ok) {
        throw new Error(result.error || "Request failed");
    }

    return result;
}

// -------------------------------
// Update dashboard metrics
// -------------------------------

function updateText(id, value) {
    const element = document.getElementById(id);

    if (element) {
        element.textContent = value;
    }
}



function updateMetrics(metrics) {
    currentMetrics = metrics;

    updateText("cpuValue", `${metrics.cpu}%`);
    updateText("ramValue", `${metrics.ram}%`);
    updateText("diskValue", `${metrics.disk}%`);
    updateText("networkValue", `${metrics.network}%`);

    updateText("latencyValue", `${metrics.latency} ms`);
    updateText("errorRateValue", `${metrics.error_rate}%`);
    updateText("requestRateValue", `${metrics.request_rate}`);

    updateText("cpuProgress", `${metrics.cpu}%`);
    updateText("ramProgress", `${metrics.ram}%`);
    updateText("diskProgress", `${metrics.disk}%`);

    const bars = [
        ["cpuBar", metrics.cpu],
        ["ramBar", metrics.ram],
        ["diskBar", metrics.disk],
        ["networkBar", metrics.network]
    ];

    bars.forEach(([id, value]) => {
        const element = document.getElementById(id);

        if (element) {
            element.style.width = `${Math.max(0, Math.min(100, Number(value) || 0))}%`;
        }
    });

    const health = document.getElementById("systemHealth");

    if (health) {
        const highest = Math.max(
            metrics.cpu,
            metrics.ram,
            metrics.disk
        );

        health.textContent =
            highest >= 85 ? "Critical" :
            highest >= 70 ? "Warning" : "Healthy";
    }
}

// -------------------------------
// Load metrics
// -------------------------------
// Load metrics
// -------------------------------

async function loadMetrics() {
    try {
        const result = await apiRequest("/metrics");

        updateMetrics(result.metrics);

        updateResourceChart(result.metrics);

        updateVMTable(result.vms || []);

    } catch (error) {
        console.error("Metrics error:", error);
    }
}
// -------------------------------
// Disaster prevention
// -------------------------------
async function executeAction(action) {
    const recoveryStatus = document.getElementById("recoveryResult");

    try {
        if (recoveryStatus) {
            recoveryStatus.innerHTML = "<p>Recovery operation in progress...</p>";
        }

        const result = await apiRequest("/prevent", {
            method: "POST",
            body: JSON.stringify({ action })
        });

        notify(result.message, "success");

        // Update Recovery Status panel when present
        if (recoveryStatus) {
            const message = document.createElement("p");
            message.textContent = result.message;
            recoveryStatus.replaceChildren(message);
        }

        await loadEvents();

    } catch (error) {
        notify(error.message, "error");

        if (recoveryStatus) {
            const message = document.createElement("p");
            message.textContent = "Operation failed: " + error.message;
            recoveryStatus.replaceChildren(message);
        }
    }
}
// -------------------------------
// Resource chart
// -------------------------------


function updateResourceChart(metrics) {
    const canvas = document.getElementById("resourceChart");

    if (!canvas || typeof Chart === "undefined") return;

    if (!resourceChart) {
        resourceChart = new Chart(canvas, {
            type: "line",

            data: {
                labels: [],
                datasets: [
                    {
                        label: "CPU Usage",
                        data: [],
                        borderColor: "#00e5ff",
                        backgroundColor: "rgba(0, 229, 255, 0.10)",
                        borderWidth: 3,
                        pointRadius: 3,
                        pointHoverRadius: 7,
                        pointBackgroundColor: "#00e5ff",
                        tension: 0.4,
                        fill: true
                    },
                    {
                        label: "RAM Usage",
                        data: [],
                        borderColor: "#a78bfa",
                        backgroundColor: "rgba(167, 139, 250, 0.08)",
                        borderWidth: 3,
                        pointRadius: 3,
                        pointHoverRadius: 7,
                        pointBackgroundColor: "#a78bfa",
                        tension: 0.4,
                        fill: true
                    },
                    {
                        label: "Disk Usage",
                        data: [],
                        borderColor: "#34d399",
                        backgroundColor: "rgba(52, 211, 153, 0.06)",
                        borderWidth: 3,
                        pointRadius: 3,
                        pointHoverRadius: 7,
                        pointBackgroundColor: "#34d399",
                        tension: 0.4,
                        fill: true
                    }
                ]
            },

            options: {
                responsive: true,
                maintainAspectRatio: false,

                animation: {
                    duration: 900,
                    easing: "easeOutQuart"
                },

                interaction: {
                    intersect: false,
                    mode: "index"
                },

                plugins: {
                    legend: {
                        position: "bottom",
                        labels: {
                            color: "#cbd5e1",
                            usePointStyle: true,
                            padding: 22,
                            font: {
                                size: 11,
                                weight: "600"
                            }
                        }
                    },

                    tooltip: {
                        backgroundColor: "#101a2c",
                        titleColor: "#ffffff",
                        bodyColor: "#cbd5e1",
                        borderColor: "rgba(0, 229, 255, 0.4)",
                        borderWidth: 1,
                        padding: 12,
                        displayColors: true
                    }
                },

                scales: {
                    x: {
                        ticks: {
                            color: "#94a3b8",
                            maxRotation: 0
                        },
                        grid: {
                            color: "rgba(148, 163, 184, 0.08)"
                        }
                    },

                    y: {
                        min: 0,
                        max: 100,
                        ticks: {
                            color: "#94a3b8",
                            callback: value => value + "%"
                        },
                        grid: {
                            color: "rgba(148, 163, 184, 0.10)"
                        }
                    }
                }
            }
        });
    }

    const time = new Date().toLocaleTimeString();

    resourceChart.data.labels.push(time);

    resourceChart.data.datasets[0].data.push(metrics.cpu);
    resourceChart.data.datasets[1].data.push(metrics.ram);
    resourceChart.data.datasets[2].data.push(metrics.disk);

    if (resourceChart.data.labels.length > 15) {
        resourceChart.data.labels.shift();

        resourceChart.data.datasets.forEach(dataset => {
            dataset.data.shift();
        });
    }

    resourceChart.update();
}


// -------------------------------
// VM table
// -------------------------------

function updateVMTable(vms) {
    const table = document.getElementById("vmTable");

    if (!table) return;

    table.innerHTML = "";

    vms.forEach(vm => {
        const row = document.createElement("tr");

        const values = [
            vm.name,
            `${vm.cpu}%`,
            `${vm.ram}%`,
            vm.status
        ];

        values.forEach((value, index) => {
            const cell = document.createElement("td");
            cell.textContent = value;

            if (index === 3) {
                const badge = document.createElement("span");

                badge.className =
                    "health-badge " +
                    (vm.status === "Healthy" ? "healthy" :
                     vm.status === "Warning" ? "warning" : "critical");

                badge.textContent = value;
                cell.textContent = "";
                cell.appendChild(badge);
            }

            row.appendChild(cell);
        });

        table.appendChild(row);
    });
}

// -------------------------------
// AI prediction
// -------------------------------

async function runPrediction() {
    try {
        notify("AI is analysing cloud resource behaviour...");

        const result = await apiRequest("/predict", {
            method: "POST",
            body: JSON.stringify({
                metrics: currentMetrics
            })
        });

        updateText("predictionResult", result.risk_level);
        updateText("predictionConfidence", `${result.confidence}%`);
        updateText("predictionReason", result.reason);

        notify(
            `Prediction completed: ${result.risk_level} risk`,
            result.risk_level === "High" ? "warning" : "success"
        );

    } catch (error) {
        notify(error.message, "error");
    }
}

// -------------------------------
// Disaster prevention
// -------------------------------

async function executeAction(action) {
    try {
        const result = await apiRequest("/prevent", {
            method: "POST",
            body: JSON.stringify({ action })
        });

        notify(result.message, "success");

        loadEvents();

    } catch (error) {
        notify(error.message, "error");
    }
}

// -------------------------------
// Failure simulation
// -------------------------------

async function runSimulation(scenario) {
    const resultContainer = document.getElementById("simulationResult");

    // Disable buttons while simulation is running
    const buttons = document.querySelectorAll("[data-scenario]");
    buttons.forEach(button => button.disabled = true);

    try {
        notify("Running cloud failure simulation...", "info");

        if (resultContainer) {
            resultContainer.textContent = "Running simulation. Please wait...";
        }

        const result = await apiRequest("/simulate", {
            method: "POST",
            body: JSON.stringify({ scenario })
        });

        if (!result.success) {
            throw new Error(result.message || "Simulation failed.");
        }

        // Update dashboard metrics and resource chart
        if (result.metrics) {
            updateMetrics(result.metrics);
            updateResourceChart(result.metrics);
        }

        // Display simulation results
        if (resultContainer) {
            resultContainer.innerHTML = "";

            const heading = document.createElement("h3");
            heading.textContent = "Simulation Completed";

            const message = document.createElement("p");
            message.textContent = result.message;

            const scenarioName = document.createElement("p");
            scenarioName.textContent =
                "Scenario: " + scenario.replaceAll("_", " ").toUpperCase();

            resultContainer.appendChild(heading);
            resultContainer.appendChild(message);
            resultContainer.appendChild(scenarioName);

            if (result.metrics) {
                const metricsHeading = document.createElement("h4");
                metricsHeading.textContent = "Simulated Resource Metrics";
                resultContainer.appendChild(metricsHeading);

                const metricsGrid = document.createElement("div");
                metricsGrid.className = "action-grid";

                const metricNames = [
                    ["CPU Usage", "cpu", "%"],
                    ["Memory Usage", "ram", "%"],
                    ["Disk Usage", "disk", "%"],
                    ["Network Usage", "network", "%"],
                    ["Latency", "latency", " ms"],
                    ["Error Rate", "error_rate", "%"],
                    ["Request Rate", "request_rate", ""]
                ];

                metricNames.forEach(([label, key, unit]) => {
                    const card = document.createElement("div");
                    card.className = "panel";

                    const name = document.createElement("p");
                    name.textContent = label;

                    const value = document.createElement("h3");
                    value.textContent =
                        (result.metrics[key] ?? "--") + unit;

                    card.appendChild(name);
                    card.appendChild(value);
                    metricsGrid.appendChild(card);
                });

                resultContainer.appendChild(metricsGrid);
            }

            // Display AI prediction
            if (result.prediction) {
                const predictionHeading = document.createElement("h4");
                predictionHeading.textContent = "AI Failure Prediction";

                const risk = document.createElement("p");
                risk.textContent =
                    "Risk Level: " + result.prediction.risk_level;

                const confidence = document.createElement("p");
                confidence.textContent =
                    "Confidence: " + result.prediction.confidence + "%";

                const reason = document.createElement("p");
                reason.textContent =
                    "Analysis: " + result.prediction.reason;

                resultContainer.appendChild(predictionHeading);
                resultContainer.appendChild(risk);
                resultContainer.appendChild(confidence);
                resultContainer.appendChild(reason);

                updateText("predictionResult", result.prediction.risk_level);
                updateText(
                    "predictionConfidence",
                    result.prediction.confidence + "%"
                );
                updateText("predictionReason", result.prediction.reason);
            }
        }

        // Refresh event history
        await loadEvents();

        notify("Simulation completed successfully!", "success");

    } catch (error) {
        console.error("Simulation error:", error);

        if (resultContainer) {
            resultContainer.textContent =
                "Simulation failed: " + error.message;
        }

        notify(error.message, "error");

    } finally {
        buttons.forEach(button => button.disabled = false);
    }
}


// -------------------------------
// Analytics
// -------------------------------

async function loadAnalytics() {
    try {
        const result = await apiRequest("/analytics");

        const canvas = document.getElementById("analyticsChart");

        if (!canvas || typeof Chart === "undefined") return;

        if (analyticsChart) {
            analyticsChart.destroy();
        }

        analyticsChart = new Chart(canvas, {
            type: "bar",

            data: {
                labels: result.labels,
                datasets: [{
                    label: "Resource Utilization",
                    data: result.values,
                    backgroundColor: "#4f46e5"
                }]
            },

            options: {
                responsive: true,
                maintainAspectRatio: false
            }
        });

    } catch (error) {
        console.error("Analytics error:", error);
    }
}

// -------------------------------
// Event logs
// -------------------------------

async function loadEvents() {
    try {
        const result = await apiRequest("/events");

        const container = document.getElementById("eventList");

        if (!container) return;

        container.innerHTML = "";

        result.events.forEach(event => {
            const item = document.createElement("div");

            item.className = "activity-item";

            const dot = document.createElement("div");
            dot.className = "activity-dot";

            const content = document.createElement("div");

            const description = document.createElement("p");
            description.textContent = event.message;

            const time = document.createElement("small");
            time.textContent = event.timestamp;

            content.appendChild(description);
            content.appendChild(time);

            item.appendChild(dot);
            item.appendChild(content);

            container.appendChild(item);
        });

    } catch (error) {
        console.error("Events error:", error);
    }
}
// -------------------------------
// Button event listeners
// -------------------------------

document.addEventListener("DOMContentLoaded", () => {

    const refreshBtn = document.getElementById("refreshBtn");

    if (refreshBtn) {
        refreshBtn.addEventListener("click", loadMetrics);
    }

    const predictBtn = document.getElementById("predictBtn");

    if (predictBtn) {
        predictBtn.addEventListener("click", runPrediction);
    }

    document.querySelectorAll("[data-action]").forEach(button => {
        button.addEventListener("click", () => {
            executeAction(button.dataset.action);
        });
    });

    document.querySelectorAll("[data-scenario]").forEach(button => {
        button.addEventListener("click", () => {
            runSimulation(button.dataset.scenario);
        });
    });

        loadMetrics();
    loadEvents();
    loadAnalytics();

    refreshTimer = setInterval(loadMetrics, 5000);
});