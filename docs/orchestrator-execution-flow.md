# Orchestrator Execution Flow: Prediction Markets

This document defines the exact execution flow for prediction market activities. This logic resides in the infrastructure/orchestrator layer, separated from the pure analysis skills.

## Approval Protocol
1. The Analysis Agent (`prediction-market-analysis`) will propose a batch of scrutinized bets to the user.
2. The Orchestrator MUST WAIT for explicit user approval (e.g., "iya", "acc", "ok", "go"). 
3. No tools capable of purchasing or placing orders may be invoked before this explicit human-in-the-loop gate is passed.

## Execution Flow (The Execution Layer)
Once the user approves the proposed bets, the Orchestrator assumes control and executes the trades using the integrated API tools:

1. For each approved bet proposition, call `place_order` with the following parameters:
   - `token_id`: The YES or NO token ID identified by the analysis skill.
   - `side`: "BUY"
   - `amount_usd`: **1.00** (strict hard cap per bet to enforce risk logic).
   - `user_confirmed`: **True**

2. Confirm the transaction result back to the user:
   > "Order masuk pak! [$X bet] on [market]. Tinggal nunggu resolusi bro."

## Risk Constraints
- **Budget**: Strictly $1 USD per bet. Max allocated pool: $5 USD.
- **Failures**: If `place_order` returns an execution error, alert the user and do not enter a fast retry loop to prevent duplicate partial fills.
