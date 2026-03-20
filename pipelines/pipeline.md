# OpenClaw Automated Pipelines
This file defines the high-level logic for automated workflows.

## Pipeline Definitions

### 1. Weekly IDX Market Sweep
**Objective**: Automate the weekly stock analysis report.
- **Step 1**: Invoke `idx_stock_analysis`.
- **Step 2**: Store result in `memory.md` (Short-Term).
- **Step 3**: Alert user (Jakarta Slang) that the weekly report is ready.

### 2. Polymarket Confidence Play
**Objective**: Automate $1 bets from the $5 pool.
- **Step 1**: Invoke `polymarket_prediction` via cron between 15:00-17:00 and 20:00-00:00 Jakarta time (`0 15-17,20-23 * * *` WIB).
- **Step 2**: If Confidence > 80% AND Total Sent ($1 bids) is < $5.
- **Step 3**: Send a direct message proposing the $1 order to the user, and ONLY execute after explicit approval.

### 2. Recruitment Action Pipeline (Weekly)
**Objective**: Automate the "Find -> Tailor -> Notify" loop.
- **Step 1**: Invoke `job_search`.
  - Input: Weekly cron (Monday 08:00 WIB) / user request.
  - Output: `$job_list`.
- **Step 2**: Tailoring Loop.
  - Logic: For each `$job` in `$job_list` where `match_score > 85`.
  - Action: Draft `tailored_pitch`.
- **Step 3**: Notification.
  - Logic: If `match_score > 90`.
  - Action: Invoke `send_alert` (Telegram/Slack).

### 3. Weekly Performance Meeting
**Objective**: Managerial review of system efficiency and costs.
- **Schedule**: Sunday at 23:00 Jakarta time (`0 23 * * 0` WIB).
- **Step 1**: Soul parses `/tmp/openclaw/logs/session.jsonl` from the past 7 days.
- **Step 2**: Trigger `audit_template.md` on each active agent (Medical, Polymarket, Stock, Jobs).
- **Step 3**: Soul generates a "Management Resume" for **pak** with efficiency scores and proposed optimizations.

