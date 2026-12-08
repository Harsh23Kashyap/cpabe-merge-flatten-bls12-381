# Paper selection

Speed-first rule (Harsh, 1 Dec): shortlist at most 2 papers and take the first that passes the feasibility gate (CPU-only Apple laptop, free pip or npm tools, public data, primary experiment plus its clean rerun under about 30 minutes, effect visible at reduced scale).

## Candidate 1: Ciphertext-Policy Attribute-Based Encryption

- Venue and year: IEEE Symposium on Security and Privacy (S&P) 2007, DOI https://doi.org/10.1109/sp.2007.11 (venue confirmed through OpenAlex; the PDF itself carries no venue line)
- Authors as printed on the PDF: John Bethencourt (Carnegie Mellon University), Amit Sahai (UCLA), Brent Waters (SRI International). Waters is third of 3 authors; author order is alphabetical. OpenAlex lists the same 3 authors.
- Open-access copy: https://www.cs.utexas.edu/~bwaters/publications/papers/cp-abe.pdf (15 pages, sha256 050ad8e01d2743aa7da5f9cf08aab743f29562ddac0dc67bcf15ce1778b42a6f)
- Original code: the cpabe toolkit in C on the PBC library, which the paper says was released under the GPL (Section 5.2). Not used here: it needs PBC and GMP built from source. The GPL statement is the paper's; I did not read the toolkit's LICENSE file.
- Code used instead: a fresh Python reimplementation of the Section 4.2 construction on py_ecc 8.0.0 (pip wheel, pure Python, MIT license, read at https://raw.githubusercontent.com/ethereum/py_ecc/main/LICENSE). charm-crypto-framework 0.62 (LGPL-3.0) was rejected because PyPI has only an sdist that needs PBC and GMP compiled.
- Data: none needed. The paper's decryption experiment uses randomly generated policy trees and random satisfying keys, which can be regenerated with seeds.
- Feasibility gate:
  - Authorship: pass (Waters is a named author on the official copy).
  - Access: pass (PDF on his official homepage).
  - Artifact: pass with a reimplementation (pip wheel, no compiler).
  - Data: pass (synthetic, seeded).
  - Compute fit: pass. Probe on this laptop: one BLS12-381 pairing in py_ecc took 0.23 s and one G1 scalar multiplication 0.001 s (1 trial each, not a benchmark).
  - Scale: pass. Figure 3(c) compares three decryption strategies (naive, flatten, merge). The paper explains the gap by operation counts (pairings 2|L| and exponentiations |M| - 1 versus |L|), so pairing and exponentiation counts per strategy reproduce the effect without wall-clock timing, on trees of 1 to 100 leaves. Real decryption on small trees checks correctness.
  - Caveat: the paper uses a symmetric (Type I) pairing on a supersingular curve; py_ecc offers only asymmetric BLS12-381. The scheme must be placed in two groups (ciphertext C_y in G1, hashed attributes and key parts D_j in G2, D'_j in G1, C'_y in G2). This changes which group each exponentiation runs in, so the "merge" cost tradeoff will not match the paper's G0 versus G1 timing; operation counts still compare.
- Substance scores: scientific value 26/30 (the first CP-ABE construction, with a measured implementation), centrality 23/25 (ABE is the line of work his directory page names him a founder of), headroom 14/20 (the decryption-strategy tradeoff can be re-measured on a modern curve), scale invariance 13/15 (operation counts do not depend on hardware), application and fit 7/10 (Python crypto on CPU). Total 83/100.

## Candidate 2: Ciphertext-Policy ABE: An Expressive, Efficient, and Provably Secure Realization (Waters, PKC 2011)

- Not assessed. Candidate 1 passed the gate first, so under the speed-first rule no time was spent on authorship, license or feasibility checks for this paper.

## Chosen paper

Chosen paper: Ciphertext-Policy Attribute-Based Encryption (Bethencourt, Sahai, Waters, IEEE S&P 2007). It is the first shortlisted paper and passed every gate item with a pip-only reimplementation and seeded synthetic data. The reproduced result is Figure 3(c), measured as pairing and exponentiation counts per decryption strategy, with real decryptions on small trees as a correctness check.
