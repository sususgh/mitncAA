"""MITNC-AA UCC reference registry: unique identities and isolated lifecycle.

Security boundary:
- IDs/nonces are generated with Python's OS-backed secrets module.
- SQLite uniqueness constraints are concurrency-safe collision guards.
- Private keys are NEVER generated or stored by this module; only opaque
  handles and public-key fingerprints from a reviewed crypto provider.
- Production ML-DSA-65 signing and challenge verification require an audited
  FIPS 204 provider/HSM integration. This module is not a CA by itself.
"""
from __future__ import annotations

import hashlib
import json
import secrets
import sqlite3
import time
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol


class CryptoProvider(Protocol):
    def create_subject_key(self) -> tuple[str, str]:
        """Return (opaque_private_key_handle, public_key_sha384_hex)."""
        ...

    def sign_issuer_manifest(self, canonical_manifest: bytes) -> bytes:
        """Sign with issuer ML-DSA-65 private key held outside this process."""
        ...


@dataclass(frozen=True)
class IssuedCertificate:
    certificate_id: str
    subject_id: str
    key_id: str
    public_key_sha384: str
    issued_at: int
    status: str
    manifest: dict


class CertificateRegistry:
    def __init__(self, database: str | Path):
        self.db = sqlite3.connect(str(database), isolation_level=None)
        self.db.execute("PRAGMA foreign_keys = ON")
        self.db.execute("PRAGMA journal_mode = WAL")
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS certificates (
          certificate_id TEXT PRIMARY KEY,
          subject_id TEXT NOT NULL,
          key_id TEXT NOT NULL UNIQUE,
          public_key_sha384 TEXT NOT NULL UNIQUE,
          private_key_handle TEXT NOT NULL,
          issued_at INTEGER NOT NULL,
          expires_at INTEGER,
          status TEXT NOT NULL CHECK(status IN ('active','revoked','superseded','expired')),
          revocation_reason TEXT,
          replaces_certificate_id TEXT,
          manifest_json TEXT NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_cert_subject ON certificates(subject_id);
        CREATE INDEX IF NOT EXISTS idx_cert_status ON certificates(status);
        CREATE TABLE IF NOT EXISTS audit_events (
          event_id TEXT PRIMARY KEY,
          certificate_id TEXT NOT NULL,
          event_type TEXT NOT NULL,
          actor_id TEXT NOT NULL,
          reason TEXT NOT NULL,
          created_at INTEGER NOT NULL,
          FOREIGN KEY(certificate_id) REFERENCES certificates(certificate_id)
        );
        """)

    @staticmethod
    def _canonical(obj: dict) -> bytes:
        return json.dumps(obj, ensure_ascii=False, sort_keys=True,
                          separators=(",", ":")).encode("utf-8")

    def issue(self, *, subject_id: str, issuer_key_id: str,
              authorization_scope: list[str], provider: CryptoProvider,
              expires_at: int | None = None,
              replaces_certificate_id: str | None = None) -> IssuedCertificate:
        if not subject_id.strip() or not issuer_key_id.strip():
            raise ValueError("subject_id and issuer_key_id are required")
        if not authorization_scope:
            raise ValueError("authorization_scope cannot be empty")

        # Key generation occurs in the external provider; no private key bytes
        # are returned to or persisted by this registry.
        private_handle, public_fp = provider.create_subject_key()
        if not private_handle or len(public_fp) != 96:
            raise ValueError("provider returned invalid key handle or SHA-384 fingerprint")

        for _ in range(5):
            cert_id = str(uuid.UUID(bytes=secrets.token_bytes(16), version=4))
            key_id = secrets.token_hex(16)
            now = int(time.time())
            manifest = {
                "schema_version": "1.0",
                "certificate_id": cert_id,
                "subject_id": subject_id,
                "key_id": key_id,
                "issuer_key_id": issuer_key_id,
                "authorization_scope": sorted(set(authorization_scope)),
                "issued_at": now,
                "expires_at": expires_at,
                "status": "active",
                "signature_profile": "ML-DSA-65",
                "public_key_sha384": public_fp,
                "replaces_certificate_id": replaces_certificate_id,
            }
            signature = provider.sign_issuer_manifest(self._canonical(manifest))
            manifest["issuer_signature_hex"] = signature.hex()
            try:
                self.db.execute("BEGIN IMMEDIATE")
                self.db.execute("""INSERT INTO certificates
                  (certificate_id,subject_id,key_id,public_key_sha384,
                   private_key_handle,issued_at,expires_at,status,
                   replaces_certificate_id,manifest_json)
                  VALUES (?,?,?,?,?,?,?,?,?,?)""",
                  (cert_id, subject_id, key_id, public_fp, private_handle,
                   now, expires_at, "active", replaces_certificate_id,
                   json.dumps(manifest, ensure_ascii=False, sort_keys=True)))
                self.db.execute("""INSERT INTO audit_events
                  VALUES (?,?,?,?,?,?)""",
                  (str(uuid.uuid4()), cert_id, "issued", issuer_key_id,
                   "certificate issued", now))
                self.db.execute("COMMIT")
                return IssuedCertificate(cert_id, subject_id, key_id,
                                          public_fp, now, "active", manifest)
            except sqlite3.IntegrityError:
                self.db.execute("ROLLBACK")
                # A uniqueness collision or duplicate registry entry is
                # rejected; retry only for newly generated identifiers.
                continue
            except Exception:
                self.db.execute("ROLLBACK")
                raise
        raise RuntimeError("uniqueness collision retries exhausted; issuance stopped")

    def revoke(self, *, certificate_id: str, actor_id: str, reason: str) -> None:
        if not reason.strip():
            raise ValueError("revocation reason is required")
        now = int(time.time())
        self.db.execute("BEGIN IMMEDIATE")
        try:
            row = self.db.execute(
                "SELECT status FROM certificates WHERE certificate_id=?",
                (certificate_id,)).fetchone()
            if row is None:
                raise KeyError("certificate not found")
            if row[0] != "active":
                raise ValueError("only active certificates can be revoked")
            self.db.execute("""UPDATE certificates SET status='revoked',
                revocation_reason=? WHERE certificate_id=?""",
                (reason, certificate_id))
            self.db.execute("INSERT INTO audit_events VALUES (?,?,?,?,?,?)",
                (str(uuid.uuid4()), certificate_id, "revoked",
                 actor_id, reason, now))
            self.db.execute("COMMIT")
        except Exception:
            self.db.execute("ROLLBACK")
            raise

    def get(self, certificate_id: str) -> dict | None:
        row = self.db.execute(
            "SELECT manifest_json,status FROM certificates WHERE certificate_id=?",
            (certificate_id,)).fetchone()
        if row is None:
            return None
        return {"manifest": json.loads(row[0]), "status": row[1]}

    def close(self) -> None:
        self.db.close()
