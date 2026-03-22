# OpenClaw 

OpenClaw is an open-source, flexible agentic framework designed to host and execute autonomous AI skills (agents). This repository contains the core orchestration engine, infrastructure configurations, and a diverse set of specialized skills tailored for different domains like medical research, stock analysis, job searching, and prediction markets.

## Repository Structure

- **`skills/`**: Contains the core logic for each agent/skill (e.g., how to think, workflow, ranking logic, answer format, safety constraints). 
- **`config/`**: Contains infrastructure configuration, including environment variables, API endpoints, tool wiring, schedules, and runtime permissions.
- **`docs/`**: Documentation for deployment, monitoring, guardrails, and migration.
- **`pipelines/`**: Definitions for automated workflows and data-processing alerts.
- **`dashboard/`**: The frontend interface for interacting with and monitoring the agents.

## Production-Ready vs Experimental

### Production-Ready
- **`skills/medical-rag`**: Medical research RAG skill using scientific sources.
- **`skills/job-search`**: Automated job searching and profiling.
- **`docs/` & `config/`**: Core infrastructure and deployment documents are stable.
- **`dashboard/`**: the primary monitoring interface.

### Experimental
- **`skills/prediction-market-analysis`** (formerly Polymarket Prediction): Arbitrage scanning and auto-betting features are under active testing.
- **`skills/idx-stock-analysis`**: Stock analysis scoring is experimental.
- **`pipelines/`**: Alerting and complex pipelines are currently undergoing refinement.

## How to Install and Use the Skills

### Installation
1. Clone the repository and navigate to the project root.
2. Install the necessary engine dependencies (refer to your Python or specific environment setup).
3. Ensure your `config/` files (`openclaw.json`, `tools.json`, `auth-profiles.json`) are populated with the correct credentials and environment-specific settings.

### Usage
Skills are executed by the OpenClaw orchestration engine. 
- The **`skills/`** directory contains the `.md` templates and `SKILL.md` logic files that dictate *how* an agent performs its task.
- Ensure that the infra logic (cron schedules, runtime permissions, tool configurations) for the skill you want to use is properly set in the `config/` files.
- Launch the engine or specific pipelines via your deployed environment (see `docs/DEPLOY.md`).

---
*Note: Skill configurations are intentionally separated into logic (`skills/`) and infrastructure (`config/`) to ensure environments can be securely managed and changed without altering the underlying agent intelligence.*
