# OpenClaw Usage & Cost Monitoring Guide

This guide explains how to monitor your AI agent's performance, token usage, and costs on your VPS.

## 1. In-Chat Commands
You can monitor usage directly from your messaging interface (Telegram/Slack):

- **`/status`**: Shows a card with current model info, context usage, and estimated cost.
- **`/usage full`**: Enable a detailed footer on every response showing tokens and dollars spent.
- **`/usage off`**: Disable the usage footer.
- **`/usage cost`**: Get a summary of your total spend from the current session logs.

## 2. Command Line Monitoring
Run these from your VPS terminal:

```bash
# Get overall system status and usage breakdown
openclaw status --usage

# Check which channels (API keys) are consuming most tokens
openclaw channels list

# Tail the real-time JSONL logs
tail -f /tmp/openclaw/logs/session.jsonl
```

## 3. Advanced Dashboards
For a visual overview, consider deploying one of these community tools:

- **Lobster Board**: A free, self-hosted dashboard for real-time task monitoring and system metrics.
- **OpenClaw Agent Dashboard**: (tugcantopaloglu/openclaw-dashboard) monitor sessions, costs, and memory files in a web UI.

## 4. Cost Control (Guardrails)
Your system is configured with a **$5.00 USD alert threshold**. If your usage exceeds this in a single session, the Orchestrator will pause and alert you.

> [!IMPORTANT]
> Always monitor your API provider dashboards (OpenAI/Zhipu/Supabase) to set hard billing limits at the source.
