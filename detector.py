#!/usr/bin/env python3
"""
Private Reward Anomaly Attestor - detection stage.

Pulls Helium IoT gateway_reward records from the Relay API for a given
day, computes a z-score anomaly flag per hotspot based on dc_transfer_amount,
and writes out a witness file for the Compact contract.

The witness file intentionally separates:
  - public fields  (hotspot_key, is_anomaly)   -> safe to reveal on-chain
  - private fields (amount, z_score, mean, stddev) -> stay off-chain,
    only used as private circuit inputs so the contract can prove the
    is_anomaly flag is correct WITHOUT the amount ever being disclosed.
"""
import json
import math
import sys
import urllib.request
import urllib.error

RELAY_BASE = "https://api.relaywireless.com/v1/helium/l2/iot-reward-shares"
Z_THRESHOLD = 2.5  # flag anything beyond 2.5 standard deviations


def fetch_rewards(api_key, date_from, date_to, max_pages=5, per_page=100):
    """Pull one or more pages of real reward-share records from Relay."""
    all_records = []
    for page in range(1, max_pages + 1):
        url = (
            f"{RELAY_BASE}?from={date_from}&to={date_to}"
            f"&page={page}&per_page={per_page}"
        )
        req = urllib.request.Request(
            url,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Accept": "application/json",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                body = json.loads(resp.read().decode())
        except urllib.error.HTTPError as e:
            print(f"HTTP error on page {page}: {e.code}", file=sys.stderr)
            break
        records = body.get("records", [])
        if not records:
            break
        all_records.extend(records)
        total_pages = body.get("meta", {}).get("pagination", {}).get("total_pages", 1)
        if page >= total_pages:
            break
    return all_records


def compute_anomalies(records, z_threshold=Z_THRESHOLD):
    """Z-score anomaly detection over dc_transfer_amount."""
    amounts = []
    parsed = []
    for r in records:
        detail = r.get("reward_detail", {})
        amount = detail.get("dc_transfer_amount")
        hotspot_key = detail.get("hotspot_key")
        if amount is None or hotspot_key is None:
            continue
        amounts.append(amount)
        parsed.append({"hotspot_key": hotspot_key, "amount": amount, "record_id": r.get("id")})

    n = len(amounts)
    if n < 2:
        return []

    mean = sum(amounts) / n
    variance = sum((a - mean) ** 2 for a in amounts) / n
    stddev = math.sqrt(variance) if variance > 0 else 1e-9

    witnesses = []
    for item in parsed:
        z = (item["amount"] - mean) / stddev
        witnesses.append({
            "hotspot_key": item["hotspot_key"],
            "is_anomaly": abs(z) > z_threshold,
            "private": {
                "amount": item["amount"],
                "z_score": round(z, 4),
                "network_mean": round(mean, 2),
                "network_stddev": round(stddev, 2),
            },
        })
    return witnesses


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--live":
        api_key = sys.argv[2]
        date_from = sys.argv[3]
        date_to = sys.argv[4]
        records = fetch_rewards(api_key, date_from, date_to)
        print(f"Pulled {len(records)} live records from Relay API", file=sys.stderr)
    else:
        with open("sample_data.json") as f:
            records = json.load(f)["records"]
        print(f"Loaded {len(records)} sample records (offline test mode)", file=sys.stderr)

    witnesses = compute_anomalies(records)

    with open("witness_output.json", "w") as f:
        json.dump(witnesses, f, indent=2)

    flagged = [w for w in witnesses if w["is_anomaly"]]
    print(f"\nAnalyzed {len(witnesses)} hotspot reward records.")
    print(f"Anomalies detected: {len(flagged)}")
    for w in flagged:
        print(f"  ANOMALY  hotspot={w['hotspot_key'][:12]}...  (amount and z-score kept private)")
    print(f"\nFull witness file (private + public fields) written to witness_output.json")
    print("This file stays local - only 'is_anomaly' + 'hotspot_key' should ever go on-chain.")


if __name__ == "__main__":
    main()
