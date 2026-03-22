# OpenClaw Global Guardrails

These guardrails apply to all agents in the OpenClaw system to ensure resource efficiency, cost management, and safety.

## 1. Resource & Cost Control
- **Max Tokens per Request**: 
  - Orchestrator (Soul): 1000 tokens output limit.
  - Sub-Agents (GLM): 2000 tokens output limit.
- **Context Window Management**: 
  - Truncate conversation history to the last 5 messages to save prompt tokens.
  - Summarize long context before sending to the Orchestrator.
- **Iteration Limits**: 
  - HARD LIMIT: 3 loops per task. If an agent calls a tool 3 times and fails, it must stop immediately.

- **Financial Guardrails (Polymarket)**:
  - **Single Bet Limit**: Maximum **$1.00 USD** per transaction.
  - **TOTAL LIFETIME LIMIT**: **$5.00 USD**. 
  - **NO RE-INJECTION**: The agent must abort all `place_order` calls once the accumulated loss (or current wallet balance) indicates the original $5 is gone.
  - **AGENT SHUTDOWN**: If the Polymarket wallet reaches $0, the agent is prohibited from performing ANY activities (searches, analysis, etc.) until the user manually tops up.
  - **Confidence Floor**: No bets allowed below **80% confidence**.

## 2. Operational Safety
- **Recursion Prevention**: An agent cannot call another sub-agent directly. All calls must go back through the Soul Orchestrator.
- **Budget Caps**: Implement a daily spend cap on the GLM and OpenAI API platforms.

## 3. Domain-Specific Safety (Medical)
- **Scientific Source Enforcement**: Any medical answer sourced from the web MUST include a DOI or a direct link to a `.gov`, `.edu`, or official pharmaceutical factory domain.
- **Disclaimers**: Every medical response must include a mandatory disclaimer that the information does not replace professional medical advice.

## 4. Output Formatting
- All tool outputs must be converted to flat text or concise JSON before being passed to the Orchestrator to minimize input density.
- Agents must never output pure conversational filler; only report data or routing instructions.

## 5. Security & Sandboxing
To protect the system from unintended autonomous actions:
- **Sandbox Execution**: Tool calls that interact with the local filesystem or execute code MUST run in a sandboxed environment (`docker` or `systemd-nspawn`).
- **Docker Hardening**: Use `--cap-drop=ALL` and specify a non-root user (`--user 1000:1000`) for all agent containers.
- **Gateway Security**: The OpenClaw Gateway MUST be bound to `localhost` (127.0.0.1) and never exposed publicly. Access must be via SSH Tunnel or VPN (Tailscale).
- **Secret Scrubbing**: Plaintext API keys must NEVER be stored in `SKILL.md` or logs. Use `SecretRef` in `auth-profiles.json`.
- **Environment Isolation**: Agents MUST NOT have permissions to read or write `.env` or system environment variables. They only receive filtered `SecretRef` labels.
- **Write Prevention**: Agents are strictly prohibited from modifying configuration files, including `.env.template`, `auth-profiles.json`, and `manifest.json`.

