# TapCeiling

A fare replay contract for testing single-day transit tariffs. A rider can audit why a transfer was free, why the next ride started another window and why the final charge was smaller than the posted fare.

Stable Studionet (61999) · `0x8F9b46838b7551431e9affa0c10c84050F577145`

## One minute changes the bill

For a 250-unit fare, 600-unit daily ceiling and 60-minute inclusive window, [this notice](example.json) permits route changes on a clock anchored to the last paid boarding.

| Minute | Route | Charge | Explanation |
|---:|---|---:|---|
| 10 | A | 250 | First boarding |
| 70 | B | 0 | Exactly on the boundary |
| 71 | C | 250 | The free transfer did not restart the clock |
| 80 | C | 100 | Same route, only 100 left before the cap |

[Final day record](state-board.json) · [Transaction IDs and votes](network.json)

## Tariff semantics

Call `open_day(name, fare, cap, window, notice)` once. Supply integer minor units and minutes separately. The notice describes two qualitative rules only. Each validator independently extracts FIXED or ROLLING and ANY or CHANGE. A different clock or route predicate fails equivalence. Unknown or unsupported clauses reported by the model prevent opening. The agreed policy stays frozen.

Call `board(name, expected_count, batch)` with a JSON string of 1–16 [minute, route] pairs. Use minutes 0–1439 in strictly increasing order and case-sensitive ASCII alphanumeric route IDs up to 12 characters. CHANGE compares with the previous ride. ROLLING renews on every ride. Each row stores minute, route, charge and new anchor. A stale count, invalid row or boarding after reaching the cap aborts the entire batch. End a batch at the cap. Maximum 64 rides per record.

Only the sender can append under their own name (1–32 ASCII alphanumeric characters). Anyone may read `inspect(owner, name)` as JSON text or an empty string if absent. These are public hypothetical journeys. No passenger identity, time, payment or actual operator notice is authenticated. Model agreement can still misinterpret text. Excludes zones, overnight trips, refunds and concessions.

## Reproduction

Run `python3 test.py` for fixture-based disagreement, rollback and timing tests. On Node 24 run `npm install` then `npm run verify` for read-only RPC checks of source, transaction arguments, consensus and latest finalized state. The example contains ordered SDK calls for a fresh sender. A fresh write needs faucet test GEN for consensus fees even at zero gas price.
