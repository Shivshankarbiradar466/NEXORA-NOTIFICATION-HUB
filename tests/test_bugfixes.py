import io
import os
import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import MagicMock, patch

os.environ["FLASK_TESTING"] = "1"
os.environ["DATABASE_URL"] = "sqlite:///:memory:"
os.environ["FLASK_SECRET_KEY"] = "c" * 32
os.environ["RATELIMIT_STORAGE_URI"] = "memory://"
os.environ["CELERY_BROKER_URL"] = "memory://"
os.environ["CELERY_RESULT_BACKEND"] = "cache+memory://"

from app import create_app, db, limiter
from app.auth import hash_token
from app.models import EmailMessage, OAuthToken, User
from app.security import encrypt_value
from app.services.auto_reply_service import process_auto_ai_replies
from app.services.email_intelligence import extract_due_date
from app.services.email_service import send_gmail_reply


class BugfixRegressionTests(unittest.TestCase):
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

    def test_extract_due_date_weekday_does_not_raise_keyerror(self):
        for day in ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"):
            due = extract_due_date(f"Please send the report by {day}")
            self.assertIsNotNone(due)
            self.assertEqual(due.tzinfo, timezone.utc)

    def test_send_gmail_reply_with_attachment(self):
        with self.app.app_context():
            user = User(
                username="reply_att_user",
                email="reply_att@example.com",
                role="employee",
                password_hash="dummy",
            )
            db.session.add(user)
            db.session.commit()
            token = OAuthToken(
                user_id=user.id,
                email=user.email,
                access_token=encrypt_value("fake-access-token"),
                refresh_token=encrypt_value("fake-refresh-token"),
                expires_at=datetime.now(timezone.utc) + timedelta(hours=1),
            )
            db.session.add(token)
            db.session.commit()

            att = MagicMock()
            att.filename = "C:\\fakepath\\report.txt"
            att.content_type = "text/plain"
            att.read.return_value = b"hello report"

            mock_service = MagicMock()
            mock_service.users.return_value.messages.return_value.get.return_value.execute.return_value = {
                "threadId": "thr_1",
                "payload": {
                    "headers": [
                        {"name": "From", "value": "Sender <sender@example.com>"},
                        {"name": "Subject", "value": "Quarterly Update"},
                        {"name": "Message-ID", "value": "<msg1@example.com>"},
                    ]
                },
            }
            mock_service.users.return_value.messages.return_value.send.return_value.execute.return_value = {"id": "sent_1"}

            with patch("app.services.email_service._gmail_service", return_value=mock_service):
                res = send_gmail_reply(user, "msg_1", "Thanks, attached.", attachments=[att])
                self.assertEqual(res["id"], "sent_1")

    def test_dashboard_and_live_poll_with_monitoring_enabled_no_detached_instance(self):
        with self.app.app_context():
            user = User(
                username="dash_mon_user",
                email="dash_mon@example.com",
                role="employee",
                password_hash="dummy",
                google_sub="sub_dash_mon",
                monitoring_enabled=True,
            )
            db.session.add(user)
            db.session.commit()
            uid = user.id
            s_ver = user.session_version

        with self.client.session_transaction() as sess:
            sess["user_id"] = uid
            sess["session_version"] = s_ver

        with patch("app.services.email_service.monitor_inbox", return_value=0):
            res = self.client.get("/dashboard")
            self.assertEqual(res.status_code, 200)
            poll = self.client.get("/api/monitor/live-poll?since_id=0&scan=1")
            self.assertEqual(poll.status_code, 200)
            self.assertTrue(poll.get_json()["ok"])

    def test_profile_disconnect_uses_post_form(self):
        with self.app.app_context():
            user = User(
                username="prof_post_user",
                email="prof_post@example.com",
                role="employee",
                password_hash="dummy",
                google_sub="sub_prof_post",
            )
            db.session.add(user)
            db.session.commit()
            uid = user.id
            s_ver = user.session_version

        with self.client.session_transaction() as sess:
            sess["user_id"] = uid
            sess["session_version"] = s_ver

        res = self.client.get("/profile")
        self.assertEqual(res.status_code, 200)
        html = res.get_data(as_text=True)
        self.assertIn('method="POST" action="/oauth/google/disconnect"', html)
        self.assertNotIn('<a href="/oauth/google/disconnect"', html)

    def test_auto_reply_skips_sent_and_draft_messages(self):
        with self.app.app_context():
            user = User(
                username="autoreply_filter_user",
                email="autoreply_filter@example.com",
                role="employee",
                password_hash="dummy",
                auto_reply_enabled=True,
                auto_reply_delay_hours=6,
            )
            db.session.add(user)
            db.session.commit()

            old_time = datetime.now(timezone.utc) - timedelta(hours=10)
            sent_msg = EmailMessage(
                user_id=user.id,
                message_id="msg_sent_only",
                sender="autoreply_filter@example.com",
                recipient="client@example.com",
                subject="Sent Mail",
                body="Checking in on our proposal.",
                gmail_labels="SENT",
                status="received",
                received_at=old_time,
            )
            draft_msg = EmailMessage(
                user_id=user.id,
                message_id="msg_draft_only",
                sender="autoreply_filter@example.com",
                recipient="client@example.com",
                subject="Draft Mail",
                body="Draft text.",
                gmail_labels="DRAFT",
                status="received",
                received_at=old_time,
            )
            inbox_msg = EmailMessage(
                user_id=user.id,
                message_id="msg_inbox_eligible",
                sender="Alice <alice@example.com>",
                recipient="autoreply_filter@example.com",
                subject="Project Proposal",
                body="Could you please review the proposal?",
                gmail_labels="INBOX",
                status="received",
                received_at=old_time,
            )
            db.session.add_all([sent_msg, draft_msg, inbox_msg])
            db.session.commit()

            with patch("app.services.auto_reply_service.send_gmail_reply") as mock_send:
                mock_send.return_value = {"id": "sent_auto_1"}
                count = process_auto_ai_replies(user_id=user.id)
                self.assertEqual(count, 1)
                mock_send.assert_called_once()
                self.assertEqual(mock_send.call_args[0][1], "msg_inbox_eligible")

    def test_mfa_challenge_accepts_valid_email_otp(self):
        with self.app.app_context():
            user = User(
                username="mfa_otp_fallback_user",
                email="mfa_otp_fallback@example.com",
                role="employee",
                password_hash="dummy",
                mfa_enabled=True,
                mfa_secret="JBSWY3DPEHPK3PXP",
                login_otp_hash=hash_token("login_otp:{uid}:{code}"),  # placeholder replaced below
            )
            db.session.add(user)
            db.session.commit()
            user.login_otp_hash = hash_token(f"login_otp:{user.id}:654321")
            user.login_otp_expires_at = datetime.now(timezone.utc) + timedelta(minutes=2)
            db.session.commit()
            uid = user.id

        with self.client.session_transaction() as sess:
            sess["pending_mfa_user_id"] = uid

        res = self.client.post("/mfa", data={"code": "654321"})
        self.assertEqual(res.status_code, 302)
        self.assertIn("/dashboard", res.headers["Location"])

        with self.app.app_context():
            refreshed = db.session.get(User, uid)
            self.assertIsNone(refreshed.login_otp_hash)

    def test_gmail_credentials_refreshes_expired_token_and_smtp_rejects_placeholder(self):
        from app.auth import _get_gmail_credentials
        from app.security import send_security_email

        with self.app.app_context():
            user = User(
                username="expired_tok_user",
                email="expired_tok@example.com",
                role="employee",
                password_hash="dummy",
            )
            db.session.add(user)
            db.session.commit()
            token = OAuthToken(
                user_id=user.id,
                email=user.email,
                access_token=encrypt_value("old-access"),
                refresh_token=encrypt_value("valid-refresh"),
                expires_at=datetime.now(timezone.utc) - timedelta(hours=1),
            )
            db.session.add(token)
            db.session.commit()

            with patch("app.auth.Credentials.refresh") as mock_refresh:
                def _fake_refresh(req):
                    pass
                mock_refresh.side_effect = _fake_refresh
                creds = _get_gmail_credentials(user)
                mock_refresh.assert_called_once()
                self.assertEqual(creds.token, "old-access")

            self.app.config["SMTP_HOST"] = "smtp.example.com"
            self.app.config["SMTP_FROM"] = "security@example.com"
            with self.assertRaises(RuntimeError):
                send_security_email("user@example.com", "Test", "Body")


if __name__ == "__main__":
    unittest.main()
