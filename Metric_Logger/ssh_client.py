"""
SSH Client
"""

import paramiko

from core.logger import (
    info,
    success,
)


class SSHClient:

    # ==========================================================
    # Constructor
    # ==========================================================

    def __init__(
        self,
        config,
    ):

        self.config = config

        self.client = None

    # ==========================================================
    # Connect
    # ==========================================================

    def connect(self):

        if self.client:

            return

        info(
            f"Connecting to {self.config['host']}..."
        )

        self.client = paramiko.SSHClient()

        self.client.set_missing_host_key_policy(
            paramiko.AutoAddPolicy()
        )

        self.client.connect(

            hostname=self.config["host"],

            port=self.config["port"],

            username=self.config["username"],

            password=self.config["password"],

        )

        success(
            f"Connected to {self.config['host']}"
        )

    # ==========================================================
    # Run Command
    # ==========================================================

    def run(
        self,
        command,
    ):

        if not self.client:

            self.connect()

        _, stdout, stderr = self.client.exec_command(
            command
        )

        output = stdout.read().decode().strip()

        error = stderr.read().decode().strip()

        if error:

            raise RuntimeError(
                error
            )

        return output

    # ==========================================================
    # Close
    # ==========================================================

    def close(self):

        if self.client:

            self.client.close()

            self.client = None

            success(
                "SSH Connection Closed"
            )