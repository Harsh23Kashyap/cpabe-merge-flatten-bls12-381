# Data and licenses

- Data: every input is generated locally from fixed seeds (scripts/, seeds listed in PROTOCOL.md). No external dataset is used.
- Results in results/ are our own runs, released under the MIT license with the code.
- Paper: Bethencourt, Sahai, Waters, "Ciphertext-Policy Attribute-Based Encryption", IEEE S&P 2007. Cited only; the PDF is kept private and not redistributed.
- py_ecc 8.0.0 (MIT), installed from PyPI via uv.lock; pytest 8.3.4 (MIT).
- Website build tools: Vite (MIT), TypeScript (Apache-2.0), installed from package-lock.json; not shipped as source.
- Our code (src/, scripts/, tests/, validate/, website/src, website/build, website/tools): MIT, see LICENSE.
