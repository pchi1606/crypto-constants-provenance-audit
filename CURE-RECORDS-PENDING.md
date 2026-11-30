# Cure records pending merge (Stage 1, full leg v5)
The S0 cure campaigns (CODE-RELAY HOLD lifted 2026-11-24) write their outputs to
~/workspace/cic-fresh-cycle-2026-11-23/s0-work/ as checkpointed working files.
At filing preparation, the landed outputs merge into this package under
records/cycle-2026-11-23/ (paths preserved), and MANIFEST-SHA256.txt is
regenerated:
- dualcheck-b.jsonl        -> records/cycle-2026-11-23/dualcheck-b.jsonl        (S0 (b))
- recount-c-shard{0,1,2}.jsonl -> records/cycle-2026-11-23/recount-c-shard{0,1,2}.jsonl (S0 (c), CF-02 per-candidate record)
- brainpool-d-{384,512}.jsonl  -> records/cycle-2026-11-23/brainpool-d-{384,512}.jsonl  (S0 (d))
- rootfamily-prefix.jsonl      -> records/cycle-2026-11-23/rootfamily-prefix.jsonl      (S0 (e), completes rootfamily-e-prefix-partial.json)
- rootfamily-tenrun.jsonl      -> records/cycle-2026-11-23/rootfamily-tenrun.jsonl      (S0 (e)-extension)
Any residue that stops at its priced cap is recorded in the leg record with its
landed row count; the deposit then carries exactly the landed record, and the
manuscript's claims stand as narrowed in the v4 leg for whatever did not land.
