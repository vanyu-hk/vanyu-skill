import importlib.util
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "inspect_route.py"
spec = importlib.util.spec_from_file_location("inspect_route", SCRIPT)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

class Tests(unittest.TestCase):
    def analyze(self, text, fmt="auto", direction="unknown", reached=False):
        return mod.analyze(text, fmt, direction, reached)

    def test_mtr_fixture(self):
        report = (ROOT / "examples/mtr-forward.txt").read_text()
        result = self.analyze(report, direction="forward", reached=True)
        self.assertEqual(result["format"], "mtr")
        self.assertEqual([x["asn"] for x in result["observed_asns"]], [4837, 9929, 64500])
        self.assertEqual(result["destination_stats"]["avg_rtt_ms"], 170.7)
        self.assertIn({"hop":2,"code":"intermediate_loss_not_persistent"}, result["findings"])
        self.assertNotIn("192.0.2.", json.dumps(result))
        self.assertNotIn("203.0.113.", json.dumps(result))

    def test_return_unconfirmed(self):
        report = (ROOT / "examples/traceroute-return.txt").read_text()
        result = self.analyze(report, direction="return")
        self.assertFalse(result["destination_confirmed"])
        self.assertIsNone(result["destination_stats"])
        self.assertIn({"hop":2,"code":"no_reply_but_later_reply"}, result["findings"])
        self.assertEqual(result["observed_asns"][0]["asn"], 58807)
        self.assertFalse(self.analyze(report, reached=True)["destination_confirmed"])

    def test_windows_tracert(self):
        result = self.analyze("  1    <1 ms    1 ms    2 ms  192.0.2.1\n  2     *        *        *     Request timed out.\n  3   22 ms  24 ms  21 ms  203.0.113.9", reached=True)
        self.assertTrue(result["hops"][0]["rtt_samples"][0]["less_than"])
        self.assertTrue(result["destination_confirmed"])
        self.assertEqual(result["observed_asns"], [])

    def test_no_asn_guess(self):
        result = self.analyze("1   4837.example.net (192.0.2.1) 10 ms")
        self.assertEqual(result["observed_asns"], [])
        self.assertFalse(result["destination_confirmed"])

    def test_cn2_tier_boundary(self):
        record = self.analyze("1 AS4809 192.0.2.1 12 ms")
        self.assertIn("GIA not established", record["observed_asns"][0]["label"])

    def test_mtr_full_loss_no_rtt(self):
        result = self.analyze("1.|-- AS4837 192.0.2.1 100.0% 20 0.0 0.0 0.0 0.0 0.0", reached=True)
        self.assertFalse(result["hops"][0]["responded"])
        self.assertIsNone(result["hops"][0]["avg_rtt_ms"])
        self.assertIsNone(result["destination_stats"])

    def test_invalid_report_cli(self):
        result = subprocess.run([sys.executable,str(SCRIPT),"-"],input="not a trace",text=True,capture_output=True)
        self.assertEqual(result.returncode,2)
        self.assertIn("No supported hop rows",result.stderr)

    def test_cli_stdin(self):
        result = subprocess.run([sys.executable,str(SCRIPT),"-","--direction","return"],input="1 AS9929 192.0.2.1 20 ms",text=True,capture_output=True,check=True)
        self.assertEqual(json.loads(result.stdout)["direction"],"return")
        self.assertNotIn("192.0.2.1", result.stdout)

    def test_duplicate_hops_destination_unverified(self):
        result = self.analyze("1 AS4837 192.0.2.1 20 ms\n1 AS9929 192.0.2.2 35 ms", reached=True)
        self.assertFalse(result["destination_confirmed"])

if __name__ == "__main__":
    unittest.main()
