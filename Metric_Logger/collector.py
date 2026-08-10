"""
Collector
"""

from time import monotonic

from .config import (
    DEV_SERVER,
    TEST_SERVER,
    DEV_COMMAND,
    TEST_COMMAND,
    GRAPHDB_COMMAND,
    GRAPHDB_REPOSITORY_COMMAND,
    DISKSTATS_COMMAND,
    NET_DEV_COMMAND,
    PRIMARY_DISK_DEVICE,
    PRIMARY_NET_INTERFACE,
)

from .parser import Parser

from .ssh_client import SSHClient


class Collector:

    # ==========================================================
    # Constructor
    # ==========================================================

    def __init__(self):

        self.parser = Parser()

        self.dev_client = SSHClient(
            DEV_SERVER
        )

        self.test_client = SSHClient(
            TEST_SERVER
        )

        self._previous_io = {

            "dev": {"disk": None, "net": None, "time": None},

            "test": {"disk": None, "net": None, "time": None},

            "graphdb": {"disk": None, "net": None, "time": None},

        }

    # ==========================================================
    # Connect
    # ==========================================================

    def connect(self):

        self.dev_client.connect()

        self.test_client.connect()

    # ==========================================================
    # Dev Metrics
    # ==========================================================

    def collect_dev(self):

        output = self.dev_client.run(
            DEV_COMMAND
        )

        metrics = self.parser.parse_top(
            output
        )

        metrics.update(
            self._collect_io(
                self.dev_client,
                "dev",
            )
        )

        return metrics

    # ==========================================================
    # Test Metrics
    # ==========================================================

    def collect_test(self):

        output = self.test_client.run(
            TEST_COMMAND
        )

        metrics = self.parser.parse_top(
            output
        )

        metrics.update(
            self._collect_io(
                self.test_client,
                "test",
            )
        )

        return metrics

    # ==========================================================
    # Disk / Network I/O (stateful — holds previous reading per server)
    # ==========================================================

    def _collect_io(
        self,
        client,
        server_key,
    ):

        disk_output = client.run(
            DISKSTATS_COMMAND
        )

        net_output = client.run(
            NET_DEV_COMMAND
        )

        current_disk = self.parser.parse_diskstats(
            disk_output,
            PRIMARY_DISK_DEVICE,
        )

        current_net = self.parser.parse_net_dev(
            net_output,
            PRIMARY_NET_INTERFACE,
        )

        now = monotonic()

        previous = self._previous_io[server_key]

        elapsed = (

            now - previous["time"]

            if previous["time"] is not None

            else None

        )

        rates = {}

        rates.update(
            self.parser.disk_io_rates(
                current_disk,
                previous["disk"],
                elapsed,
            )
        )

        rates.update(
            self.parser.net_io_rates(
                current_net,
                previous["net"],
                elapsed,
            )
        )

        self._previous_io[server_key] = {
            "disk": current_disk,
            "net": current_net,
            "time": now,
        }

        return rates

    # ==========================================================
    # GraphDB Metrics
    # ==========================================================

    def collect_graphdb(self):

        output = self.test_client.run(
            GRAPHDB_COMMAND
        )

        metrics = self.parser.parse_graphdb(
            output
        )

        repository_output = self.test_client.run(
            GRAPHDB_REPOSITORY_COMMAND
        )

        metrics.update(
            self.parser.parse_graphdb(
                repository_output
            )
        )

        metrics.update(
            self._collect_io(
                self.test_client,
                "graphdb",
            )
        )

        return metrics

    # ==========================================================
    # Collect All
    # ==========================================================

    def collect(self):

        return {

            "dev": self.collect_dev(),

            "test": self.collect_test(),

            "graphdb": self.collect_graphdb(),

        }

    # ==========================================================
    # Close
    # ==========================================================

    def close(self):

        self.dev_client.close()

        self.test_client.close()