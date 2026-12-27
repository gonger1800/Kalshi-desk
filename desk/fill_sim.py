"""Simulated fills: take only liquidity actually shown on the book. Unfilled remainder is CANCELLED."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "risk"))
from risk_check import kalshi_fee

def simulate_buy(asks, limit_price, contracts):
    """asks: list of (price, size) ascending. Returns dict with filled, avg_price, fee, cost."""
    filled, cost = 0, 0.0
    for p, s in sorted(asks):
        if p > limit_price + 1e-9 or filled >= contracts: break
        take = min(s, contracts - filled); filled += take; cost += take * p
    if filled == 0:
        return {"filled": 0, "avg_price": None, "fee": 0.0, "cost": 0.0, "cancelled": contracts}
    avg = cost / filled; fee = kalshi_fee(filled, avg)
    return {"filled": filled, "avg_price": round(avg, 4), "fee": fee, "cost": round(cost + fee, 2), "cancelled": contracts - filled}
