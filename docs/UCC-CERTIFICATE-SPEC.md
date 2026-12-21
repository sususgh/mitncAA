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

## Per-person certificate and key isolation (mandatory)

All licensees receive the same license terms, schema, verification rules, and baseline entitlement model. Each licensee receives a distinct certificate instance and independently generated key pair. The license text is shared; certificate identity and private key material are not.

1. **One person, one certificate identity.** Generate a random certificate ID and key ID using an operating-system CSPRNG. Enforce uniqueness with a database unique constraint and collision check. Bind the certificate to a stable subject/principal identifier and an explicit authorization scope. Do not derive identifiers or secret keys from names, timestamps, lunar dates, Bagua values, or pi.
2. **Cryptographic isolation.** Generate each subject's signing/proof key pair independently through an approved cryptographic provider (production profile: ML-DSA-65, FIPS 204). Never clone, share, or reuse private keys between subjects. Store private keys in the subject's secure keystore or an authorized HSM; never commit them to Git or place them in public certificate manifests. A compromise of one subject key must not expose another subject's key or invalidate unrelated certificates.
3. **Independent lifecycle.** Revoke, renew, rotate, and reissue each certificate independently. Revocation of one certificate must not revoke other certificates. Keep an append-only audit event with actor, reason, timestamp, certificate ID, and replacement reference; do not log secret key material.
4. **Common issuer trust.** The issuer's signing key is separate from all subject keys. The issuer signs each certificate manifest. A user proves possession of their own private key with a fresh nonce challenge-response; a certificate file or timestamp alone is not proof of possession.
5. **Equal terms, explicit scopes.** The shared license defines common terms; individual certificates may carry scoped entitlements, but differences must be explicit, signed, and auditable. Never silently change the license terms per person.

### Required registry invariants

- `UNIQUE(certificate_id)` and `UNIQUE(subject_id, active_certificate_slot)` (or an equivalent transactional policy).
- A private key reference belongs to exactly one subject and one key version.
- Revocation is per certificate/key ID and does not cascade to unrelated subjects.
- Renewal creates a new certificate ID and a new key pair by default; old records remain verifiable and show their revocation/supersession state.
- Certificate issuance fails closed if the CSPRNG, uniqueness check, key provider, signing operation, or audit write fails.

### What "unique" means

CSPRNG-generated identifiers and keys have an astronomically low collision probability, not a mathematical guarantee of never colliding. Enforce uniqueness at the registry and retry on collision. A unique certificate ID is not itself a cryptographic key. Production key generation must use a reviewed implementation of the selected standard and a protected key store.

## Reference issuance registry and lifecycle API

The following reference implementation uses only Python's standard library. It provides CSPRNG identifiers, collision checks, a SQLite uniqueness registry, per-subject certificate lifecycle, and issuer-separated signing-provider interfaces. It deliberately does not pretend to implement ML-DSA: production signing must be supplied by a reviewed FIPS 204 provider and hardware-backed key custody.

- Generate opaque IDs and key material references using `secrets` (OS CSPRNG).
- Never store private keys in SQLite; store only provider key handles and public-key fingerprints.
- Enforce unique certificate IDs, key IDs, and public-key fingerprints in SQLite.
- On collision, reject and regenerate; database constraints are the final concurrency-safe guard.
- Revoke only the specified certificate. Reissue creates a new certificate ID and new provider key.
- The issuer signs canonical manifests; user key proof uses fresh nonces and a provider-backed signature verifier.
