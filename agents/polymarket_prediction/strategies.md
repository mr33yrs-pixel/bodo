# Polymarket Expert Strategies

This document outlines high-win-rate strategies, arbitrage opportunities, and hedging principles to optimize the performance of the Polymarket Agent. Updated with empirical data-backed principles from live trading research (80.95% win rate over 147 trades).

## 1. Core High Win-Rate Strategies

### The Final 6-Hour Window ⏰ *(NEW — Primary Edge)*
*   **Principle**: 78% of maximum mispricings in prediction markets occur in the **final 6 hours** before resolution. This is structural: retail traders panic, overreact to late news, exit positions irrationally, or place emotional bets at the very end.
*   **Action**: The agent **only enters positions** within this window. Patience is the edge. We do not bet early — we wait for the market to create irrational inefficiencies, then exploit them.

### Sentiment Fading (Contrarian) 📉 *(UPDATED — Replaces Momentum Strategy)*
*   **Principle**: "Mention markets" — events going viral on Twitter/Reddit/YouTube — are the *primary target* for contrarian bets. Emotional crowds misprice markets in predictable ways.
*   **Action**: Use `web_search` to detect panic, FOMO, or hype. When crowd sentiment is heavily directional **but the core math disagrees by ≥15%**, bet against the crowd. This is called "Fading the Chaos."
*   **Example**: A crypto liquidation event creates panic on CT ("it's going down 100% for sure"). Market = 82% YES. → Fade the panic, bet YES.
*   **Old strategy (deprecated)**: Following sentiment momentum (i.e., buying when Twitter agrees with the market). This was flawed — it meant buying overpriced, hyped contracts at peak emotional premium. Removed.

### Niche Trading and Specialization
*   **Focus**: Specialize in specific market categories. The agent prioritizes:
    1.  **High-Frequency Crypto Niches**: 15-minute to 1-hour BTC/ETH price action markets — underanalyzed by large players, high turnover.
    2.  **Short-Duration Weather Contracts**: Hourly or daily weather markets (e.g., London temperature, NYC rainfall). Very low retail participation = structural edge.
    3.  **Geopolitical & Regulatory**: Deep knowledge niche with low retail liquidity.

###  High-Probability & Extreme Value
*   **Near-Certain Outcomes**: Grinding small, consistent profits on events with >80% probability.
*   **Systematic NO Farming**: Betting "NO" on extremely unlikely events (<3% probability), utilizing the "steamroller" logic.
*   **Positive Expected Value (EV)**: Placing bets where actual probability is substantially higher than the market's implied odds.

## 2. Advanced Arbitrage Techniques

### Intra-market Arbitrage / Sum-to-One Arbitrage *(TIGHTENED)*
*   **Logic**: Occurs when the combined price of "YES" and "NO" shares for the same event totals less than $1.00.
*   **Threshold (updated)**: We now flag any arb where YES + NO < **$0.99** (previously $0.97). This captures more frequent micro-arb opportunities.
*   **Action**: Simultaneously buying both sides guarantees a $1.00 payout, yielding a risk-free profit equal to the spread.

### Cross-market Arbitrage
*   **Logic**: Exploiting price discrepancies for the *exact same event* across different platforms (e.g., Polymarket vs. Kalshi vs. Manifold).
*   **Risk Warning**: "Leg Risk" – ensure the resolution sources and exact wording of the markets are identical before executing.

### Negative Risk Arbitrage
*   **Logic**: In mutually exclusive markets (like elections with multiple candidates), strategically placing multiple "NO" positions to hedge principal risk due to market mispricing of cumulative probabilities.

## 3. Position Sizing — Simplified Kelly Criterion *(NEW)*
*   **Principle**: The "Learned Kelly Criterion" dynamically adjusts bet size based on confidence and available bankroll. Standard Kelly: `f* = (bp - q) / b` where b = odds, p = win prob, q = loss prob.
*   **Current implementation**: Hard cap at $1 USD per bet (given our $5 pool). As the pool grows, Kelly will be used to scale position sizes proportionally to edge strength.
*   **Rule**: Never risk more than 20% of the active bankroll on a single bet, no matter how strong the edge.

## 4. Hedging & Risk Management

### Strict Capital Allocation Limits
*   **Position Sizing**: Limit individual bet sizes to a maximum of 1-3% of total portfolio capital to prevent the "steamroller effect" (a single catastrophic loss wiping out months of small gains).
*   **Budget Ceiling constraints**: Maintain the $5 hard limit to avoid exposure creep.

### Delta-Neutral Positions
*   Use Polymarket to hedge crypto spot/futures exposure. For example, if holding a long BTC position, buy a prediction market share that pays out if Bitcoin drops below a specific price threshold.

---
**Agent Directive**: Classify each proposed bet by strategy type: "Sentiment Fade", "High-Probability YES", "NO Farming", "Sum-to-One ARB", or "Information Arbitrage". This classification must appear in every bet proposal to the user.
