import base64
import importlib.util
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).resolve().parents[1] / "app" / "services" / "attachment_service.py"
spec = importlib.util.spec_from_file_location("attachment_service", MODULE_PATH)
attachment_service = importlib.util.module_from_spec(spec)
spec.loader.exec_module(attachment_service)


class AttachmentServiceTestCase(unittest.TestCase):
    def test_decode_gmail_data_padding(self):
        raw = b"hello attachment"
        encoded = base64.urlsafe_b64encode(raw).decode().rstrip("=")
        self.assertEqual(attachment_service.decode_gmail_data(encoded), raw)

    def test_extract_plain_text(self):
        text, status = attachment_service.extract_text("notes.txt", "text/plain", b"Meeting at 10 AM\nSubmit the report")
        self.assertEqual(status, "extracted")
        self.assertIn("Submit the report", text)

    def test_unsupported_attachment_is_not_executed(self):
        text, status = attachment_service.extract_text("script.exe", "application/octet-stream", b"not really an executable")
        self.assertEqual(text, "")
        self.assertEqual(status, "unsupported_type")

    def test_oversized_attachment_is_skipped(self):
        text, status = attachment_service.extract_text("big.txt", "text/plain", b"x" * (5 * 1024 * 1024 + 1))
        self.assertEqual(text, "")
        self.assertEqual(status, "skipped_too_large")


if __name__ == "__main__":
    unittest.main()
