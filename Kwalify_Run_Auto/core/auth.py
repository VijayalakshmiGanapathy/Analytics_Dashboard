"""
Authentication manager.
"""

import os

from dotenv import load_dotenv

from config.constants import (
    AUTH_BASE_URL,
    LOGIN_ENDPOINT,
)

load_dotenv(override=True)


class AuthManager:
    """Handles authentication."""

    def __init__(self, client):
        self.client = client

    def login(self):

        payload = {
            "username": os.getenv("USERNAME"),
            "password": os.getenv("PASSWORD"),
        }

        response = self.client.post(
            AUTH_BASE_URL + LOGIN_ENDPOINT,
            json=payload,
        )

        response_json = response.json()

        token = response_json["access_token"]

        self.client.set_token(token)

        return token