"""Snapshot real Kalshi weather (daily high) markets. Public data, no keys needed."""
import json, os, time, urllib.request
API = "https://api.elections.kalshi.com/trade-api/v2/markets"
SERIES = ["KXHIGHNY", "KXHIGHCHI", "KXHIGHMIA", "KXHIGHAUS", "KXHIGHLAX", "KXHIGHDEN", "KXHIGHPHIL"]
OUT = os.path.join(os.path.dirname(__file__), "..", "data", "raw")

def fetch(series, timeout=15):
    url = f"{API}?series_ticker={series}&status=open&limit=200"
    with urllib.request.urlopen(url, timeout=timeout) as r:
        return json.load(r)["markets"]

def main():
    os.makedirs(OUT, exist_ok=True)
    ts = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    rows, errors = [], []
    for s in SERIES:
        try:
            for m in fetch(s):
                rows.append({"fetched_at_utc": ts, "source": API, "series": s, "ticker": m["ticker"],
                    "title": m.get("yes_sub_title") or m.get("subtitle"), "close_time": m.get("close_time"),
                    "yes_bid": m.get("yes_bid_dollars"), "yes_ask": m.get("yes_ask_dollars"),
                    "volume": m.get("volume_fp") or m.get("volume"), "open_interest": m.get("open_interest_fp")})
        except Exception as e:
            errors.append(f"{s}: {e}")
    with open(os.path.join(OUT, f"weather_{ts.replace(':','')}.jsonl"), "w") as f:
        for r in rows: f.write(json.dumps(r) + "\n")
    with open(os.path.join(OUT, "latest.json"), "w") as f:
        json.dump({"fetched_at_utc": ts, "rows": rows, "errors": errors}, f)
    print(f"{ts}: {len(rows)} markets, {len(errors)} errors")

if __name__ == "__main__": main()
