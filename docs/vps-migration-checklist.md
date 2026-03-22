# VPS Migration Checklist for Pak

Follow these steps to move OpenClaw from local to your VPS safely, pak.

## 1. Environment Preparation
- [ ] Create a dedicated user: `sudo adduser openclaw`.
- [ ] Clone the repo to `/opt/openclaw`.
- [ ] Copy `.env.template` to `.env` and fill in:
    - [ ] `GLM_API_KEY` (for SLM/Sub-agents).
    - [ ] `OPENAI_API_KEY` (for Soul).
    - [ ] `POLYGON_PRIVATE_KEY` (for Polymarket bets).

## 2. Configuration Check
- [ ] Edit `config_templates/openclaw.json`:
    - [ ] Set `system.mode` to `"production"`.
    - [ ] Ensure `logging.file` points to a writable path (e.g., `/var/log/openclaw/session.jsonl`).

## 3. Automation Setup (Crontab)
- [ ] Run `crontab -e` and paste the schedules from **[DEPLOY.md](./DEPLOY.md)**.
- [ ] Verify UTC vs WIB: Ensure your VPS timezone is set to `Asia/Jakarta` (`sudo timedatectl set-timezone Asia/Jakarta`).

## 4. Monitoring Dashboard
- [ ] Install Nginx: `sudo apt install nginx`.
- [ ] Link the `dashboard` folder to `/var/www/html/monitor`.
- [ ] Use SSH Tunneling to access it: `ssh -L 8888:localhost:80 pak@your-vps-ip`.
- [ ] Open `http://localhost:8888/monitor` on your local PC.

## 5. Security Hardening
- [ ] Enable Firewall: `sudo ufw allow 22/tcp`.
- [ ] Never run as `root`. Use `sudo -u openclaw python3 runner.py`.

Aman pak! OpenClaw siap tempur di VPS.
