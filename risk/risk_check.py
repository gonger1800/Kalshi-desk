"""Plain-code risk check + kill switch. Runs before EVERY order. No AI involved."""
import json, math, os, time
HERE = os.path.dirname(os.path.abspath(__file__))
KILL_FILE = os.path.join(HERE, "KILL_SWITCH")

def limits():
    with open(os.path.join(HERE, "limits.json")) as f:
        return json.load(f)

def kalshi_fee(contracts, price):
    """Kalshi taker fee: round up to the cent of 0.07 * C * P * (1-P)."""
    return math.ceil(round(0.07 * contracts * price * (1 - price) * 100, 6)) / 100

def kill_switch_on():
    return os.path.exists(KILL_FILE)

def trip_kill_switch(reason):
    with open(KILL_FILE, "w") as f:
        f.write(f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} {reason}\n")

def check_order(order, state, now=None):
    """order: {client_id, ticker, side, price, contracts, quote_time}
    state: {equity, open_risk, seen_ids}. Returns (ok, reason)."""
    L = limits(); now = time.time() if now is None else now
    if L.get("mode") != "PAPER":
        return False, "mode is not PAPER - real money is blocked"
    if kill_switch_on():
        return False, "kill switch is ON"
    dd = (L["budget_usd"] - state["equity"]) / L["budget_usd"] * 100
    if dd >= L["stop_all_drawdown_pct"]:
        trip_kill_switch(f"drawdown {dd:.1f}%")
        return False, f"down {dd:.1f}% - stop-all triggered"
    if order["client_id"] in state["seen_ids"]:
        return False, "duplicate order id"
    if not (0.01 <= order["price"] <= 0.99) or order["contracts"] < 1 or int(order["contracts"]) != order["contracts"]:
        return False, "bad price or size"
    tz = order.get("quote_time")
    if tz is None or now - tz > L["max_quote_age_seconds"] or tz > now + 5:
        return False, "stale or future-dated price"
    max_loss = L["max_loss_per_trade_usd"] * (0.5 if dd >= L["halve_size_drawdown_pct"] else 1)
    loss = order["contracts"] * order["price"] + kalshi_fee(order["contracts"], order["price"])
    if loss > max_loss + 1e-9:
        return False, f"worst-case loss ${loss:.2f} > limit ${max_loss:.2f}"
    if state["open_risk"] + loss > L["max_open_risk_usd"] + 1e-9:
        return False, f"open risk would be ${state['open_risk']+loss:.2f} > ${L['max_open_risk_usd']:.2f}"
    return True, "ok"
