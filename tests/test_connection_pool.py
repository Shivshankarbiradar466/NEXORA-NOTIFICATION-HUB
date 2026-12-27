import os
import unittest
from unittest.mock import patch
from sqlalchemy.exc import OperationalError, TimeoutError

os.environ["FLASK_TESTING"] = "1"
os.environ["DATABASE_URL"] = "sqlite:///:memory:"
os.environ["FLASK_SECRET_KEY"] = "b" * 32
os.environ["RATELIMIT_STORAGE_URI"] = "memory://"
os.environ["CELERY_BROKER_URL"] = "memory://"
os.environ["CELERY_RESULT_BACKEND"] = "cache+memory://"

from app import create_app, db
from app.auth import current_user
from app.models import User
from config import Config


class ConnectionPoolAndResilienceTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = create_app()
        cls.app.config["TESTING"] = True
        cls.app.config["WTF_CSRF_ENABLED"] = False
        with cls.app.app_context():
            db.create_all()

    @classmethod
    def tearDownClass(cls):
        with cls.app.app_context():
            db.drop_all()

    def test_sqlite_engine_options_sanitized(self):
        """Verify that SQLite configurations strip pool_size and max_overflow."""
        opts = self.app.config.get("SQLALCHEMY_ENGINE_OPTIONS") or {}
        self.assertNotIn("pool_size", opts)
        self.assertNotIn("max_overflow", opts)
        self.assertNotIn("pool_timeout", opts)
        self.assertTrue(opts.get("pool_pre_ping"))

    def test_current_user_recovers_gracefully_from_db_timeout(self):
        """Verify that if the database is overloaded or times out, current_user() does not crash."""
        client = self.app.test_client()
        with client.session_transaction() as sess:
            sess["user_id"] = 999

        with self.app.test_request_context("/"):
            with patch("app.auth.db.session.get", side_effect=TimeoutError("QueuePool connection timed out")):
                with client.session_transaction() as sess:
                    sess["user_id"] = 1
                user = current_user()
                self.assertIsNone(user)

    def test_current_user_recovers_gracefully_from_operational_error(self):
        """Verify that if the database has an operational error, current_user() returns None safely."""
        with self.app.test_request_context("/"):
            with patch("app.auth.db.session.get", side_effect=OperationalError("connection failed", None, None)):
                with patch("flask.session.get", return_value=1):
                    user = current_user()
                    self.assertIsNone(user)

    def test_teardown_appcontext_removes_session(self):
        """Verify that when an application context ends, session.remove() is called."""
        with patch.object(db.session, "remove") as mock_remove:
            with self.app.app_context():
                pass
            mock_remove.assert_called()

    def test_internal_server_error_cleans_up_session(self):
        """Verify that HTTP 500 error handler cleans up the session."""
        from werkzeug.exceptions import InternalServerError
        handler = self.app.error_handler_spec[None][500][InternalServerError]
        with patch.object(db.session, "remove") as mock_remove:
            with patch.object(db.session, "rollback") as mock_rollback:
                with self.app.test_request_context("/"):
                    resp = handler(InternalServerError("Intentional error"))
                    mock_remove.assert_called()
                    mock_rollback.assert_called()
