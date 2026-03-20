# OpenClaw 2D Monitoring Dashboard

This is a lightweight, web-based monitoring interface for your OpenClaw agents. It uses **Chart.js** for data visualization and **Anime.js** for a 2D cartoon mascot that reflects real-time agent activity.

## How to Use

1.  **Open locally**: Simply open `index.html` in any modern web browser.
2.  **View Metrics**: 
    *   **Agent Presence**: See what the agent is doing (Idle, Thinking, Searching, Betting).
    *   **Token Usage**: Track real-time token consumption trends.
    *   **Cost & Confidence**: Monitor your wallet/budget health and model performance.

## Integration Guide

The current dashboard uses simulated data for demonstration. To hook it up to your real OpenClaw system:

1.  **Log File Access**: Ensure your runner (e.g. `soul.md`) is writing metrics to a JSON/JSONL file accessible to the dashboard.
2.  **Fetch API**: Update `app.js` to fetch from your real API endpoint or local log file using `fetch()`.
3.  **Mascot States**: Trigger `setAgentState(state)` from your logs when the agent's status changes.

## Visual States
- **IDLE**: Blue/Cyan UI (Aman pak).
- **THINKING**: Yellow/Orange UI (Lagi Mikir pak).
- **SEARCHING**: Green/Blue UI (Lagi Nyari pak).
- **BETTING**: Red/Pink UI (Gas pak!).
