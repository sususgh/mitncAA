# MITNC-AA Scientific and Cryptographic Protection Extension

Status: proposed technical specification; not a claim of a completed or independently certified cryptographic implementation.

This document describes optional technical controls that may accompany the MITNC-1.0 license. It does not amend the license grant by itself. Any binding license change must be made in the LICENSE text by the copyright holder(s), with third-party rights preserved.

## 1. Purpose and scope

The project may use proportionate safeguards to protect scientific materials, source code, datasets, model artifacts, signing keys, and license integrity against unauthorized access, tampering, impersonation, or redistribution.

Safeguards must be defensive and non-destructive. They must not damage, disable, sabotage, or interfere with third-party systems, models, devices, or data. A suspected license violation may result in access denial to controlled services, preservation of logs, revocation of project-issued credentials, and lawful evidence collection.

Nothing in this document grants a right to access systems or data without authorization.

## 2. Post-quantum cryptographic profile

For implementations that require post-quantum protection, use established, reviewed standards rather than a newly invented cipher:

- **Key establishment:** ML-KEM-768 (NIST FIPS 203). A hybrid X25519 + ML-KEM-768 exchange may be used where interoperability and protocol review support it.
- **Digital signatures:** ML-DSA-65 (NIST FIPS 204) for signed releases, manifests, license notices, and key-rotation statements. SLH-DSA may be considered where a hash-based signature profile is specifically required.
- **Authenticated encryption:** AES-256-GCM or ChaCha20-Poly1305 with unique nonces and authenticated metadata.
- **Key derivation:** HKDF-SHA-384 for deriving independent keys from high-entropy shared secrets. Password-based protection, if needed, must use a suitable password hashing/KDF construction such as Argon2id with deployment-appropriate parameters.
- **Randomness:** operating-system cryptographically secure random number generators. Never derive cryptographic keys solely from dates, names, public symbols, user IDs, or deterministic cultural encodings.

Implementations must follow the relevant standards, use maintained cryptographic libraries, and undergo independent security review. Do not design a proprietary replacement for standardized primitives.

## 3. Bagua (Eight Trigrams) confidentiality module

“Bagua” / “八卦保密算法” is a project research name and must not be represented as a proven cryptographic primitive unless and until it has a public specification, formal analysis, independent cryptanalysis, and reproducible test results.

In the initial safe profile, Bagua concepts may be used only as non-secret metadata, human-readable policy labels, deterministic domain-separation labels, or a visualization/indexing layer. They must not replace ML-KEM, ML-DSA, AES-GCM, ChaCha20-Poly1305, HKDF, or a cryptographically secure random number generator. Do not use the eight trigrams, 64 hexagrams, five-elements associations, timestamps, or other predictable values as secret keys or entropy.

Any future Bagua cryptographic construction must remain disabled by default until it has:
1. a complete public algorithm specification and threat model;
2. independent expert review and cryptanalysis;
3. test vectors, interoperability tests, and implementation review;
4. a documented migration and downgrade-resistance plan; and
5. explicit approval by project maintainers after review.

## 4. Authorization and key management

Where encrypted research materials or controlled downloads are provided:

- Encrypt files using authenticated encryption with unique nonces.
- Keep private keys outside public repositories and source distributions.
- Release decryption keys only after server-side authorization checks for a defined user, purpose, artifact, and time window.
- Sign license manifests and release metadata; verify signatures before accepting updates.
- Support key rotation, revocation, recovery, audit logging, and incident response.
- Do not embed universal decryption keys, vendor-specific destructive triggers, or hidden payloads in public files.
- Assume that once a recipient has legitimately decrypted or viewed material, technical controls cannot guarantee that the recipient will not copy or disclose it.

A license file is a legal notice, not an access-control system. Encryption protects controlled copies and services; it cannot retroactively encrypt publicly readable Git history or prevent a recipient from retaining plaintext already obtained.

## 5. License integrity and scientific-use safeguards

Maintainers may publish signed checksums and signed release manifests to make unauthorized modifications detectable. They may maintain provenance records identifying the copyright holder, upstream source, version, license, and authorized contribution scope.

If a suspected unauthorized use is found, the response should be limited to defensive measures: preserve verifiable evidence, suspend credentials issued by the project where contractually permitted, deny future controlled access, notify affected rights holders, and seek appropriate legal remedies.

## 6. Compliance and limitations

This extension does not itself establish that a particular party has infringed copyright, that a restriction is enforceable in every jurisdiction, or that a cryptographic design is secure. License scope, text-and-data-mining reservations, privacy, research exceptions, export controls, and consumer or competition law require jurisdiction-specific review.

MITNC-1.0 remains a custom source-available license, not an OSI-approved Open Source license. This technical extension is supplementary guidance and does not alter the original LICENSE unless an authorized rights holder expressly incorporates a revised clause into a new license version.
