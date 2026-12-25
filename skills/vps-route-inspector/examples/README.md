# Example walkthrough / 示例

The fixture addresses are RFC 5737 documentation ranges. Routes, AS annotations and timing are synthetic and do **not** describe an actual ISP path or VPS.

From the repository root:
```sh
python3 skills/vps-route-inspector/scripts/inspect_route.py skills/vps-route-inspector/examples/mtr-forward.txt --format mtr --direction forward --destination-reached
```

The JSON contains:
- explicit AS4837 and AS9929 labels;
- at hop 2, `intermediate_loss_not_persistent` (50% reports lost there, but later hops reply with 0% loss);
- destination hop 4, 0% probe loss and average RTT 170.7 ms, **because** the example declares that hop to be the destination;
- no hostnames or IP addresses.

This does not prove return routing or 4K throughput.

```sh
python3 skills/vps-route-inspector/scripts/inspect_route.py skills/vps-route-inspector/examples/traceroute-return.txt --direction return
```

Expected: explicit AS58807; hop 2 missing replies but hop 3 responds; final hop 4 times out. Destination unconfirmed, no destination statistics.

## Capture your own report

Use only systems you own or are authorized to test. Replace TARGET with your own authorized endpoint; these commands send diagnostic probes. The analysis command itself is offline.

- Linux/macOS with MTR installed: `mtr -r -w -b -z -c 20 TARGET > report.txt`. AS lookup support depends on your MTR build; if unavailable, omit -z and the analysis will honestly report unknown ASN.
- macOS/Linux traceroute: `traceroute -n TARGET > report.txt`.
- Windows Command Prompt: `tracert -d TARGET > report.txt` (save as UTF-8 if needed; use `py -3` instead of `python3` for the analyzer).
- Pipe a report: `python3 skills/vps-route-inspector/scripts/inspect_route.py - --direction unknown`.

For an inverse route, capture on the remote endpoint toward the local network or a representative authorized test endpoint. Do not assume that a trace collected on the phone can show the server's path back. Some hops filter ICMP and still forward traffic. A timeout at the destination is not proof that every TCP/UDP service is unavailable.

Supported input: common Linux/macOS traceroute and Windows tracert outputs with ms values, and standard MTR report rows with loss/sent/last/avg/best/worst/stdev. Wrapped or nonstandard MTR layouts, screenshots, binary captures, and JSON from other tools are not supported in v0.1.0. Unknown rows are skipped; inspect the original if the hop count differs. No live ASN lookup is performed. The current parser was tested with synthetic fixtures on Linux, not actual Windows/macOS devices.
