// Chart configurations
const ctx = document.getElementById('usageChart').getContext('2d');
const usageChart = new Chart(ctx, {
    type: 'line',
    data: {
        labels: ['1h ago', '45m ago', '30m ago', '15m ago', 'Now'],
        datasets: [{
            label: 'Token Usage',
            data: [1200, 1900, 1500, 2500, 2100],
            borderColor: '#00f2fe',
            backgroundColor: 'rgba(0, 242, 254, 0.1)',
            fill: true,
            tension: 0.4,
            borderWidth: 3,
            pointBackgroundColor: '#00f2fe',
            pointRadius: 5
        }]
    },
    options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
            legend: {
                display: false
            }
        },
        scales: {
            y: {
                beginAtZero: true,
                grid: {
                    color: 'rgba(255, 255, 255, 0.05)'
                },
                ticks: {
                    color: '#94a3b8'
                }
            },
            x: {
                grid: {
                    display: false
                },
                ticks: {
                    color: '#94a3b8'
                }
            }
        }
    }
});

// Simulated Real-time Data Updates removed for Live WebSocket connection
let totalTokens = 0;

function connectWebSocket() {
    // Connect to the new FastAPI backend
    const ws = new WebSocket("ws://127.0.0.1:8080/ws/logs");
    
    ws.onopen = function(event) {
        console.log("Connected to OpenClaw Engine WebSocket");
        setAgentState('SEARCHING');
    };
    
    ws.onmessage = function(event) {
        try {
            const data = JSON.parse(event.data);
            
            // Assume the engine logs token usage in metadata or we extract it
            if (data.token_usage) {
                totalTokens += data.token_usage;
                const cost = (totalTokens * 0.00002).toFixed(4); // Estimate cost
                
                document.getElementById('stat-tokens').innerText = totalTokens.toLocaleString();
                document.getElementById('stat-cost').innerText = `$${cost}`;
                
                // Update Chart
                usageChart.data.datasets[0].data.shift();
                usageChart.data.datasets[0].data.push(data.token_usage);
                usageChart.update();
            }
            
            // If the orchestrator is doing something specific, update status
            if (data.message && data.message.includes("Delegating")) {
                setAgentState("THINKING");
            } else if (data.message && data.message.includes("Synthesis")) {
                setAgentState("IDLE");
            }
            
        } catch(e) {
            console.error("Error parsing WS message:", e);
        }
    };
    
    ws.onclose = function(event) {
        setAgentState('IDLE');
        console.log("WebSocket connection closed. Retrying in 5s...");
        setTimeout(connectWebSocket, 5000);
    };
}

// Init
setAgentState('IDLE');
connectWebSocket();

