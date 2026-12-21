# MITNC-AA UCC — Unique Cryptographic Certificate

Status: design and deterministic reference prototype only. This is not a production certificate authority or a security certification.

## Architecture and fixed decisions

- Canonical calendar zone: China Standard Time, UTC+08:00. Preserve the UTC instant and its UTC+08:00 representation.
- Pin a versioned Chinese lunisolar conversion dataset and explicit rules for leap months, solar-term month boundaries, day rollover, and Zi-hour policy.
- Bagua mapping is deterministic and versioned. It provides public context, never secret entropy or proof of identity.
- Pi to the fourth power is a public test/domain-separation constant: 97.409091034002437236440332688705111. It adds no cryptographic strength.
- Certificate IDs use a CSPRNG-generated UUID or at least 128 random bits.
- Issuer signatures: ML-DSA-65 (NIST FIPS 204). Key establishment, where required: ML-KEM-768 (NIST FIPS 203). Artifact encryption: AES-256-GCM. Manifest digest: SHA-384.
- Private signing keys must remain outside source control, preferably in hardware-backed key storage.

## Certificate manifest

Include schema version, unique certificate ID, issuer key ID, subject, authorization scope, issue/expiry timestamps, revocation reference, UTC and UTC+08:00 timestamps, calendar profile and dataset digest, lunar date, year/month/day/hour ganzhi, Bagua mapping version/result, pi-fourth profile, software release digest, and signature algorithm. Never include private keys or passwords.

## Authentication and anti-tampering

Verify issuer signatures, certificate scope, expiry, revocation, release digest, and calendar profile before granting access. Use fresh server-generated nonces and signed challenge-response for proof of key possession; timestamps alone do not prevent replay. Rate-limit with progressive backoff and recovery controls. Protect official releases with signed tags, branch protection, review, CI, and signed manifests. Public forks may still be modified; only authorized signed releases are official. Scan code, dependencies, and media in CI; quarantine suspicious artifacts rather than executing them.

## Reproducible calendar profiles

Each immutable profile must publish source attribution, version, timezone policy, conversion rules, dataset checksum, test vectors, and expected canonical outputs. A new profile creates a new version and never silently rewrites old certificate inputs. Verification uses the exact profile named in the certificate.

## Certification gate

The research module fails closed unless issuer signature, expiry, revocation, profile/dataset digest, reproducibility vectors, release manifest, and authorization policy all pass. Production release additionally requires independent cryptographic review, implementation testing, key recovery, and incident-response procedures.

## Limitations

This is a custom source-available license project, not an OSI-approved open-source license. License clauses do not technically prevent copying or guarantee enforceability. Public Git history cannot be made secret by a license. No certificate is literally unbreakable; security depends on implementation, key custody, operations, and independent review.
