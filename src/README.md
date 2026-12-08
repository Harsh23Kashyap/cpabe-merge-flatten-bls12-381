# src

`cpabe.py` reimplements the CP-ABE scheme of Bethencourt, Sahai and Waters (IEEE S&P 2007, Section 4.2) on the asymmetric BLS12-381 curve with py_ecc 8.0.0, plus the three decryption strategies of Section 5.1 (naive, flatten, merge) and counters for pairings and exponentiations per group. It is research code for timing, not a secure implementation. Sealed in results/freeze.json; do not edit it without a protocol amendment.
