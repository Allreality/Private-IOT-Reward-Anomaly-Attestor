# Private IoT Reward Anomaly Attestor

Built for the MLH Midnight Hackathon, July 17-19 2026.
...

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
- [x] Compact contract compiled and deployed to Midnight Preprod
- [x] End-to-end proof: witness -> circuit -> on-chain attestation

### Demo artifact (confirmed on Midnight Preprod)

- **Contract address:** `0d512f2ef6363c9ea3da810a116cb8d4d265ddb7277642f05db5177df78608e8`
- **Transaction hash:** `3099e9a7050263723dee808a94eae269fc715d1c3f29436b5c9fe66fdf9077b0`
- **Block height:** `1,716,663`
- **Hotspot attested:** `13s6Nsv26ytaozHzbuQQJrpBeprb5hkiKBavzaiEtVLTcG5FpGJ` (real Helium hotspot flagged from the July 16 2026 reward pull, `dc_transfer_amount: 123596909`)
- **Disclosed hash (SHA-256 of hotspot key):** `5ac50b6259c3ef800dbd9b08a16e33b27f5701304e67dc5f5078e9fe32317e5a`

Verified independently by decoding the live contract ledger state with the compiled contract's own `ledger()` function against the Preprod indexer: `anomalyFlags.size() == 1`, `anomalyFlags.member(hash) == true`, `anomalyFlags.lookup(hash) == true`. The private inputs (exact reward amount, network mean/stddev, z-score threshold) never appear on-chain — only the boolean flag keyed by the hotspot hash.
