import tempfile
import unittest
from pathlib import Path
from ucc_registry import CertificateRegistry

class FakeProvider:
    def __init__(self):
        self.counter = 0
    def create_subject_key(self):
        self.counter += 1
        return (f"opaque-handle-{self.counter}", f"{self.counter:096x}")
    def sign_issuer_manifest(self, data):
        # Test stub only; NOT cryptographic signing.
        return b"test-signature-stub"

class RegistryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.registry = CertificateRegistry(Path(self.tmp.name) / "registry.sqlite")
        self.provider = FakeProvider()
    def tearDown(self):
        self.registry.close()
        self.tmp.cleanup()
    def issue(self, subject):
        return self.registry.issue(subject_id=subject, issuer_key_id="issuer-test",
            authorization_scope=["research:run"], provider=self.provider)
    def test_each_subject_gets_distinct_certificate_and_key(self):
        a, b = self.issue("user-a"), self.issue("user-b")
        self.assertNotEqual(a.certificate_id, b.certificate_id)
        self.assertNotEqual(a.key_id, b.key_id)
        self.assertNotEqual(a.public_key_sha384, b.public_key_sha384)
    def test_revoke_is_independent(self):
        a, b = self.issue("user-a"), self.issue("user-b")
        self.registry.revoke(certificate_id=a.certificate_id, actor_id="issuer",
                             reason="test revocation")
        self.assertEqual(self.registry.get(a.certificate_id)["status"], "revoked")
        self.assertEqual(self.registry.get(b.certificate_id)["status"], "active")
    def test_manifest_has_no_private_key_bytes(self):
        cert = self.issue("user-a")
        self.assertNotIn("private_key", str(cert.manifest))
        self.assertNotIn("opaque-handle", str(cert.manifest))

if __name__ == "__main__":
    unittest.main()
