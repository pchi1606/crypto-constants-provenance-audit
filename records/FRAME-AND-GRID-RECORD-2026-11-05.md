# Frame and grid record — dual-check frame; B-163 grid compute (2026-11-05)

Deposit-side record answering round-18 referee item D9 (deposit the
dual-check frame size and the B-163 compute log). It records what the
deposit holds for each item, and states plainly the two absences that
bound both. Nothing in this record changes any reported result.

## The round-one dual-check frame (Result IV; Supplement, Dual-Check Design)

- Definition: the frame is the set of candidates `ellcard` classified
  non-viable that carry a numeric archived order — a filter (non-viable,
  with a numeric archived order) over the enumeration's merged
  per-candidate rows.
- Allocation of the 312 round-one draws, in Supplement Table S1's run
  order: 12, 66, 18, 25, 12, 57, 50, 21, 22, 29 — proportional to each
  run's frame count with a 12-per-run minimum.
- What the deposit holds: the design (Supplement, Dual-Check Design),
  this record, and the sampled candidates' re-derivation files under
  `data/`.
- What it does not hold: the enumeration's merged per-candidate rows
  that the frame filters (Data and Code Availability states this
  absence). The frame's exact total size is therefore not recorded in
  the deposited record and cannot be republished from the deposit.

## The B-163 grid's compute (Result IV; Scope and Limits; Supplement S5)

- The grid ran under the frozen protocol §7's separate 80 CPU-hour cap;
  completion under the cap is reported in Scope and Limits, and the
  caps are marked as-planned in `records/PREREGISTRATION-RECONCILIATION.md`
  ("Compute caps (≈86 of 100 CPU-hours; B-163 grid under separate
  80-hour cap) — as-planned").
- No execution log of the grid's hours exists in the record: cap
  compliance is reported, not independently recorded (Supplement,
  Section S5, states the same). There is no log to deposit; this record
  is the deposit-side pointer for the item.
