let villages = [];
let riskChart = null;
let sensorChart = null;
let dashboardMap = null;
let fullMap = null;
let dashboardMarkers = [];
let fullMapMarkers = [];

const riskColors = {
    LOW: "#39d6a5",
    MODERATE: "#f2d166",
    HIGH: "#ff9855",
    CRITICAL: "#ff5264"
};


function riskClass(level) {
    return `<span class="risk-pill ${level}">${level}</span>`;
}


function markerColor(level) {
    return riskColors[level] || "#9baec5";
}


function createMap(elementId) {
    const map = L.map(elementId).setView([27.5, 89.0], 6);

    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
        attribution: "&copy; OpenStreetMap contributors"
    }).addTo(map);

    return map;
}


function initializeMaps() {
    dashboardMap = createMap("map");
    fullMap = createMap("fullMap");
}


function updateMarkers(map, markersArray, data) {
    markersArray.forEach(marker => map.removeLayer(marker));
    markersArray.length = 0;

    data.forEach(v => {
        const color = markerColor(v.risk_level);

        const marker = L.circleMarker(
            [v.latitude, v.longitude],
            {
                radius: 9,
                color: color,
                fillColor: color,
                fillOpacity: 0.85,
                weight: 2
            }
        ).addTo(map);

        marker.bindPopup(`
            <strong>${v.name}</strong><br>
            Flood risk: ${v.risk_level}<br>
            Score: ${v.risk_score}/100<br>
            Rainfall: ${v.rainfall} mm<br>
            Soil moisture: ${v.soil_moisture}%<br>
            Water level: ${v.water_level} m<br>
            Landslide risk: ${v.landslide_level}
        `);

        markersArray.push(marker);
    });
}


function updateTable(data) {
    const table = document.getElementById("villageTable");

    table.innerHTML = data.map(v => `
        <tr>
            <td>${v.name}</td>
            <td>${v.rainfall} mm</td>
            <td>${v.soil_moisture}%</td>
            <td>${v.water_level} m</td>
            <td>${riskClass(v.risk_level)}</td>
            <td>${riskClass(v.landslide_level)}</td>
            <td>${v.risk_score}</td>
        </tr>
    `).join("");
}


function updateSensorTable(data) {
    const table = document.getElementById("sensorTable");

    table.innerHTML = data.map(v => `
        <tr>
            <td>${v.name}</td>
            <td>${v.rainfall}</td>
            <td>${v.soil_moisture}</td>
            <td>${v.water_level}</td>
            <td>${v.slope}</td>
            <td>${riskClass(v.risk_level)}</td>
        </tr>
    `).join("");
}


function updateRiskChart(stats) {
    const canvas = document.getElementById("riskChart");

    if (riskChart) {
        riskChart.destroy();
    }

    riskChart = new Chart(canvas, {
        type: "doughnut",
        data: {
            labels: ["Low", "Moderate", "High", "Critical"],
            datasets: [{
                data: [
                    stats.low,
                    stats.moderate,
                    stats.high,
                    stats.critical
                ],
                backgroundColor: [
                    riskColors.LOW,
                    riskColors.MODERATE,
                    riskColors.HIGH,
                    riskColors.CRITICAL
                ],
                borderWidth: 0
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            cutout: "70%",
            plugins: {
                legend: {
                    position: "bottom",
                    labels: {
                        color: "#a6b7cc",
                        padding: 15
                    }
                }
            }
        }
    });
}


function updateSensorChart(data) {
    const canvas = document.getElementById("sensorChart");

    if (sensorChart) {
        sensorChart.destroy();
    }

    sensorChart = new Chart(canvas, {
        type: "bar",
        data: {
            labels: data.map(v => v.name),
            datasets: [
                {
                    label: "Rainfall (mm)",
                    data: data.map(v => v.rainfall),
                    backgroundColor: "#38bdf8"
                },
                {
                    label: "Soil Moisture (%)",
                    data: data.map(v => v.soil_moisture),
                    backgroundColor: "#39d6a5"
                }
            ]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    labels: {
                        color: "#a6b7cc"
                    }
                }
            },
            scales: {
                x: {
                    ticks: {
                        color: "#a6b7cc"
                    },
                    grid: {
                        color: "#233148"
                    }
                },
                y: {
                    ticks: {
                        color: "#a6b7cc"
                    },
                    grid: {
                        color: "#233148"
                    }
                }
            }
        }
    });
}


async function loadDashboard() {
    try {
        const response = await fetch("/api/dashboard");

        if (!response.ok) {
            throw new Error("Dashboard API failed");
        }

        const stats = await response.json();
        villages = stats.villages;

        document.getElementById("totalVillages").textContent =
            stats.total_villages;

        document.getElementById("criticalCount").textContent =
            stats.critical;

        document.getElementById("highCount").textContent =
            stats.high;

        document.getElementById("moderateCount").textContent =
            stats.moderate;

        document.getElementById("lowCount").textContent =
            stats.low;

        document.getElementById("averageScore").textContent =
            `${stats.average_score} / 100`;

        updateTable(villages);
        updateSensorTable(villages);
        updateRiskChart(stats);
        updateSensorChart(villages);

        updateMarkers(dashboardMap, dashboardMarkers, villages);
        updateMarkers(fullMap, fullMapMarkers, villages);

    } catch (error) {
        console.error(error);
        alert("Could not load dashboard. Check backend server.");
    }
}


async function simulateSensors() {
    const button = document.getElementById("simulateBtn");

    button.disabled = true;
    button.textContent = "Updating sensors...";

    try {
        const response = await fetch("/api/simulate", {
            method: "POST"
        });

        if (!response.ok) {
            throw new Error("Simulation failed");
        }

        const result = await response.json();

        await loadDashboard();
        await loadAlerts();
        await loadHistory();

        alert(result.message);

    } catch (error) {
        console.error(error);
        alert("Sensor update failed.");
    }

    button.disabled = false;
    button.textContent = "⟳ Simulate Sensor Update";
}


async function loadAlerts() {
    try {
        const response = await fetch("/api/alerts");
        const data = await response.json();

        const container = document.getElementById("alertContainer");

        if (data.length === 0) {
            container.innerHTML = `
                <div class="panel">
                    No alerts recorded yet. Click
                    "Simulate Sensor Update" to generate sensor data.
                </div>
            `;
            return;
        }

        container.innerHTML = data.map(a => `
            <div class="alert-card ${a.level}">
                <h3>${a.level} ALERT — ${a.name}</h3>
                <p>${a.message}</p>
                <strong>Recommended action:</strong>
                <p>${a.action}</p>
                <small>${a.timestamp}</small>
            </div>
        `).join("");

    } catch (error) {
        console.error(error);
    }
}


async function loadHistory() {
    try {
        const response = await fetch("/api/history");
        const data = await response.json();

        document.getElementById("historyTable").innerHTML =
            data.map(h => `
                <tr>
                    <td>${h.timestamp}</td>
                    <td>${h.name}</td>
                    <td>${h.risk_score}</td>
                    <td>${riskClass(h.risk_level)}</td>
                    <td>${h.landslide_score}</td>
                    <td>${riskClass(h.landslide_level)}</td>
                </tr>
            `).join("");

    } catch (error) {
        console.error(error);
    }
}


function setupNavigation() {
    const buttons = document.querySelectorAll(".nav-btn");

    buttons.forEach(button => {
        button.addEventListener("click", () => {
            buttons.forEach(b => b.classList.remove("active"));
            button.classList.add("active");

            document.querySelectorAll(".page-section")
                .forEach(section => section.classList.add("hidden"));

            const sectionId = button.dataset.section;

            document.getElementById(sectionId)
                .classList.remove("hidden");

            setTimeout(() => {
                if (dashboardMap) dashboardMap.invalidateSize();
                if (fullMap) fullMap.invalidateSize();
            }, 150);

            if (sectionId === "alerts-section") {
                loadAlerts();
            }

            if (sectionId === "history-section") {
                loadHistory();
            }
        });
    });
}


function updateClock() {
    const now = new Date();

    document.getElementById("clock").textContent =
        now.toLocaleTimeString();
}


document.addEventListener("DOMContentLoaded", () => {
    initializeMaps();
    setupNavigation();

    document.getElementById("simulateBtn")
        .addEventListener("click", simulateSensors);

    updateClock();
    setInterval(updateClock, 1000);

    loadDashboard();
    loadAlerts();
    loadHistory();

    // Refresh monitoring data every 30 seconds
    setInterval(loadDashboard, 30000);
});