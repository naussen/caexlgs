import tempfile
import unittest
from pathlib import Path

from cnpjpw.local_app.auth import (
    DEFAULT_LOGIN,
    DEFAULT_PASSWORD,
    consume_one_time_access,
    load_credentials,
    verify_credentials,
)


class AuthTests(unittest.TestCase):
    def test_requested_defaults_are_configured(self):
        self.assertEqual((DEFAULT_LOGIN, DEFAULT_PASSWORD), ("visitante", "visitante"))
        self.assertEqual(load_credentials({}, {}), ("visitante", "visitante"))

    def test_secrets_override_environment_and_defaults(self):
        self.assertEqual(
            load_credentials(
                {"POMELO_LOGIN": "secrets-user", "POMELO_PASSWORD": "secrets-pass"},
                {"POMELO_LOGIN": "env-user", "POMELO_PASSWORD": "env-pass"},
            ),
            ("secrets-user", "secrets-pass"),
        )

    def test_environment_overrides_defaults(self):
        self.assertEqual(
            load_credentials({}, {"POMELO_LOGIN": "env-user", "POMELO_PASSWORD": "env-pass"}),
            ("env-user", "env-pass"),
        )

    def test_credentials_must_both_match(self):
        self.assertTrue(verify_credentials("visitante", "visitante", "visitante", "visitante"))
        self.assertFalse(verify_credentials("outro", "visitante", "visitante", "visitante"))
        self.assertFalse(verify_credentials("visitante", "errada", "visitante", "visitante"))

    def test_access_can_only_be_consumed_once(self):
        with tempfile.TemporaryDirectory() as directory:
            marker = Path(directory) / "access-used"
            self.assertTrue(consume_one_time_access(marker))
            self.assertFalse(consume_one_time_access(marker))
            self.assertTrue(marker.exists())


if __name__ == "__main__":
    unittest.main()
