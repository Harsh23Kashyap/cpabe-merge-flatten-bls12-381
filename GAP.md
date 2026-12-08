# Gap

## Demonstrated

Bethencourt, Sahai and Waters (S&P 2007) give the first ciphertext-policy ABE construction (Section 4.2) and measure the cpabe toolkit on a 3.2 GHz Pentium 4 with a symmetric pairing on a 512-bit supersingular curve (Section 5.3). Figure 3(c) plots decryption time on randomly generated policy trees of up to 100 leaves for three strategies. The text states the ordering: "flatten" runs faster than "naive", and "merge" runs slower than "flatten" in their setting "due to fact that exponentiations are more expensive in G0 than in G1". Section 5.1 explains each strategy by operation counts: naive uses 2 pairings per matched leaf and |M| - 1 exponentiations; flatten uses 2|L| pairings and |L| exponentiations; merge uses 2m pairings, 2m' exponentiations in G0 and |L| - m' in G1. Their unit costs: pairing about 5.5 ms, exponentiation about 6.4 ms in G0 and 0.6 ms in G1. The number of random trees per size and the threshold rule are not stated.

## Reproducible here

A Python reimplementation of Section 4.2 on py_ecc 8.0.0 (BLS12-381, asymmetric) with all three decryption strategies, instrumented to count pairings and exponentiations per group. Counts depend only on the tree and the key, not on hardware, so the Section 5.1 counts and the Figure 3(c) ordering under the paper's own unit costs can be reproduced on seeded trees of 10 to 100 leaves. Real decryptions on small trees check that all three strategies return the encrypted message and that the counters match the arithmetic actually performed. Wall-clock times from the paper cannot be reproduced: different curve, hardware and library.

## Weakness

The merge result is a statement about one cost ratio. Merge trades pairings for exponentiations in the source groups; whether that pays depends on the ratio of pairing cost to source-group exponentiation cost. On the paper's curve a G0 exponentiation (6.4 ms) cost more than a pairing (5.5 ms), so merge lost. On modern asymmetric curves the ratio is different, and the paper's conclusion "merge increases running time" is reported as a property of the technique without that condition. The paper also leaves the attribute repetition rule unstated, and merge only differs from flatten when the used leaves repeat an attribute.

## Prior work

Not searched (quick depth). The closest work met in the reading is the paper's own Section 5.1 analysis, which already states that the tradeoff depends on whether G0 exponentiations are slower than G1 ones; this package tests that stated condition on a curve where it is expected to flip, it does not claim the condition is new.

## Outcomes

- Useful: on BLS12-381 in py_ecc, merge decrypts faster than flatten on trees whose used leaves repeat an attribute, by a paired ratio whose 95% interval excludes 1, and the size of the gain tracks the number of pairings saved.
- Tie: the paired log ratio merge/flatten sits inside the equivalence margin of plus or minus 0.02.
- Failure: merge is slower than flatten on BLS12-381 as on the paper's curve, or the counters disagree with the arithmetic performed (pipeline fault).
