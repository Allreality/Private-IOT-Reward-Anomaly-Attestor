# Private-IOT-Reward-Anomaly-Attestor
Proves that a hotspot's daily reward amount is (or is not) a // statistical outlier relative to the network, WITHOUT revealing the // amount, the network mean, or the standard deviation on-chain

# Private IoT Reward Anomaly Attestor

Built for the MLH Midnight Hackathon, July 17-19 2026.

Detects statistical anomalies in Helium IoT network reward distributions
and privately attests to them on Midnight — without revealing the
underlying reward amounts, network mean, or standard deviation on-chain.

## How it works

1. `detector.py` pulls live daily reward-share data for the Helium IoT
   network from the Relay API (`api.relaywireless.com`).
2. It computes a z-score per hotspot against that day's network-wide
   reward distribution, flagging outliers beyond a configurable threshold.
3. Flagged (and unflagged) results are written to a witness file that
   separates public fields (hotspot key, boolean flag) from private
   fields (exact amount, z-score, network mean/stddev).
4. `anomaly_attestor.compact` takes the private fields as ZK witnesses
   and commits only the boolean flag to the Midnight ledger, keyed by a
   hash of the hotspot's public key. The exact reward amount is never
   disclosed on-chain.

## Why this matters

Hotspot operators' exact daily earnings are sensitive — competitors and
scammers use visible reward figures to target profitable locations.
This lets the network (or a researcher, or a fraud-detection process)
prove "this hotspot's rewards were anomalous" for further review,
without exposing anyone's exact numbers publicly.

## Run it

\`\`\`
python3 detector.py                              # offline test mode, uses sample_data.json
python3 detector.py --live YOUR_API_KEY 2026-07-16T00:00:00Z 2026-07-17T00:00:00Z
\`\`\`

## Status

- [x] Detector tested against real Relay API data
- [ ] Compact contract compiled and deployed to Midnight testnet
- [ ] End-to-end proof: witness -> circuit -> on-chain attestation
