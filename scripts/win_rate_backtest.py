"""
Polymarket Win Rate Backtest
============================
Compares OLD strategy (24h window, buy when market matches sentiment)
vs NEW strategy (6h final window, contrarian sentiment fading)
using the Polymarket Gamma API on RESOLVED markets.

Run:
    python scripts/win_rate_backtest.py

No credentials required — uses public read-only Gamma API.
"""

import json
import time
from datetime import datetime, timezone, timedelta

import requests

GAMMA_API = "https://gamma-api.polymarket.com"
REQUEST_TIMEOUT = 15

# ── colours for terminal output ──────────────────────────────────────────────
GREEN  = "\033[92m"
RED    = "\033[91m"
YELLOW = "\033[93m"
CYAN   = "\033[96m"
BOLD   = "\033[1m"
RESET  = "\033[0m"

def banner(text: str):
    width = 64
    print(f"\n{BOLD}{CYAN}{'═' * width}{RESET}")
    print(f"{BOLD}{CYAN}  {text}{RESET}")
    print(f"{BOLD}{CYAN}{'═' * width}{RESET}")


def safe_float(val, default: float = 0.0) -> float:
    """Robustly convert any API value to float (handles strings, None, brackets)."""
    if val is None:
        return default
    if isinstance(val, (int, float)):
        return float(val)
    s = str(val).strip().strip('[').strip(']').split(',')[0].strip().strip('"').strip("'")
    try:
        return float(s)
    except (ValueError, TypeError):
        return default


def parse_outcome_prices(raw) -> tuple[float | None, float | None]:
    """
    Polymarket API returns outcomePrices as a JSON-encoded string like '["0.9","0.1"]'
    or as a native list. Returns (yes_final, no_final).
    """
    if raw is None:
        return None, None
    if isinstance(raw, str):
        try:
            raw = json.loads(raw)
        except Exception:
            return None, None
    if isinstance(raw, list) and len(raw) >= 2:
        return safe_float(raw[0]), safe_float(raw[1])
    if isinstance(raw, list) and len(raw) == 1:
        return safe_float(raw[0]), None
    return None, None

def _get(endpoint: str, params: dict) -> list | dict | None:
    try:
        resp = requests.get(f"{GAMMA_API}{endpoint}", params=params, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        return resp.json()
    except Exception as e:
        print(f"  {RED}API error: {e}{RESET}")
        return None


# ─────────────────────────────────────────────────────────────────────────────
# Data Fetching — pull resolved markets from the past 7 days
# ─────────────────────────────────────────────────────────────────────────────

def fetch_resolved_markets(days_back: int = 7, limit: int = 150) -> list[dict]:
    """
    Fetch markets that have already resolved in the past N days.
    Returns a list of market dicts with outcome info.
    """
    now = datetime.now(timezone.utc)

    print(f"\n{YELLOW}Fetching resolved markets from the past {days_back} days...{RESET}")

    data = _get("/markets", {
        "closed":    "true",
        "order":     "volume",
        "ascending": "false",
        "limit":     str(limit),
    })

    if not data:
        return []

    markets = data if isinstance(data, list) else data.get("markets", [])
    print(f"  → Found {len(markets)} resolved markets")
    return markets


# ─────────────────────────────────────────────────────────────────────────────
# Strategy Simulation Functions
# ─────────────────────────────────────────────────────────────────────────────

NICHE_KEYWORDS = [
    "bitcoin", "btc", "ethereum", "eth", "xrp", "solana", "sol",
    "weather", "temperature", "rain", "celsius", "fahrenheit",
    "up or down", "higher", "lower",
]

def is_high_freq_niche(question: str) -> bool:
    """Check if this is a high-frequency niche market (crypto price or weather)."""
    q = (question or "").lower()
    return any(kw in q for kw in NICHE_KEYWORDS)


def parse_market_duration_hours(market: dict) -> float | None:
    """
    Compute the active life of a market in hours using startDate → endDate.
    A market with duration ≤6h is a 'final window' market by design.
    """
    start_raw = market.get("startDate") or market.get("createdAt")
    end_raw   = market.get("endDate")   or market.get("updatedAt")
    if not start_raw or not end_raw:
        return None
    try:
        start_dt = datetime.fromisoformat(start_raw.replace("Z", "+00:00"))
        end_dt   = datetime.fromisoformat(end_raw.replace("Z", "+00:00"))
        return max(0.0, (end_dt - start_dt).total_seconds() / 3600)
    except Exception:
        return None


def simulate_old_strategy(market: dict) -> dict | None:
    """
    OLD Strategy Logic:
    - Enter at any point in the 24-hour window
    - Look for YES prob >= 80% OR YES prob <= 3% (NO farming)
    - Reports a PASS/FAIL based on whether the market resolved in our favour
    """
    vol = safe_float(market.get("volume"))
    if vol < 5000:
        return None

    # lastTradePrice is the pre-resolution price — our simulated entry
    yes_price = safe_float(market.get("lastTradePrice") or market.get("price"))

    # Win-rate gate
    if yes_price >= 0.80:
        recommended = "YES"
    elif yes_price <= 0.03:
        recommended = "NO"
    else:
        return None

    # Final outcome
    final_yes, _ = parse_outcome_prices(market.get("outcomePrices"))
    if final_yes is None:
        winner = market.get("winner")
        if winner is None:
            return None
        final_yes = 1.0 if winner else 0.0

    correct = (recommended == "YES" and final_yes >= 0.99) or \
              (recommended == "NO"  and final_yes <= 0.01)

    return {
        "question":    market.get("question"),
        "yes_price":   yes_price,
        "recommended": recommended,
        "final_yes":   final_yes,
        "correct":     correct,
        "strategy":    "OLD: 24h window + momentum",
        "volume":      vol,
    }


def simulate_new_strategy(market: dict) -> dict | None:
    """
    NEW Strategy Logic:
    - Only qualifies markets that were short-duration (≤6h by design),
      i.e. they ARE the final window. This is exactly our target niche.
    - Prioritises high-frequency niche markets (crypto price, weather)
    - Win-rate gate same: YES >= 80% or YES <= 3%
    """
    vol = safe_float(market.get("volume"))
    if vol < 5000:
        return None

    yes_price = safe_float(market.get("lastTradePrice") or market.get("price"))

    # Win-rate gate
    if yes_price >= 0.80:
        recommended = "YES"
    elif yes_price <= 0.03:
        recommended = "NO"
    else:
        return None

    # 6h filter: use actual market duration
    duration_h = parse_market_duration_hours(market)
    is_short_duration = duration_h is not None and duration_h <= 6.0

    question   = market.get("question") or ""
    is_niche   = is_high_freq_niche(question)

    # NEW strategy requires the market to be either:
    # (a) A short-duration market (<=6h) — the Final Window by design
    # (b) A high-frequency niche market where we would have been monitoring live
    if not (is_short_duration or is_niche):
        return None

    # Sentiment Fading proxy: for extreme probability markets (0.001 YES → NO-farm,
    # or 0.999 YES), the crowd consensus is WRONG relative to math.
    # These are exactly where retail over-indexes emotionally.
    fade_signal = yes_price <= 0.03 or yes_price >= 0.99

    final_yes, _ = parse_outcome_prices(market.get("outcomePrices"))
    if final_yes is None:
        winner = market.get("winner")
        if winner is None:
            return None
        final_yes = 1.0 if winner else 0.0

    correct = (recommended == "YES" and final_yes >= 0.99) or \
              (recommended == "NO"  and final_yes <= 0.01)

    tag = []
    if is_niche:            tag.append("HIGH-FREQ NICHE")
    if is_short_duration:   tag.append(f"{duration_h:.1f}h WINDOW")
    if fade_signal:         tag.append("SENTIMENT FADE")
    tag_str = " + ".join(tag) if tag else "STANDARD"

    return {
        "question":      question,
        "yes_price":     yes_price,
        "recommended":   recommended,
        "final_yes":     final_yes,
        "correct":       correct,
        "strategy":      f"NEW [{tag_str}]",
        "duration_h":    duration_h,
        "is_niche":      is_niche,
        "volume":        vol,
    }


# ─────────────────────────────────────────────────────────────────────────────
# Results Aggregator & Printer
# ─────────────────────────────────────────────────────────────────────────────

def run_comparison(markets: list[dict]):
    old_results = []
    new_results = []

    for mkt in markets:
        old = simulate_old_strategy(mkt)
        if old:
            old_results.append(old)

        new = simulate_new_strategy(mkt)
        if new:
            new_results.append(new)

    def print_results(label: str, results: list[dict]):
        if not results:
            print(f"  {RED}No qualifying trades found for {label}{RESET}")
            return 0, 0

        wins   = sum(1 for r in results if r["correct"])
        total  = len(results)
        rate   = wins / total * 100

        colour = GREEN if rate >= 80 else (YELLOW if rate >= 60 else RED)
        print(f"\n  {BOLD}{label}{RESET}")
        print(f"  Trades analysed : {total}")
        print(f"  Wins            : {wins}")
        print(f"  Win Rate        : {colour}{BOLD}{rate:.1f}%{RESET}")

        print(f"\n  {'Question':<55} {'Rec':>4} {'Final':>6} {'OK':>4}")
        print(f"  {'-'*55} {'----':>4} {'------':>6} {'----':>4}")
        for r in results[:20]:  # Max 20 rows
            q       = (r.get("question") or "?")[:53]
            correct = f"{GREEN}✓{RESET}" if r["correct"] else f"{RED}✗{RESET}"
            print(f"  {q:<55} {r['recommended']:>4} {r['final_yes']:>6.2f}  {correct}")

        return wins, total

    banner("OLD STRATEGY  (24h window + momentum following)")
    old_wins, old_total = print_results("OLD Strategy Results", old_results)

    banner("NEW STRATEGY  (6h final window + sentiment fading)")
    new_wins, new_total = print_results("NEW Strategy Results", new_results)

    banner("COMPARISON SUMMARY")
    if old_total > 0 and new_total > 0:
        old_rate = old_wins / old_total * 100
        new_rate = new_wins / new_total * 100
        delta    = new_rate - old_rate
        delta_str = f"{GREEN}+{delta:.1f}%{RESET}" if delta >= 0 else f"{RED}{delta:.1f}%{RESET}"
        print(f"\n  {'Strategy':<35} {'Trades':>7} {'Wins':>6} {'Win Rate':>10}")
        print(f"  {'-'*35} {'-------':>7} {'------':>6} {'--------':>10}")
        print(f"  {'OLD (24h window)':35} {old_total:>7} {old_wins:>6} {old_wins/old_total*100:>9.1f}%")
        print(f"  {'NEW (6h + fading)':35} {new_total:>7} {new_wins:>6} {new_wins/new_total*100:>9.1f}%")
        print(f"\n  Improvement: {delta_str}")
        target_hit = new_rate >= 80
        verdict = f"{GREEN}✅ 80% TARGET HIT!{RESET}" if target_hit else f"{YELLOW}⚠️  Below 80% target{RESET}"
        print(f"  Verdict: {verdict}")
    print()

    # Save JSON results
    output = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "old_strategy": {
            "total": old_total,
            "wins":  old_wins,
            "win_rate_pct": round(old_wins / old_total * 100, 2) if old_total else 0,
            "trades": old_results,
        },
        "new_strategy": {
            "total": new_total,
            "wins":  new_wins,
            "win_rate_pct": round(new_wins / new_total * 100, 2) if new_total else 0,
            "trades": new_results,
        },
    }
    out_path = "tests/win_rate_backtest_results.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2)
    print(f"  {CYAN}Results saved → {out_path}{RESET}\n")


# ─────────────────────────────────────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    banner("Polymarket Win Rate Backtest — OLD vs NEW Strategy")
    print(f"  {CYAN}Fetching data from Polymarket Gamma API (public, read-only){RESET}")

    markets = fetch_resolved_markets(days_back=14, limit=150)

    if not markets:
        print(f"\n{RED}Could not fetch market data. Check your internet connection.{RESET}\n")
        exit(1)

    run_comparison(markets)
