import os
import unittest

os.environ["FLASK_TESTING"] = "1"
os.environ["DATABASE_URL"] = "sqlite:///:memory:"
os.environ["FLASK_SECRET_KEY"] = "a" * 32
os.environ["RATELIMIT_STORAGE_URI"] = "memory://"
os.environ["CELERY_BROKER_URL"] = "memory://"
os.environ["CELERY_RESULT_BACKEND"] = "cache+memory://"

from app import create_app, db, limiter
from app.models import User, EmailMessage, EmailTask
from app.services.assistant_knowledge import ask_website_chatbot, find_website_help_topic


class AssistantChatbotTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = create_app()
        cls.app.config["TESTING"] = True
        cls.app.config["WTF_CSRF_ENABLED"] = False
        cls.app.config["RATELIMIT_ENABLED"] = False
        limiter.enabled = False
        with cls.app.app_context():
            db.create_all()

    @classmethod
    def tearDownClass(cls):
        with cls.app.app_context():
            db.drop_all()

    def setUp(self):
        self.client = self.app.test_client()
        with self.app.app_context():
            user = User.query.filter_by(username="chatbot_user").first()
            if not user:
                user = User(
                    username="chatbot_user",
                    email="chatbot@example.com",
                    role="employee",
                    password_hash="dummy_hash",
                )
                db.session.add(user)
                db.session.commit()
            self.user_id = user.id
            self.s_ver = user.session_version

        # Authenticate session
        with self.client.session_transaction() as sess:
            sess["user_id"] = self.user_id
            sess["session_version"] = self.s_ver
            sess["_fresh"] = True
            sess["role"] = "employee"

    def test_knowledge_base_direct_lookup(self):
        """Test topic matching in assistant_knowledge."""
        google_topic = find_website_help_topic("how to connect google")
        self.assertIsNotNone(google_topic)
        self.assertIn("Connect", google_topic["title"])

        data_topic = find_website_help_topic("how to connect data")
        self.assertIsNotNone(data_topic)
        self.assertIn("Data", data_topic["title"])

        website_topic = find_website_help_topic("how website will work")
        self.assertIsNotNone(website_topic)
        self.assertIn("NEXORA", website_topic["title"])

        whatsapp_topic = find_website_help_topic("whatsapp alert notifications")
        self.assertIsNotNone(whatsapp_topic)
        self.assertIn("WhatsApp", whatsapp_topic["title"])

        mfa_topic = find_website_help_topic("enable two step verification")
        self.assertIsNotNone(mfa_topic)
        self.assertIn("2-Step Verification", mfa_topic["title"])

    def test_chatbot_answers_how_to_connect_google(self):
        """User asking 'how to connect google' receives full guide with links."""
        res = self.client.post("/chatbot", json={"question": "how to connect google"})
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertIn("Connect Google", data["answer"])
        self.assertIn("/settings", data["answer"])
        self.assertIn("/dashboard", data["answer"])
        self.assertTrue(len(data.get("suggestions", [])) > 0)

    def test_chatbot_answers_how_to_connect_data(self):
        """User asking 'how to connect data' receives sync and connection instructions."""
        res = self.client.post("/chatbot", json={"question": "how to connect data"})
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertIn("Data Connection", data["answer"])
        self.assertIn("Gmail Monitoring", data["answer"])
        self.assertTrue(len(data.get("suggestions", [])) > 0)

    def test_chatbot_answers_how_website_works(self):
        """User asking 'how website will work' receives full platform architecture guide."""
        res = self.client.post("/chatbot", json={"question": "how website will work"})
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertIn("NEXORA", data["answer"])
        self.assertIn("Continuous Background Monitoring", data["answer"])
        self.assertIn("WhatsApp Instant Alerts", data["answer"])

    def test_chatbot_answers_whatsapp_setup(self):
        """User asking about WhatsApp alerts receives twilio and alert setup instructions."""
        res = self.client.post("/chatbot", json={"question": "how to configure whatsapp notifications"})
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertIn("WhatsApp", data["answer"])
        self.assertIn("Twilio", data["answer"])

    def test_chatbot_answers_two_factor_auth(self):
        """User asking about 2FA receives Google 2-Step and Dashboard instructions."""
        res = self.client.post("/chatbot", json={"question": "how to enable 2 step verification"})
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertIn("2-Step Verification", data["answer"])
        self.assertIn("myaccount.google.com", data["answer"])

    def test_chatbot_still_searches_mailbox_when_querying_emails(self):
        """Querying mailbox terms still retrieves stored emails."""
        with self.app.app_context():
            msg = EmailMessage(
                user_id=self.user_id,
                message_id="test_msg_unique_101",
                sender="partner@example.com",
                subject="Quarterly Financial Audit Report",
                body="The Q3 financial audit report is ready for your review.",
                summary="Audit report ready",
                is_spam=False,
                is_trashed=False,
            )
            db.session.add(msg)
            db.session.commit()

        res = self.client.post("/chatbot", json={"question": "financial audit"})
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertIn("relevant email(s)", data["answer"])
        self.assertTrue(any("Audit" in s["subject"] for s in data["sources"]))

    def test_chatbot_handles_empty_question(self):
        res = self.client.post("/chatbot", json={"question": ""})
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertEqual(data["answer"], "Type a question first.")


if __name__ == "__main__":
    unittest.main()
