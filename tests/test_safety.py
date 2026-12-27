import sys, os, time, unittest
ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "risk")); sys.path.insert(0, os.path.join(ROOT, "desk"))
import risk_check as rc
from fill_sim import simulate_buy

def order(**k):
    o = {"client_id": "a1", "ticker": "T", "side": "yes", "price": 0.30, "contracts": 2, "quote_time": time.time()}
    o.update(k); return o
def state(**k):
    s = {"equity": 30.0, "open_risk": 0.0, "seen_ids": set()}; s.update(k); return s

class Safety(unittest.TestCase):
    def setUp(self):
        if rc.kill_switch_on(): os.remove(rc.KILL_FILE)
    tearDown = setUp
    def test_ok(self): self.assertTrue(rc.check_order(order(), state())[0])
    def test_duplicate(self): self.assertFalse(rc.check_order(order(), state(seen_ids={"a1"}))[0])
    def test_stale_price(self): self.assertFalse(rc.check_order(order(quote_time=time.time()-120), state())[0])
    def test_missing_timestamp(self): self.assertFalse(rc.check_order(order(quote_time=None), state())[0])
    def test_timezone_error_future_quote(self):  # e.g. local time stored as UTC -> 6h in the future
        self.assertFalse(rc.check_order(order(quote_time=time.time()+6*3600), state())[0])
    def test_max_loss_per_trade(self): self.assertFalse(rc.check_order(order(price=0.60, contracts=2), state())[0])
    def test_open_risk(self): self.assertFalse(rc.check_order(order(), state(open_risk=2.9))[0])
    def test_halve_after_5pct(self):  # $0.62 ok at full size, blocked at half size
        self.assertTrue(rc.check_order(order(), state(equity=29.0))[0])
        self.assertFalse(rc.check_order(order(), state(equity=28.4))[0])
    def test_stop_all_15pct(self):
        self.assertFalse(rc.check_order(order(), state(equity=25.4))[0])
        self.assertTrue(rc.kill_switch_on())
        self.assertFalse(rc.check_order(order(), state())[0])  # stays off until a human resets
    def test_fee(self): self.assertEqual(rc.kalshi_fee(10, 0.5), 0.18)
    def test_partial_fill(self):
        r = simulate_buy([(0.30, 1), (0.31, 5)], 0.30, 3)
        self.assertEqual((r["filled"], r["cancelled"]), (1, 2))
    def test_no_fill_never_assumed(self):
        self.assertEqual(simulate_buy([(0.40, 10)], 0.30, 3)["filled"], 0)
    def test_timeout_handled(self):
        import collect
        with self.assertRaises(Exception): collect.fetch("KXHIGHNY", timeout=0.000001)

if __name__ == "__main__": unittest.main(verbosity=2)
