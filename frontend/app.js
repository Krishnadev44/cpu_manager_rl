let loadChartObj = null;
let tempChartObj = null;
let freqChartObj = null;

const slider = document.getElementById("spikeSlider");
const display = document.getElementById("spikeValue");

slider.oninput = function() {
    display.innerText = this.value;
}

async function injectChaos() {
    const spikeAmount = document.getElementById("spikeSlider").value;
    await runSimulation(spikeAmount);
}

async function runSimulation(spike = 0) {
    const btnId = spike === 0 ? "runBtn" : "chaosBtn";
    const btn = document.getElementById(btnId);
    const originalText = btn.innerText;
    
    btn.innerText = "Simulating...";
    btn.disabled = true;

    try {
        const response = await fetch(`http://127.0.0.1:8000/simulate?steps=50&spike=${spike}`);
        const jsonResponse = await response.json();
        const history = jsonResponse.data;

        const timeSteps = [];
        const loadData = [];
        const temps = [[], [], [], []];
        const freqs = [[], [], [], []];

        for (let i = 0; i < history.length; i++) {
            timeSteps.push(i);
            loadData.push(history[i].load);
            
            for (let c = 0; c < 4; c++) {
                temps[c].push(history[i].temps[c]);
                freqs[c].push(history[i].freqs[c]);
            }
        }

        drawTempChart(timeSteps, temps);
        drawLoadChart(timeSteps, loadData);
        drawFreqChart(timeSteps, freqs);

    } catch (error) {
        alert("Failed to connect to the AI!");
        console.error(error);
    }

    btn.innerText = originalText;
    btn.disabled = false;
}

function drawLoadChart(labels, dataPoints) {
    const ctx = document.getElementById('loadChart').getContext('2d');
    if (loadChartObj != null) loadChartObj.destroy();

    loadChartObj = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: 'System Load (Tasks)',
                data: dataPoints,
                borderColor: '#3b82f6',
                backgroundColor: 'rgba(59, 130, 246, 0.2)',
                borderWidth: 2,
                fill: true,
                tension: 0.1
            }]
        },
        options: { 
            responsive: true, 
            maintainAspectRatio: false,
            scales: { y: { beginAtZero: true, max: 500 } } 
        }
    });
}

function drawTempChart(labels, tempsData) {
    const ctx = document.getElementById('tempChart').getContext('2d');
    if (tempChartObj != null) tempChartObj.destroy();

    tempChartObj = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [
                { label: 'Core 0 (LITTLE)', data: tempsData[0], borderColor: '#22c55e', borderWidth: 2, tension: 0.2 },
                { label: 'Core 1 (LITTLE)', data: tempsData[1], borderColor: '#86efac', borderWidth: 2, tension: 0.2 },
                { label: 'Core 2 (big)', data: tempsData[2], borderColor: '#ef4444', borderWidth: 2, tension: 0.2 },
                { label: 'Core 3 (big)', data: tempsData[3], borderColor: '#991b1b', borderWidth: 2, tension: 0.2 }
            ]
        },
        options: { 
            responsive: true, 
            maintainAspectRatio: false,
            plugins: { title: { display: true, text: 'Core Temperatures (°C)', color: '#fff' } },
            scales: { y: { min: 20, max: 100 } } 
        }
    });
}

function drawFreqChart(labels, freqsData) {
    const ctx = document.getElementById('freqChart').getContext('2d');
    if (freqChartObj != null) freqChartObj.destroy();

    freqChartObj = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [
                { label: 'Core 0 (LITTLE)', data: freqsData[0], borderColor: '#22c55e', borderWidth: 2, stepped: true },
                { label: 'Core 1 (LITTLE)', data: freqsData[1], borderColor: '#86efac', borderWidth: 2, stepped: true },
                { label: 'Core 2 (big)', data: freqsData[2], borderColor: '#ef4444', borderWidth: 2, stepped: true },
                { label: 'Core 3 (big)', data: freqsData[3], borderColor: '#991b1b', borderWidth: 2, stepped: true }
            ]
        },
        options: { 
            responsive: true, 
            maintainAspectRatio: false,
            plugins: { title: { display: true, text: 'Core Frequencies (GHz)', color: '#fff' } },
            scales: { y: { min: 1.0, max: 4.5 } } 
        }
    });
}