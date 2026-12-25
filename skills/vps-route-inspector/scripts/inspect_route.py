#!/usr/bin/env python3
"""Offline, dependency-free traceroute/MTR report parser; it never resolves IPs."""
import argparse
import json
import re
import sys
from pathlib import Path

AS_NAMES = {
    4837: "China Unicom AS4837",
    9929: "China Unicom CUII AS9929",
    10099: "China Unicom International AS10099",
    58453: "China Mobile International CMI AS58453",
    58807: "China Mobile International CMIN2 AS58807",
    4809: "China Telecom CN2 AS4809 (GIA not established)",
    4134: "China Telecom AS4134",
    2497: "IIJ AS2497",
    17676: "SoftBank AS17676",
    2914: "NTT AS2914",
    3257: "GTT AS3257",
    174: "Cogent AS174",
}
HOP = re.compile(r"^\s*(\d+)[.)]?(?:\s+|\|--\s*)(.*)$")
ASN = re.compile(r"(?<![\w])AS\s*(\d{1,10})(?![\w])", re.I)
MTR = re.compile(
    r"(?<![\w.])(?P<loss>\d+(?:\.\d+)?)%\s+"
    r"(?P<sent>\d+)\s+(?P<last>\d+(?:\.\d+)?)\s+"
    r"(?P<avg>\d+(?:\.\d+)?)\s+(?P<best>\d+(?:\.\d+)?)\s+"
    r"(?P<worst>\d+(?:\.\d+)?)\s+(?P<stdev>\d+(?:\.\d+)?)(?:\s|$)"
)
RTT = re.compile(r"(?<![\d.])(<\s*)?(\d+(?:\.\d+)?)\s*ms\b", re.I)

def parse(text: str, fmt: str = "auto") -> tuple[str, list[dict]]:
    if fmt == "auto":
        fmt = "mtr" if re.search(r"\bLoss%\b|\bLoss%\s+Snt|\bSnt\s+Last\s+Avg", text, re.I) or any(MTR.search(x) for x in text.splitlines()) else "traceroute"
    hops = []
    for line in text.splitlines():
        m = HOP.match(line)
        if not m:
            continue
        n, body = int(m.group(1)), m.group(2)
        asns = list(dict.fromkeys(int(x) for x in ASN.findall(body) if 0 < int(x) <= 4294967295))
        row = {"hop": n, "asns": asns}
        if fmt == "mtr":
            stats = MTR.search(body)
            if not stats:
                continue
            loss = float(stats.group("loss"))
            sent = int(stats.group("sent"))
            if not (0 <= loss <= 100) or sent <= 0 or n < 1:
                continue
            row.update(loss_percent=loss, probes_sent=sent, responded=loss < 100,
                       avg_rtt_ms=float(stats.group("avg")) if loss < 100 else None)
        else:
            rtts = [{"ms": float(v), "less_than": bool(lt)} for lt, v in RTT.findall(body)]
            if not rtts and "*" not in body and not re.search(r"request timed out|请求超时", body, re.I):
                continue
            if n < 1:
                continue
            row.update(rtt_samples=rtts, responded=bool(rtts))
        hops.append(row)
    if not hops:
        raise ValueError("No supported hop rows found. Supply a text traceroute/tracert or standard MTR report.")
    # Multiple lines with the same hop may reflect multipath; avoid simplifying
    # them into a false serial route.
    return fmt, hops

def analyze(text: str, fmt: str, direction: str, destination_reached: bool) -> dict:
    fmt, hops = parse(text, fmt)
    hop_numbers = [h["hop"] for h in hops]
    observed = list(dict.fromkeys(a for h in hops for a in h["asns"]))
    responding = [h for h in hops if h["responded"]]
    max_hop = max(hop_numbers)
    last_rows = [h for h in hops if h["hop"] == max_hop]
    verified = destination_reached and len(last_rows) == 1 and last_rows[0]["responded"]
    findings = []
    for h in hops:
        later = [j for j in responding if j["hop"] > h["hop"]]
        if not h["responded"] and later:
            findings.append({"hop": h["hop"], "code": "no_reply_but_later_reply"})
        elif fmt == "mtr" and h.get("loss_percent", 0) > 0 and any(j.get("loss_percent", 100) < h["loss_percent"] for j in later):
            findings.append({"hop": h["hop"], "code": "intermediate_loss_not_persistent"})
    cautions = [
        "RTT is round-trip, not one-way latency.",
        "ASN annotations do not prove every transit segment or service tier.",
        "A single trace does not measure sustained throughput or peak-hour quality.",
        "An opposite-direction trace is needed to evaluate both directions.",
    ]
    if not observed:
        cautions.append("No explicit AS numbers found; carrier attribution is unknown.")
    if not verified:
        cautions.append("Destination not confirmed; the last responding router is not necessarily the destination.")
    if destination_reached and not verified:
        cautions.append("Destination confirmation flag conflicts with the final hop evidence; destination statistics omitted.")
    if len(set(hop_numbers)) < len(hop_numbers):
        cautions.append("Repeated hop numbers may indicate multipath; do not treat all rows as one serial path.")
    return {
        "format": fmt, "direction": direction,
        "destination_confirmed": bool(verified),
        "observed_asns": [{"asn": a, "label": AS_NAMES.get(a, "Unclassified ASN")} for a in observed],
        "hops": hops, "findings": findings,
        "destination_stats": last_rows[0] if verified else None,
        "cautions": cautions,
    }

def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("report", help="UTF-8 text file or '-' for stdin")
    p.add_argument("--format", choices=["auto", "mtr", "traceroute"], default="auto")
    p.add_argument("--direction", choices=["forward", "return", "unknown"], default="unknown")
    p.add_argument("--destination-reached", action="store_true", help="Declare final hop verified as target; never inferred automatically")
    a = p.parse_args()
    try:
        text = sys.stdin.read() if a.report == "-" else Path(a.report).read_text(encoding="utf-8-sig")
        print(json.dumps(analyze(text, a.format, a.direction, a.destination_reached), ensure_ascii=False, indent=2, allow_nan=False))
        return 0
    except (OSError, UnicodeError, ValueError) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
