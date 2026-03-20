# OpenClaw Deployment Guide

This document outlines the steps to deploy the OpenClaw multi-agent system.

## 1. Environment Setup
The agents are defined in Markdown but require a runner (e.g., a Python script using LangChain or a custom OpenAI/GLM SDK bridge).

### Required API Keys
Create a `.env` file based on the **[.env.template](./.env.template)**:
1. **Never Hardcode**: Do not put keys in `SKILL.md` or `manifest.json`.
2. **Use `.env`**: Fill in your actual keys. Ensure `.env` is in your `.gitignore`.
3. **Isolation**: Agents only see `SecretRef` tokens. The runner handles real key injection.

```bash
OPENAI_API_KEY=your_gpt_5_3_key
GLM_API_KEY=your_glm_4_7_key
...
```

### 1.1 Trading Setup
For the Polymarket auto-bet feature:
1. Ensure your wallet has **USDC** on the **Polygon network**.
2. Approve the Polymarket Exchange contract to spend your USDC.
3. Keep your Private Key secure in a `.env` or a secret manager.

## 2. Agent Orchestration
- **Main Entry Point**: `soul.md`. All user queries should first be passed to the model defined in `soul.md` for routing.
- **Sub-Agents**: Located in `agents/`. These should be initialized as specialized tool-calling agents.

## 3. Automation (Weekly Stock Analysis)
The `idx_stock_agent.md` needs to be triggered every Wednesday at 9:00 AM. 

### Linux (Crontab)
Add these entries to your crontab (`crontab -e`):
```bash
# Weekly Stock Analysis - Wed 9 AM
0 9 * * 3 /usr/bin/python3 /opt/openclaw/runner.py --agent idx_stock_agent

# Polymarket Confidence Play - Custom Hours (WIB)
0 15-17,20-23 * * * /usr/bin/python3 /opt/openclaw/runner.py --pipeline polymarket_confidence

# Weekly Agent Audit - Sun 11 PM
0 23 * * 0 /usr/bin/python3 /opt/openclaw/runner.py --pipeline weekly_audit

# Weekly Job Search - Monday at 8 AM
0 8 * * 1 /usr/bin/python3 /opt/openclaw/runner.py --pipeline job_search
```

- Action: Start a program (`python.exe`) with arguments pointing to your runner and the `idx_stock_agent.md` path.

## 7. Monitoring Dashboard (2D Graphics)
To view the animated dashboard on your VPS:
1. **Option A (Recommend)**: Use an SSH tunnel to view it locally:
   `ssh -L 8080:localhost:80 your-vps-ip`
   Then open `dashboard/index.html` in your local browser (if served by Nginx on port 80).
2. **Option B (Static)**: If you don't have a web server, you can just SFTP the `dashboard/` folder to your local machine and open `index.html`. It will work as long as it can reach your logs (requires mapping).

## 4. RAG Initialization
Ensure your Supabase table is indexed for vector search:
- **Table**: `documents`
- **Column**: `embedding` (Type: `vector(1536)`)
- **Search Function**: `match_documents`

## 5. Monitoring & Health
To ensure your system stays healthy, use these pro-level diagnostics:
- **Doctor**: Run `openclaw doctor` to verify your configuration and API connectivity.
- **Monitoring**: See **[MONITORING.md](./MONITORING.md)** for in-chat commands and dashboard setup.
- **Logging**: Detailed JSONL logs are stored in `/tmp/openclaw/logs/`. tail them via `tail -f /tmp/openclaw/logs/session.jsonl`.
- **Dashboard**: Use the `openclaw-dashboard` (if available) to track costs and model usage in real-time.

## 7. VPS Hardening Checklist (Pro-Grade)
Before deploying to your VPS:
1. **Firewall (UFW)**: 
   ```bash
   sudo ufw default deny incoming
   sudo ufw allow 22/tcp # SSH
   sudo ufw enable
   ```
2. **Localhost Only**: Ensure `openclaw.json` has `gateway.host: "127.0.0.1"`.
3. **Secure Access**: Use **Tailscale** or `ssh -L 18789:localhost:18789 your-vps-ip` to access the gateway safely.
4. **Docker Sandbox**: If using Docker for agents:
   ```bash
   docker run --read-only --cap-drop=ALL --user 1000:1000 -v $(pwd)/agents:/agents openclaw-agent
   ```
5. **Non-Root User**: Never run the OpenClaw runner as `root`. Create a dedicated `openclaw` user.
