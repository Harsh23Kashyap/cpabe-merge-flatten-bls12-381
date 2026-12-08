# Sources

- Paper: J. Bethencourt, A. Sahai, B. Waters, "Ciphertext-Policy Attribute-Based Encryption", IEEE Symposium on Security and Privacy 2007, DOI https://doi.org/10.1109/sp.2007.11. Copy read: https://www.cs.utexas.edu/~bwaters/publications/papers/cp-abe.pdf, 15 pages, sha256 050ad8e01d2743aa7da5f9cf08aab743f29562ddac0dc67bcf15ce1778b42a6f, fetched 2026-12-06. Used for the construction (Section 4.2), the decryption strategies (Section 5.1) and the target result (Figure 3(c), Section 5.3).
- Venue and author metadata: OpenAlex works search, https://api.openalex.org/works?search=Ciphertext-Policy%20Attribute-Based%20Encryption%20Bethencourt, read 2026-12-06. Used to confirm venue, year and author list.
- py_ecc 8.0.0, https://pypi.org/project/py_ecc/8.0.0/, MIT license (https://raw.githubusercontent.com/ethereum/py_ecc/main/LICENSE). Planned pairing library (BLS12-381). No py_ecc source code was read at this stage; only its public functions pairing, multiply and hash_to_G2 were called in a probe.
- charm-crypto-framework 0.62, https://pypi.org/project/charm-crypto-framework/, LGPL-3.0-or-later. Checked and rejected (sdist only, needs PBC and GMP built from source). Not used.
- cpabe toolkit (original C implementation, GPL according to Section 5.2 of the paper). Not downloaded and not used.
- Professor pages for the profile: https://www.cs.utexas.edu/~bwaters/ and https://www.cs.utexas.edu/people/faculty-researchers/brent-waters, read 2026-12-06.
