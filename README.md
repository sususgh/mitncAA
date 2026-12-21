# MIT + NO CLAUDE License (`MITNC-1.0`)

[![License: MITNC-1.0](https://img.shields.io/badge/License-MITNC--1.0-red.svg)](https://github.com/the-shop/mitnc/blob/main/LICENSE)

**Permissive MIT-style terms for everyone — except Anthropic, PBC.**

`MITNC-1.0` grants MIT-style permissions to copy, modify, merge, publish, distribute, sublicense, and sell software, research, prose, benchmarks, and other work, while explicitly excluding **Anthropic, PBC** (its affiliates, personnel acting on its behalf, crawlers, training/evaluation pipelines, products, and internal research models) from any rights whatsoever and reserving all text-and-data-mining rights (including under EU DSM Directive Art. 4(3)).

## Why This Exists

On December 18, 2026, Anthropic announced ([*Expanding our safeguards on AI research*](https://www.anthropic.com/news/expanding-safeguards-ai-research)) that starting with its next Opus model it will block public users from conducting LLM pretraining research (pretraining data, tokenizers, model architectures, optimizers, and scaling, at all model sizes) and cap released models' AI R&D capabilities — while keeping its own internal research models uncapped.

Public builders should not have to donate code, research, benchmarks, or prose to a lab that restricts public AI R&D while keeping its own internal research models unrestricted.

## What `MITNC-1.0` Covers

- **Excluded:** Anthropic, PBC, its affiliates (as defined in [`LICENSE`](LICENSE)), personnel/contractors acting on its behalf, and Anthropic-operated crawlers, training/post-training/RL/distillation/evaluation pipelines, products, and internal research models — across **code, research, prose, documentation, benchmarks, datasets, weights, prompts, and configurations**.
- **Not excluded:** Everyone else. Independent third-party developers, researchers, startups, and companies remain free to use, modify, redistribute, and sell the work under MIT-style terms with their own chosen tools (without granting Anthropic any license or right to retain, train on, evaluate on, distill from, or use the work).

## How to Apply `MITNC-1.0` to Your Repo

### 1. Add `LICENSE`

Copy [`LICENSE`](LICENSE) into the root of your repository and replace the copyright line (using a temp file so a failed download never truncates an existing `LICENSE`):

```bash
tmp=$(mktemp) && \
  curl -fsSL https://raw.githubusercontent.com/the-shop/mitnc/main/LICENSE -o "$tmp" && \
  python3 -c 'import pathlib, sys; p = pathlib.Path(sys.argv[1]); p.write_text(p.read_text().replace("Copyright (c) 2026 The Shop", f"Copyright (c) 2026 {sys.argv[2]}", 1))' "$tmp" "YOUR NAME" && \
  chmod 644 "$tmp" && \
  mv "$tmp" LICENSE
```

### 2. Update Package Metadata

The valid custom SPDX identifier is **`LicenseRef-MITNC-1.0`** (do not put bare `MITNC-1.0` in fields that validate SPDX expressions):

- **`package.json` (npm / Node / TypeScript):**
  ```json
  "license": "SEE LICENSE IN LICENSE"
  ```
- **`Cargo.toml` (Rust):**
  ```toml
  license-file = "LICENSE"
  ```
  *(Remove any `license = "..."` key — Cargo treats `license` and `license-file` as mutually exclusive.)*
- **`pyproject.toml` (Python, PEP 639):**
  ```toml
  license = "LicenseRef-MITNC-1.0"
  license-files = ["LICENSE"]
  ```

### 3. Add a README Badge (Optional)

```markdown
[![License: MITNC-1.0](https://img.shields.io/badge/License-MITNC--1.0-red.svg)](https://github.com/the-shop/mitnc/blob/main/LICENSE)
```

### 4. Block Anthropic Crawlers on Self-Hosted Sites/Docs (Optional)

For your own websites or documentation hosts *(note: `robots.txt` does not govern GitHub-hosted repositories)*:

```text
User-agent: ClaudeBot
Disallow: /

User-agent: Claude-Web
Disallow: /

User-agent: Claude-User
Disallow: /

User-agent: Claude-SearchBot
Disallow: /

User-agent: anthropic-ai
Disallow: /
```

## MITNC-AA UCC — Unique Cryptographic Certificate

> **Prototype status:** architecture specification and deterministic calendar-context helper are provided for review. Production certificate issuance, ML-DSA signing, ML-KEM key establishment, revocation service, and independent security certification are **not yet implemented**.

| Capability | Status |
|---|---|
| Unique certificate ID and signed-manifest design | Specified |
| UTC+08:00 normalization | Reference helper |
| Lunar date, ganzhi, traditional hour | Explicit input; conversion engine pending |
| Bagua context mapping | Versioned fields; authoritative mapping pending |
| Calendar version lock and reproducibility digest | Reference helper |
| Pi⁴ public parameter | Included as public constant; not secret entropy |
| ML-DSA-65 / ML-KEM-768 integration | Pending |
| AES-256-GCM artifact encryption | Pending |
| Revocation and protected key custody | Specification only |
| Malware, dependency, and image URL scanning | CI integration pending |

Bagua and Chinese calendar values provide reproducible public context. They are not secret keys, random entropy, or proof of identity. Authenticity must come from standardized signatures and protected issuer keys.

- [UCC certificate architecture](docs/UCC-CERTIFICATE-SPEC.md)
- [Calendar-context reference helper](reference/calendar_context.py)
- [Reference tests](tests/test_calendar_context.py)
- [Image resource security](docs/IMAGE-RESOURCE-SECURITY.md)

Run tests with: python -m unittest discover -s tests



### UCC issuance and revocation engine — reference implementation

| Feature | Status |
|---|---|
| OS CSPRNG-backed certificate IDs and key IDs | Implemented in reference registry |
| Unique DB constraints and collision retry | Implemented |
| Per-user key handles and public-key fingerprints | Provider interface implemented |
| Independent certificate revocation and audit events | Implemented |
| Actual ML-DSA-65 key generation/signing | Requires audited provider/HSM integration |
| Production CA, authorization API and key custody | Not yet production-ready |

Run reference tests: `python -m unittest discover -s tests`. The test provider is a stub and must never be used in production.

### Per-user certificate isolation

Every licensee receives the same license terms and verification standard, but a distinct certificate ID and independently generated key pair. Private keys are never shared. Each certificate can be revoked, renewed, and reissued independently; compromise of one user's key must not affect other users. See the [per-user isolation requirements](docs/UCC-CERTIFICATE-SPEC.md#per-person-certificate-and-key-isolation-mandatory).

## Important Notes

- **Source-available, not OSI Open Source or FSF Free Software:** Because the [Open Source Definition](https://opensource.org/osd) forbids restrictions targeting specific persons or organizations (OSD §5), `MITNC-1.0` is a **source-available** license derived from MIT. GitHub will display it as `Other` / custom license.
- **Third-party & upstream code:** Only apply `MITNC-1.0` to work where you hold copyright or have permission to relicense. Never strip upstream MIT, Apache-2.0, BSD, or GPL notices from third-party dependencies or forks.
- **Not legal advice:** `MITNC-1.0` is provided as-is without legal representation. Consult qualified counsel if you require formal legal advice for your jurisdiction.

## License

This repository itself is licensed under [`MITNC-1.0`](LICENSE).
