import unittest
from unittest.mock import MagicMock

from src.core.exceptions import AuthenticationError
from src.core.security import create_access_token, decode_access_token, hash_password, verify_password
from src.schemas.auth import UserLoginRequest, UserRegisterRequest
from src.services.auth_service import authenticate_user, register_user


class TestAuth(unittest.TestCase):
    def test_password_hash_and_verify(self) -> None:
        hashed = hash_password("SuperSecret123!")
        self.assertNotEqual(hashed, "SuperSecret123!")
        self.assertTrue(verify_password("SuperSecret123!", hashed))
        self.assertFalse(verify_password("WrongPassword", hashed))

    def test_jwt_create_and_decode(self) -> None:
        token = create_access_token("user-42")
        self.assertEqual(decode_access_token(token), "user-42")

    def test_invalid_jwt_raises_authentication_error(self) -> None:
        with self.assertRaises(AuthenticationError):
            decode_access_token("not.a.valid.jwt")

    def test_register_and_authenticate_user(self) -> None:
        mock_repo = MagicMock()
        hashed = hash_password("Password123!")
        mock_repo.create_user.return_value = {
            "id": "user-1",
            "email": "ritesh@example.com",
            "full_name": "Ritesh",
            "password_hash": hashed,
        }
        mock_repo.get_by_email.return_value = {
            "id": "user-1",
            "email": "ritesh@example.com",
            "full_name": "Ritesh",
            "password_hash": hashed,
        }

        created = register_user(
            UserRegisterRequest(email="ritesh@example.com", password="Password123!", full_name="Ritesh"),
            user_repo=mock_repo,
        )
        self.assertEqual(created.id, "user-1")

        token_resp = authenticate_user(
            UserLoginRequest(email="ritesh@example.com", password="Password123!"),
            user_repo=mock_repo,
        )
        self.assertEqual(decode_access_token(token_resp.access_token), "user-1")


if __name__ == "__main__":
    unittest.main()
