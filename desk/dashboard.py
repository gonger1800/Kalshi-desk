"""Builds reports/dashboard.html - the one screen showing everything."""
import json, os, csv, html, sys
R = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(R, "risk")); import risk_check as rc
def load(p, d):
    try:
        with open(os.path.join(R, p)) as f: return json.load(f)
    except Exception: return d
L = rc.limits(); st = load("reports/paper_state.json", {"equity": L["budget_usd"], "open_risk": 0, "positions": [], "fills": []})
lat = load("data/raw/latest.json", {"fetched_at_utc": "never", "rows": [], "errors": []})
trials = []
if os.path.exists(os.path.join(R, "reports/trials.csv")):
    trials = list(csv.DictReader(open(os.path.join(R, "reports/trials.csv"))))
dd = (L["budget_usd"] - st["equity"]) / L["budget_usd"] * 100
kill = rc.kill_switch_on()
e = html.escape
def tbl(head, rows):
    return "<table><tr>" + "".join(f"<th>{e(h)}</th>" for h in head) + "</tr>" + "".join(
        "<tr>" + "".join(f"<td>{e(str(c))}</td>" for c in r) + "</tr>" for r in rows) + "</table>" if rows else "<p class=m>None yet.</p>"
mk = sorted(lat["rows"], key=lambda r: -float(r.get("volume") or 0))[:40]
page = f"""<!doctype html><meta charset=utf-8><meta http-equiv=refresh content=60><title>Kalshi Paper Desk</title>
<style>body{{font-family:system-ui;margin:20px;background:#f6f7f9}}.c{{display:inline-block;background:#fff;padding:12px 18px;margin:6px;border-radius:8px;box-shadow:0 1px 3px #0002}}
.b{{font-size:22px;font-weight:700}}table{{border-collapse:collapse;background:#fff;margin:8px 0}}td,th{{border:1px solid #ddd;padding:4px 8px;font-size:13px}}.m{{color:#777}}
.paper{{background:#ffe08a;padding:8px;border-radius:6px;font-weight:700}}</style>
<div class=paper>PAPER MONEY ONLY - no real trades are possible. Mode: {e(L['mode'])}</div>
<h1>Kalshi Paper Desk</h1>
<div class=c>Paper balance<div class=b>${st['equity']:.2f}</div>of ${L['budget_usd']:.0f}</div>
<div class=c>Drawdown<div class=b>{dd:.1f}%</div>half size at {L['halve_size_drawdown_pct']}%, stop at {L['stop_all_drawdown_pct']}%</div>
<div class=c>Open risk<div class=b>${st['open_risk']:.2f}</div>limit ${L['max_open_risk_usd']:.2f}</div>
<div class=c>Max loss / trade<div class=b>${L['max_loss_per_trade_usd']*(0.5 if dd>=L['halve_size_drawdown_pct'] else 1):.2f}</div></div>
<div class=c>Kill switch<div class=b style="color:{'red' if kill else 'green'}">{'ON - all stopped' if kill else 'off'}</div></div>
<h2>Open paper positions</h2>{tbl(['ticker','side','contracts','avg price','max loss'], [[p['ticker'],p['side'],p['contracts'],p['avg_price'],p['max_loss']] for p in st['positions']])}
<h2>Rule tests (reports/trials.csv)</h2>{tbl(list(trials[0].keys()) if trials else [], [list(t.values()) for t in trials])}
<h2>Live weather prices (real Kalshi data)</h2><p class=m>Source: Kalshi public API. Fetched {e(lat['fetched_at_utc'])} UTC. {len(lat['rows'])} markets. Errors: {e('; '.join(lat['errors']) or 'none')}</p>
{tbl(['ticker','range','yes bid','yes ask','volume','closes (UTC)'], [[r['ticker'],r['title'],r['yes_bid'],r['yes_ask'],r['volume'],r['close_time']] for r in mk])}
"""
os.makedirs(os.path.join(R, "reports"), exist_ok=True)
open(os.path.join(R, "reports/dashboard.html"), "w").write(page); print("dashboard written")
