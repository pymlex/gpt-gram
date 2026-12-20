from unittest import TestCase
from unittest.mock import patch

from scripts import gram


class CredentialTests(TestCase):
    def test_only_missing_fields_prompt(self):
        values = {"api_id": 123, "api_hash": "a" * 32}
        for source in ("saved", "environment"):
            for mask in range(4):
                supplied = {k: v for i, (k, v) in enumerate(values.items()) if mask & (1 << i)}
                env = {"TELEGRAM_" + k.upper(): str(v) for k, v in supplied.items()}
                saved = supplied if source == "saved" else {}
                missing = [str(v) for k, v in values.items() if k not in supplied]
                with self.subTest(source=source, mask=mask), patch.dict(
                    gram.os.environ, env if not saved else {}, clear=True
                ), patch.object(gram, "prompt", side_effect=missing) as prompt:
                    self.assertEqual(gram.credentials(saved, False), None if missing else values)
                    prompt.assert_not_called()
                    self.assertEqual(gram.credentials(saved, True), values)
                    self.assertEqual(prompt.call_count, len(missing))
