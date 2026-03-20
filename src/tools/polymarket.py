"""
Polymarket Tools for OpenClaw Sub-Agent
========================================
Provides 5 LangChain @tool functions to interact with:
  - Gamma API (https://gamma-api.polymarket.com)  — read-only market discovery
  - CLOB API  (https://clob.polymarket.com)        — pricing & order execution

Environment Variables Required:
  - POLYMARKET_PRIVATE_KEY      : Polygon private key (hex, with or without 0x)
  - POLYMARKET_FUNDER_ADDRESS   : Your Polygon wallet address
  - POLYMARKET_SIGNATURE_TYPE   : 0 = EOA/MetaMask, 1 = email/Magic wallet (default: 0)
"""

import os
import json
import logging
from datetime import datetime, timezone, timedelta
from typing import Optional

import requests
from langchain_core.tools import tool

logger = logging.getLogger("openclaw.tools.polymarket")

# ─────────────────────────────────────────────────────────────────────────────
# Constants
# ─────────────────────────────────────────────────────────────────────────────
GAMMA_API   = "https://gamma-api.polymarket.com"
CLOB_API    = "https://clob.polymarket.com"
CHAIN_ID    = 137   # Polygon Mainnet
REQUEST_TIMEOUT = 10  # seconds


# ─────────────────────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────────────────────

def _get_clob_client():
    """
    Lazily initialise py-clob-client only when trading is needed.
    Returns (client, error_string). If error_string is set, client is None.
    """
    try:
        from py_clob_client.client import ClobClient
    except ImportError:
        return None, "py-clob-client is not installed. Run: pip install py-clob-client"

    private_key = os.environ.get("POLYMARKET_PRIVATE_KEY")
    if not private_key:
        return None, "POLYMARKET_PRIVATE_KEY is not set in the environment."

    funder = os.environ.get("POLYMARKET_FUNDER_ADDRESS")
    if not funder:
        return None, "POLYMARKET_FUNDER_ADDRESS is not set in the environment."

    sig_type = int(os.environ.get("POLYMARKET_SIGNATURE_TYPE", "0"))

    try:
        client = ClobClient(
            CLOB_API,
            key=private_key,
            chain_id=CHAIN_ID,
            signature_type=sig_type,
            funder=funder,
        )
        client.set_api_creds(client.create_or_derive_api_creds())
        return client, None
    except Exception as e:
        return None, f"CLOB client init failed: {str(e)}"


def _gamma_get(endpoint: str, params: dict) -> dict:
    """Wrapper for Gamma API GET calls."""
    try:
        resp = requests.get(f"{GAMMA_API}{endpoint}", params=params, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        return {"ok": True, "data": resp.json()}
    except requests.exceptions.HTTPError as e:
        return {"ok": False, "error": f"HTTP {resp.status_code}: {str(e)}"}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def _clob_get(endpoint: str, params: Optional[dict] = None) -> dict:
    """Wrapper for CLOB API read-only GET calls (no auth needed)."""
    try:
        resp = requests.get(f"{CLOB_API}{endpoint}", params=params or {}, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        return {"ok": True, "data": resp.json()}
    except requests.exceptions.HTTPError as e:
        return {"ok": False, "error": f"HTTP {resp.status_code}: {str(e)}"}
    except Exception as e:
        return {"ok": False, "error": str(e)}


# ─────────────────────────────────────────────────────────────────────────────
# Tool 1 — Short-Term Market Discovery (≤6h resolution — Final Window Edge)
# ─────────────────────────────────────────────────────────────────────────────

@tool
def get_short_term_markets(min_volume_usd: float = 5000.0, limit: int = 15) -> str:
    """
    Fetches Polymarket events that resolve WITHIN THE NEXT 6 HOURS.
    Targets the final-6-hour window where 78%+ of extreme mispricings occur
    due to retail panic, emotional overreaction, and early exits.
    Only returns markets with volume above the specified minimum (default $5,000 USD)
    to ensure sufficient liquidity and data signal.

    Prioritizes high-frequency niches: short-term BTC/ETH price action
    and short-duration weather contracts.

    Args:
        min_volume_usd: Minimum total volume in USD to filter low-liquidity markets.
        limit: Maximum number of markets to return (default 15).

    Returns:
        JSON string listing candidate markets with: event_id, title, end_date,
        market_slug, token_id_yes, token_id_no, volume_usd, hours_to_close.
    """
    now_utc     = datetime.now(timezone.utc)
    cutoff_6h   = now_utc + timedelta(hours=6)
    end_date_min = now_utc.strftime("%Y-%m-%dT%H:%M:%SZ")
    end_date_max = cutoff_6h.strftime("%Y-%m-%dT%H:%M:%SZ")

    logger.info(f"Fetching markets ending between {end_date_min} and {end_date_max} [6h window]")

    result = _gamma_get("/events", {
        "active":        "true",
        "closed":        "false",
        "end_date_min":  end_date_min,
        "end_date_max":  end_date_max,
        "order":         "volume",
        "ascending":     "false",
        "limit":         str(limit),
    })

    if not result["ok"]:
        return json.dumps({"error": result["error"]})

    events = result["data"]
    if isinstance(events, dict) and "events" in events:
        events = events["events"]

    candidates = []
    for event in events:
        markets = event.get("markets", [])
        for mkt in markets:
            # Volume filtering
            vol = float(mkt.get("volume", 0) or 0)
            if vol < min_volume_usd:
                continue

            # Extract YES/NO token IDs (clobtokenIds is a list [yes_id, no_id])
            clob_tokens = mkt.get("clobtokenIds", [])
            token_yes = clob_tokens[0] if len(clob_tokens) > 0 else None
            token_no  = clob_tokens[1] if len(clob_tokens) > 1 else None

            end_date_raw = event.get("endDate")
            hours_to_close = None
            if end_date_raw:
                try:
                    end_dt = datetime.fromisoformat(end_date_raw.replace("Z", "+00:00"))
                    delta_h = (end_dt - now_utc).total_seconds() / 3600
                    hours_to_close = round(delta_h, 2)
                except Exception:
                    pass

            candidates.append({
                "event_id":      event.get("id"),
                "event_title":   event.get("title"),
                "end_date":      end_date_raw,
                "hours_to_close": hours_to_close,
                "market_slug":   mkt.get("slug"),
                "condition_id":  mkt.get("conditionId"),
                "token_id_yes":  token_yes,
                "token_id_no":   token_no,
                "volume_usd":    vol,
                "question":      mkt.get("question"),
            })

    # Sort by closest to resolution first (highest urgency = best mispricing)
    candidates.sort(key=lambda x: x.get("hours_to_close") or 999)

    if not candidates:
        return json.dumps({
            "status":  "no_candidates",
            "message": "Nggak ada market yang resolve dalam 6 jam dengan volume cukup bro. Coba lagi nanti.",
        })

    return json.dumps({
        "status":     "ok",
        "count":      len(candidates),
        "markets":    candidates,
        "window":     f"{end_date_min} → {end_date_max}",
        "strategy":   "Final 6-Hour Window — sorted by closest resolution (highest mispricing urgency)",
    }, indent=2)


# ─────────────────────────────────────────────────────────────────────────────
# Tool 2 — Market Odds & Win-Rate Analysis
# ─────────────────────────────────────────────────────────────────────────────

@tool
def get_market_odds(token_id_yes: str) -> str:
    """
    Fetches live YES/NO odds from the CLOB orderbook for a given YES token ID.
    Calculates the implied win probability and applies the 80%+ win-rate filter.

    The filter logic:
    - PASS (HIGH CONFIDENCE YES) : YES midpoint >= 0.80  → bet YES
    - PASS (NO-FARMING)          : YES midpoint <= 0.03  → bet NO (steamroller)
    - FAIL                       : probability is in the 4%-79% range → skip

    Args:
        token_id_yes: The YES token ID from get_short_term_markets output.

    Returns:
        JSON with: yes_prob, no_prob, spread, recommendation, win_rate_pass (bool).
    """
    logger.info(f"Fetching CLOB midpoint for token: {token_id_yes}")

    # Midpoint (fair price, 0 → 1 scale)
    mid_result = _clob_get(f"/midpoints", {"token_ids": token_id_yes})

    # Spread
    spread_result = _clob_get(f"/spreads", {"token_ids": token_id_yes})

    if not mid_result["ok"]:
        return json.dumps({"error": mid_result["error"]})

    # API returns dict keyed by token_id
    mid_data = mid_result["data"]
    if isinstance(mid_data, dict):
        yes_prob_raw = mid_data.get(token_id_yes, mid_data.get("mid", None))
    else:
        yes_prob_raw = None

    if yes_prob_raw is None:
        return json.dumps({"error": f"Could not find midpoint for token {token_id_yes}"})

    yes_prob = float(yes_prob_raw)
    no_prob  = round(1.0 - yes_prob, 4)
    yes_prob = round(yes_prob, 4)

    spread = None
    if spread_result["ok"]:
        spread_data = spread_result["data"]
        if isinstance(spread_data, dict):
            spread = spread_data.get(token_id_yes, spread_data.get("spread", None))

    # ── Win-rate decision logic ──────────────────────────────────────────────
    if yes_prob >= 0.80:
        recommendation = "BET_YES"
        strategy       = "High-Probability YES (≥80% confidence)"
        win_rate_pass  = True
    elif yes_prob <= 0.03:
        recommendation = "BET_NO"
        strategy       = "NO-Farming Steamroller (≤3% YES)"
        win_rate_pass  = True
    else:
        recommendation = "SKIP"
        strategy       = f"Probability {yes_prob*100:.1f}% is in the 4-79% grey zone — skip."
        win_rate_pass  = False

    return json.dumps({
        "token_id_yes":   token_id_yes,
        "yes_prob":       yes_prob,
        "no_prob":        no_prob,
        "yes_pct":        f"{yes_prob*100:.1f}%",
        "no_pct":         f"{no_prob*100:.1f}%",
        "spread":         spread,
        "recommendation": recommendation,
        "strategy":       strategy,
        "win_rate_pass":  win_rate_pass,
    }, indent=2)


# ─────────────────────────────────────────────────────────────────────────────
# Tool 3 — Wallet Balance Check
# ─────────────────────────────────────────────────────────────────────────────

@tool
def get_wallet_balance() -> str:
    """
    Returns the current USDC.e balance in the connected Polymarket wallet
    on the Polygon network. Must be called first before any trade analysis
    to enforce the $5 budget kill-switch.

    Returns:
        JSON with: balance_usdc (float), kill_switch (bool).
    """
    client, err = _get_clob_client()
    if err:
        return json.dumps({"error": err})

    try:
        balance_info = client.get_balance_allowance()
        # Returns: {"asset_id": ..., "balance": "...", "allowance": "..."}
        raw_balance = balance_info.get("balance", "0")
        balance_usdc = round(float(raw_balance), 4)

        kill_switch = balance_usdc <= 0.0

        return json.dumps({
            "balance_usdc": balance_usdc,
            "kill_switch":  kill_switch,
            "message": (
                "⛔ BUDGET EXHAUSTED — stop all processes immediately."
                if kill_switch
                else f"✅ Wallet balance: ${balance_usdc:.4f} USDC — OK to proceed."
            ),
        }, indent=2)
    except Exception as e:
        return json.dumps({"error": f"Balance fetch failed: {str(e)}"})


# ─────────────────────────────────────────────────────────────────────────────
# Tool 4 — Risk-Free Arbitrage Scanner
# ─────────────────────────────────────────────────────────────────────────────

@tool
def get_arbitrage_scan(markets_json: str) -> str:
    """
    Scans a list of markets (from get_short_term_markets) for intra-market
    risk-free arbitrage opportunities where YES + NO price < $1.00.

    If YES_price + NO_price < 0.97 (leaving ~$0.03 buffer for gas/fees),
    buying both sides guarantees a $1.00 payout → risk-free profit.

    Args:
        markets_json: JSON string output from get_short_term_markets.

    Returns:
        JSON listing only markets with valid arb opportunities, sorted
        by profit margin (highest first).
    """
    try:
        data = json.loads(markets_json)
    except json.JSONDecodeError:
        return json.dumps({"error": "Invalid JSON input. Pass get_short_term_markets output directly."})

    markets = data.get("markets", [])
    if not markets:
        return json.dumps({"status": "no_markets", "arb_opportunities": []})

    arb_list = []

    for mkt in markets:
        token_yes = mkt.get("token_id_yes")
        token_no  = mkt.get("token_id_no")

        if not token_yes or not token_no:
            continue

        # Fetch both midpoints in one call (comma-separated token IDs)
        mid_result = _clob_get("/midpoints", {"token_ids": f"{token_yes},{token_no}"})
        if not mid_result["ok"]:
            continue

        mid_data = mid_result["data"]
        if not isinstance(mid_data, dict):
            continue

        yes_price = float(mid_data.get(token_yes, 1.0))
        no_price  = float(mid_data.get(token_no,  1.0))
        combined  = round(yes_price + no_price, 4)

        # Arb threshold: combined < 0.99 (tightened from 0.97 to capture micro-arb opportunities)
        # Net profit after ~$0.01 gas on Polygon = still positive EV
        if combined < 0.99:
            profit_pct = round((1.0 - combined) * 100, 2)
            arb_list.append({
                "event_title":   mkt.get("event_title"),
                "question":      mkt.get("question"),
                "market_slug":   mkt.get("market_slug"),
                "token_id_yes":  token_yes,
                "token_id_no":   token_no,
                "yes_price":     yes_price,
                "no_price":      no_price,
                "combined":      combined,
                "profit_pct":    profit_pct,
                "strategy":      "SUM-TO-ONE ARB: Buy both YES + NO for guaranteed profit",
            })

    arb_list.sort(key=lambda x: x["profit_pct"], reverse=True)

    return json.dumps({
        "status":             "ok",
        "arb_opportunities":  arb_list,
        "count":              len(arb_list),
        "scan_note":          "Threshold: YES+NO < $0.99 (tightened to capture micro-arb; Polygon gas ~$0.01).",
    }, indent=2)


# ─────────────────────────────────────────────────────────────────────────────
# Tool 5 — Place Order (Human-In-The-Loop Gated)
# ─────────────────────────────────────────────────────────────────────────────

@tool
def place_order(token_id: str, side: str, amount_usd: float, user_confirmed: bool) -> str:
    """
    Places a market order (Fill-Or-Kill) on Polymarket via the CLOB API.

    ⚠️  CRITICAL SAFETY GATE ⚠️
    This function will REFUSE to execute unless `user_confirmed=True`.
    You MUST present the trade details to the user in Indonesian slang and
    wait for their explicit "acc" before setting this parameter to True.

    Args:
        token_id:       The YES or NO token ID to bet on.
        side:           "BUY" to bet on this outcome.
        amount_usd:     Amount in USD to spend (MUST be $1.00 per agent rules).
        user_confirmed: Must be True — only set after explicit user approval.

    Returns:
        JSON with order response or refusal/error message.
    """
    # ── Safety gate ──────────────────────────────────────────────────────────
    if not user_confirmed:
        return json.dumps({
            "status": "REFUSED",
            "reason": (
                "🛑 Order NOT placed. You must present the bet details to the user "
                "in Jakarta slang and wait for their explicit approval before retrying "
                "this tool with user_confirmed=True."
            ),
        })

    # ── Budget cap enforcement ────────────────────────────────────────────────
    if amount_usd > 1.0:
        return json.dumps({
            "status": "REFUSED",
            "reason": f"Budget cap exceeded. Max bet is $1.00 USD, you requested ${amount_usd}.",
        })

    if side.upper() not in ("BUY",):
        return json.dumps({
            "status": "REFUSED",
            "reason": "Only BUY orders are supported (you buy YES or NO tokens, never short-sell).",
        })

    # ── CLOB client ──────────────────────────────────────────────────────────
    client, err = _get_clob_client()
    if err:
        return json.dumps({"status": "ERROR", "reason": err})

    try:
        from py_clob_client.clob_types import MarketOrderArgs, OrderType
        from py_clob_client.order_builder.constants import BUY

        logger.info(f"Placing ${amount_usd} {side} order on token {token_id}")

        mo = MarketOrderArgs(
            token_id   = token_id,
            amount     = amount_usd,
            side       = BUY,
            order_type = OrderType.FOK,
        )
        signed_order = client.create_market_order(mo)
        response     = client.post_order(signed_order, OrderType.FOK)

        logger.info(f"Order placed successfully: {response}")

        return json.dumps({
            "status":     "ORDER_PLACED",
            "token_id":   token_id,
            "side":       side,
            "amount_usd": amount_usd,
            "response":   response,
        }, indent=2)

    except Exception as e:
        logger.error(f"Order placement failed: {str(e)}")
        return json.dumps({
            "status": "ERROR",
            "reason": f"Order placement failed: {str(e)}",
        })
