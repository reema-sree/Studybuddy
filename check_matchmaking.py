"""Focused regression checks for authenticated, subject-safe matchmaking."""

import json
import unittest
import asyncio
from contextlib import closing
from pathlib import Path
from unittest.mock import AsyncMock, patch
from uuid import uuid4

import bcrypt
from starlette.requests import Request

import main


class MatchmakingChecks(unittest.TestCase):
    def setUp(self):
        database = main.BASE_DIR / f".match-test-{uuid4().hex}.db"
        self.db_patch = patch.object(main, "DB_PATH", database)
        self.db_patch.start()
        self.addCleanup(self.db_patch.stop)
        self.addCleanup(self.cleanup_database, database)
        main.init_db()
        self.loop = asyncio.new_event_loop()
        self.addCleanup(self.loop.close)
        self.users = {
            "ada@example.test": ("Ada", "token-ada"),
            "lin@example.test": ("Lin", "token-lin"),
            "sam@example.test": ("Sam", "token-sam"),
            "jo@example.test": ("Jo", "token-jo"),
        }
        with closing(main.connect_db()) as conn:
            for email, (name, token) in self.users.items():
                profile = {
                    "complete": True,
                    "education_category": "undergraduate",
                    "academic_level": "Year 2",
                    "subjects": ["Mathematics", "Physics"],
                    "understanding_levels": {"Mathematics": "beginner", "Physics": "beginner"},
                    "match_preferences": {"allow_other_levels": False},
                }
                conn.execute(
                    """INSERT INTO users
                       (email, name, password_hash, auth_token, email_verified, created_at, profile)
                       VALUES (?, ?, ?, ?, 1, CURRENT_TIMESTAMP, ?)""",
                    (email, name, bcrypt.hashpw(b"test", bcrypt.gensalt()), token, json.dumps(profile)),
                )
            conn.commit()

    @staticmethod
    def cleanup_database(database):
        for path in (database, Path(f"{database}-wal"), Path(f"{database}-shm")):
            path.unlink(missing_ok=True)

    def request(self, data, path):
        body = json.dumps(data).encode("utf-8")

        async def receive():
            return {"type": "http.request", "body": body, "more_body": False}

        scope = {"type": "http", "method": "POST", "headers": [], "path": path}
        return Request(scope, receive)

    def post(self, path, data):
        route = {
            "/match/join-queue": main.join_queue,
            "/match/leave-queue": main.leave_queue,
            "/match/flexible-consent": main.flexible_match_consent,
            "/room/create": main.create_room,
            "/room/join": main.join_room,
            "/auth/save-profile": main.save_profile,
        }[path]
        return self.loop.run_until_complete(route(self.request(data, path)))

    def join(self, email, subject, token=None):
        name, valid_token = self.users[email]
        return self.post(
            "/match/join-queue",
            {
                "user_name": name,
                "user_email": email,
                "auth_token": token if token is not None else valid_token,
                "subject": subject,
            },
        )

    def set_understanding(self, email, subject, level, academic_level="Year 2"):
        with closing(main.connect_db()) as conn:
            row = conn.execute("SELECT profile FROM users WHERE email = ?", (email,)).fetchone()
            profile = json.loads(row["profile"])
            if subject not in profile["subjects"]:
                profile["subjects"].append(subject)
            profile["understanding_levels"][subject] = level
            profile["academic_level"] = academic_level
            conn.execute("UPDATE users SET profile = ? WHERE email = ?", (json.dumps(profile), email))
            conn.commit()

    def consent(self, email, consent):
        _, token = self.users[email]
        return self.post("/match/flexible-consent", {
            "user_email": email, "auth_token": token, "consent": consent,
        })

    def test_requires_a_valid_signed_in_account(self):
        result = self.join("ada@example.test", "Mathematics", token="wrong-token")
        self.assertFalse(result["success"])
        self.assertIn("session", result["error"].lower())

        guest = self.post(
            "/match/join-queue",
            {"user_name": "Guest", "subject": "Mathematics"},
        )
        self.assertFalse(guest["success"])
        with closing(main.connect_db()) as conn:
            self.assertEqual(conn.execute("SELECT COUNT(*) FROM waiting_queue").fetchone()[0], 0)

    def test_different_subjects_wait_instead_of_being_silently_matched(self):
        first = self.join("ada@example.test", "Mathematics")
        second = self.join("lin@example.test", "Physics")
        self.assertFalse(first["matched"])
        self.assertFalse(second["matched"])
        with closing(main.connect_db()) as conn:
            self.assertEqual(conn.execute("SELECT COUNT(*) FROM waiting_queue").fetchone()[0], 2)
            self.assertEqual(conn.execute("SELECT COUNT(*) FROM rooms").fetchone()[0], 0)

    def test_different_understanding_levels_require_both_students_to_consent(self):
        self.set_understanding("lin@example.test", "Mathematics", "intermediate")
        self.join("ada@example.test", "Mathematics")
        prompt = self.join("lin@example.test", "Mathematics")
        self.assertFalse(prompt["matched"])
        self.assertTrue(prompt["needs_flexible_consent"])
        with closing(main.connect_db()) as conn:
            self.assertEqual(conn.execute("SELECT COUNT(*) FROM rooms").fetchone()[0], 0)

        self.assertTrue(self.consent("ada@example.test", True)["success"])
        self.assertTrue(self.consent("lin@example.test", True)["success"])
        matched = self.join("lin@example.test", "Mathematics")
        self.assertTrue(matched["matched"])
        self.assertTrue(matched["flexible_level_match"])
        self.assertEqual({member["understanding_level"] for member in matched["members"]}, {"beginner", "intermediate"})

    def test_declined_flexible_match_remains_queued_without_forced_match(self):
        self.set_understanding("lin@example.test", "Mathematics", "advanced")
        self.join("ada@example.test", "Mathematics")
        self.assertTrue(self.join("lin@example.test", "Mathematics")["needs_flexible_consent"])
        self.assertTrue(self.consent("ada@example.test", True)["success"])
        self.assertTrue(self.consent("lin@example.test", False)["success"])
        still_waiting = self.join("lin@example.test", "Mathematics")
        self.assertFalse(still_waiting["matched"])
        self.assertFalse(still_waiting.get("needs_flexible_consent", False))
        with closing(main.connect_db()) as conn:
            self.assertEqual(conn.execute("SELECT COUNT(*) FROM rooms").fetchone()[0], 0)

    def test_academic_levels_must_match_even_with_flexible_understanding_consent(self):
        self.set_understanding("lin@example.test", "Mathematics", "intermediate", "Year 3")
        self.join("ada@example.test", "Mathematics")
        result = self.join("lin@example.test", "Mathematics")
        self.assertFalse(result["matched"])
        self.assertFalse(result.get("needs_flexible_consent", False))
        with closing(main.connect_db()) as conn:
            self.assertEqual(conn.execute("SELECT COUNT(*) FROM rooms").fetchone()[0], 0)

    def test_same_subject_pair_starts_a_room(self):
        waiting = self.join("ada@example.test", "Mathematics")
        matched = self.join("lin@example.test", "Mathematics")
        self.assertFalse(waiting["matched"])
        self.assertTrue(matched["matched"])

        with closing(main.connect_db()) as conn:
            room = conn.execute(
                "SELECT * FROM rooms WHERE code = ?", (matched["room_code"],)
            ).fetchone()
            members = json.loads(room["members"])
            self.assertEqual(room["subject"], "Mathematics")
            self.assertEqual(len(members), 2)
            self.assertEqual(
                {member["email"] for member in members},
                {"ada@example.test", "lin@example.test"},
            )

    def test_room_routes_require_auth_and_never_exceed_three_members(self):
        guest = self.post("/room/create", {"user_name": "Guest"})
        self.assertFalse(guest["success"])

        created = self.post(
            "/room/create",
            {"user_email": "ada@example.test", "auth_token": "token-ada"},
        )
        self.assertTrue(created["success"])
        code = created["room_code"]

        for email in ("lin@example.test", "sam@example.test"):
            _, token = self.users[email]
            joined = self.post(
                "/room/join",
                {"room_code": code, "user_email": email, "auth_token": token},
            )
            self.assertTrue(joined["success"])

        full = self.post(
            "/room/join",
            {"room_code": code, "user_email": "jo@example.test", "auth_token": "token-jo"},
        )
        self.assertFalse(full["success"])
        self.assertIn("full", full["error"].lower())

        with closing(main.connect_db()) as conn:
            room = conn.execute("SELECT members FROM rooms WHERE code = ?", (code,)).fetchone()
            self.assertEqual(len(json.loads(room["members"])), 3)

    def test_room_history_is_private_to_room_members(self):
        created = self.post(
            "/room/create",
            {"user_email": "ada@example.test", "auth_token": "token-ada"},
        )
        code = created["room_code"]
        denied = self.loop.run_until_complete(
            main.get_messages(code, "Bearer token-jo", "jo@example.test")
        )
        allowed = self.loop.run_until_complete(
            main.get_messages(code, "Bearer token-ada", "ada@example.test")
        )
        self.assertFalse(denied["success"])
        self.assertTrue(allowed["success"])

    def test_socket_chat_requires_a_verified_room_membership(self):
        created = self.post(
            "/room/create",
            {"user_email": "ada@example.test", "auth_token": "token-ada"},
        )
        code = created["room_code"]
        payload = {"room_code": code, "user_email": "ada@example.test"}
        rejected = self.loop.run_until_complete(main.join_room_signal("untrusted-sid", payload))
        self.assertFalse(rejected)

        with (
            patch.object(main.sio, "enter_room", new_callable=AsyncMock),
            patch.object(main, "emit_room_users", new_callable=AsyncMock),
            patch.object(main.sio, "emit", new_callable=AsyncMock),
        ):
            accepted = self.loop.run_until_complete(
                main.join_room_signal("ada-sid", {**payload, "auth_token": "token-ada"})
            )
            self.assertTrue(accepted)
            self.loop.run_until_complete(
                main.chat_message_socket(
                    "ada-sid",
                    {"room_code": code, "user_name": "Imposter", "text": "Hello", "type": "message"},
                )
            )

        with closing(main.connect_db()) as conn:
            room = conn.execute("SELECT messages FROM rooms WHERE code = ?", (code,)).fetchone()
            messages = json.loads(room["messages"])
            self.assertEqual(messages[0]["user"], "Ada")
            self.assertEqual(messages[0]["text"], "Hello")

        main.sid_index.pop("ada-sid", None)
        main.room_connections.pop(code, None)

    def test_profile_onboarding_saves_validated_academic_preferences(self):
        profile = {
            "education_category": "undergraduate",
            "academic_level": "Year 2",
            "course_or_exam": "Computer Science",
            "subjects": ["Mathematics", "Python Programming"],
            "understanding_levels": {
                "Mathematics": "intermediate",
                "Python Programming": "beginner",
            },
            "preferred_language": "English",
            "learning_goals": "Practice algorithms",
        }
        saved = self.post(
            "/auth/save-profile",
            {"email": "ada@example.test", "auth_token": "token-ada", "profile": profile},
        )
        self.assertTrue(saved["success"])
        self.assertTrue(saved["profile"]["complete"])
        self.assertEqual(saved["profile"]["understanding_levels"]["Mathematics"], "intermediate")

        invalid = self.post(
            "/auth/save-profile",
            {"email": "ada@example.test", "auth_token": "token-ada", "profile": {**profile, "subjects": []}},
        )
        self.assertFalse(invalid["success"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
