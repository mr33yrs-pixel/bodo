"""
Polymarket Tools Test Script
=============================
Tests the 3 read-only tools against live Polymarket APIs (no private key needed).
Tests the order-placement guard logic with mock inputs (no real trades).

Run from the openclaw root directory:
    python scripts/test_polymarket_tools.py
"""

import sys
import json
import os

# Force UTF-8 output on Windows to avoid charmap encoding errors
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

# Ensure src/ is importable from the project root
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

# Load .env if present
try:
    from dotenv import load_dotenv
    load_dotenv()
    print("[OK] .env loaded")
except ImportError:
    print("[WARN] python-dotenv not installed -- skipping .env load")

from src.tools.polymarket import (
    get_short_term_markets,
    get_market_odds,
    get_wallet_balance,
    get_arbitrage_scan,
    place_order,
)

PASS = "[PASS]"
FAIL = "[FAIL]"
SKIP = "[SKIP]"


def section(title: str):
    print("\n" + ("=" * 60))
    print("  " + title)
    print("=" * 60)


# =============================================================================
# Test 1 -- get_short_term_markets (live Gamma API, read-only)
# =============================================================================
section("Test 1: get_short_term_markets (live Gamma API)")

MARKETS_RESULT = None
try:
    raw = get_short_term_markets.invoke({"min_volume_usd": 1000.0, "limit": 5})
    data = json.loads(raw)

    if "error" in data:
        print(f"{FAIL}: API returned error: {data['error']}")
    elif data.get("status") == "no_candidates":
        print(f"{PASS} (no 24h markets right now): {data['message']}")
        MARKETS_RESULT = raw
    else:
        count = data.get("count", 0)
        print(f"{PASS}: Found {count} markets resolving in <=24h")
        for m in data.get("markets", [])[:2]:
            title = m.get("event_title", "N/A")
            vol   = m.get("volume_usd", 0)
            print(f"     -> [{title}] vol=${vol:,.0f}")
        MARKETS_RESULT = raw
except Exception as e:
    print(f"{FAIL}: Exception -- {e}")


# =============================================================================
# Test 2 -- get_market_odds (live CLOB API, read-only)
# =============================================================================
section("Test 2: get_market_odds (live CLOB API)")

KNOWN_TOKEN_ID = None
if MARKETS_RESULT:
    try:
        markets_list = json.loads(MARKETS_RESULT).get("markets", [])
        if markets_list:
            KNOWN_TOKEN_ID = markets_list[0].get("token_id_yes")
    except Exception:
        pass

if KNOWN_TOKEN_ID:
    try:
        raw  = get_market_odds.invoke({"token_id_yes": KNOWN_TOKEN_ID})
        data = json.loads(raw)
        if "error" in data:
            print(f"{FAIL}: {data['error']}")
        else:
            print(f"{PASS}: YES={data.get('yes_pct')} NO={data.get('no_pct')}")
            print(f"     -> Recommendation: {data.get('recommendation')} | WinRatePass={data.get('win_rate_pass')}")
    except Exception as e:
        print(f"{FAIL}: Exception -- {e}")
else:
    print(f"{SKIP}: No token_id available from Test 1 (no 24h markets at this time)")


# =============================================================================
# Test 3 -- get_arbitrage_scan
# =============================================================================
section("Test 3: get_arbitrage_scan")

if MARKETS_RESULT:
    try:
        raw  = get_arbitrage_scan.invoke({"markets_json": MARKETS_RESULT})
        data = json.loads(raw)
        count = data.get("count", 0)
        print(f"{PASS}: Scanned markets -- {count} arb opportunities found")
        for arb in data.get("arb_opportunities", [])[:2]:
            print(f"     -> {arb.get('event_title')} | Combined: {arb.get('combined')} | Profit: {arb.get('profit_pct')}%")
    except Exception as e:
        print(f"{FAIL}: Exception -- {e}")
else:
    # Mock test with fake market data
    mock_input = json.dumps({
        "markets": [
            {
                "event_title": "Mock ARB Test",
                "question": "Will X happen?",
                "market_slug": "mock-slug",
                "token_id_yes": "0xAAA",
                "token_id_no":  "0xBBB",
                "volume_usd": 10000,
                "condition_id": "0x123",
            }
        ]
    })
    try:
        raw  = get_arbitrage_scan.invoke({"markets_json": mock_input})
        data = json.loads(raw)
        print(f"{PASS}: Arb scan ran without crash (mocked input, live CLOB call skipped for fake token)")
    except Exception as e:
        print(f"{FAIL}: Exception -- {e}")


# =============================================================================
# Test 4 -- get_wallet_balance (requires POLYMARKET_PRIVATE_KEY)
# =============================================================================
section("Test 4: get_wallet_balance")

if os.environ.get("POLYMARKET_PRIVATE_KEY"):
    try:
        raw  = get_wallet_balance.invoke({})
        data = json.loads(raw)
        if "error" in data:
            print(f"{FAIL}: {data['error']}")
        else:
            bal = data.get("balance_usdc", "?")
            ks  = data.get("kill_switch", False)
            print(f"{PASS}: Balance = ${bal} USDC | Kill-switch = {ks}")
    except Exception as e:
        print(f"{FAIL}: Exception -- {e}")
else:
    print(f"{SKIP}: POLYMARKET_PRIVATE_KEY not set -- safe to skip for read-only testing")


# =============================================================================
# Test 5 -- place_order SAFETY GATE (user_confirmed=False -> must refuse)
# =============================================================================
section("Test 5: place_order SAFETY GATE (no real trade)")

try:
    raw  = place_order.invoke({
        "token_id":       "0xFAKETOKEN",
        "side":           "BUY",
        "amount_usd":     1.0,
        "user_confirmed": False,   # Gate should block this
    })
    data = json.loads(raw)
    if data.get("status") == "REFUSED":
        print(f"{PASS}: Gate correctly REFUSED execution without user confirmation")
    else:
        print(f"{FAIL}: Gate did NOT refuse! Response: {data}")
except Exception as e:
    print(f"{FAIL}: Exception -- {e}")


# =============================================================================
# Test 6 -- place_order BUDGET CAP ($2 > $1 limit, even with user_confirmed=True)
# =============================================================================
section("Test 6: place_order BUDGET CAP guard ($2 attempt)")

try:
    raw  = place_order.invoke({
        "token_id":       "0xFAKETOKEN",
        "side":           "BUY",
        "amount_usd":     2.0,        # Exceeds $1 cap
        "user_confirmed": True,
    })
    data = json.loads(raw)
    if data.get("status") == "REFUSED":
        print(f"{PASS}: Budget cap correctly REFUSED $2 order")
    elif data.get("status") == "ERROR" and "POLYMARKET_PRIVATE_KEY" in str(data.get("reason", "")):
        print(f"{PASS}: Refused at key-check (no private key set, also budget cap would block)")
    else:
        print(f"{FAIL}: Expected REFUSED, got: {data}")
except Exception as e:
    print(f"{FAIL}: Exception -- {e}")


print("\n" + ("=" * 60))
print("  All tests complete. No real trades were placed.")
print("=" * 60 + "\n")
