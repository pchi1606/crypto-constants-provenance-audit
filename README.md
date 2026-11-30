# Frozen protocol and recomputation records

Author: Prabhu Rangaraju.

This repository holds the frozen protocol and the recomputation records behind the article "Auditing the Provenance of Standardized Cryptographic Constants," a manuscript in preparation for IEEE Transactions on Dependable and Secure Computing.

What is here:

- records/PREREGISTRATION.md is the protocol document. Its content was frozen on October 17, 2026, in three freezes on that one day: the initial freeze, then two amendment rounds of 18 and 19 items from independent methods review. All three freezes came before any P-256 group order was computed. The file is byte identical to the frozen original. Its sha256 hash is 68bf85e7dbaace637245716d9d1eafe82c2eb3d7e438e055799d31e2bb3355b0.
- records/ holds the remaining protocol records: the reconciliation record, the expansion amendment of November 4, 2026, the Brainpool correction record, the frame and grid record of November 5, 2026, the lattice recovery records of November 14, 2026, and the records of the November 23, 2026 cycle.
- code/ and data/ hold the analysis code, the frozen data files, and the primality certificates.
- verify.py is a one command consistency checker of the frozen records. It compares stored headline fields. It recomputes no curve order.
- MANIFEST-SHA256.txt carries a sha256 hash for every file in this deposit except the manifest itself.
- README-EVIDENCE-MAP.md and CLAIM-TO-TEST-MAP.md map the article's claims to the records and tests that support them.
- CURE-RECORDS-PENDING.md records which cure campaign outputs had not landed when this package was assembled. The claims in the article stand narrowed to what the records in this deposit support.

History of this deposit. The protocol was first deposited in anonymized form, because the venue it was then prepared for reviews submissions without author names. That venue is no longer the target. On November 29, 2026, the deposit was re-homed here, in the open and under the author's name; its content is unchanged apart from one disclosed line edit in records/PREREGISTRATION-RECONCILIATION.md, the addition of this README, and a regenerated hash manifest. The article's pointers now name this repository.

One bound, stated plainly: no per candidate file for all 31,625 enumerated candidates exists. The deposit holds per run outcomes, the viable candidates' certificates, and spot checks.
