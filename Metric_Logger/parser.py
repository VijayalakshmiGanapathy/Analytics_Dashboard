"""
Parser
"""

import re


class Parser:

    # ==========================================================
    # Parse Top Command
    # ==========================================================

    def parse_top(
        self,
        output,
    ):

        metrics = {}

        lines = output.splitlines()

        # ------------------------------------------------------
        # Line 1
        # ------------------------------------------------------

        line = lines[0]

        match = re.search(
            r"load average:\s*([\d.]+),\s*([\d.]+),\s*([\d.]+)",
            line,
        )

        if match:

            metrics["load_avg_1m"] = float(
                match.group(1)
            )

            metrics["load_avg_5m"] = float(
                match.group(2)
            )

            metrics["load_avg_15m"] = float(
                match.group(3)
            )

        # ------------------------------------------------------
        # Line 2
        # ------------------------------------------------------

        line = lines[1]

        match = re.search(
            r"Tasks:\s*(\d+)\s*total,\s*(\d+)\s*running,\s*(\d+)\s*sleeping,\s*(\d+)\s*stopped,\s*(\d+)\s*zombie",
            line,
        )

        if match:

            metrics["tasks_total"] = int(
                match.group(1)
            )

            metrics["tasks_running"] = int(
                match.group(2)
            )

            metrics["tasks_sleeping"] = int(
                match.group(3)
            )

            metrics["tasks_stopped"] = int(
                match.group(4)
            )

            metrics["tasks_zombie"] = int(
                match.group(5)
            )

        # ------------------------------------------------------
        # Line 3
        # ------------------------------------------------------

        line = lines[2]

        values = {
            metric: float(value)
            for value, metric in re.findall(
                r"([\d.]+)\s*(us|sy|ni|id|wa|hi|si|st)",
                line,
            )
        }

        metrics["cpu_user"] = values.get("us", 0.0)
        metrics["cpu_system"] = values.get("sy", 0.0)
        metrics["cpu_nice"] = values.get("ni", 0.0)
        metrics["cpu_idle"] = values.get("id", 0.0)
        metrics["cpu_wait"] = values.get("wa", 0.0)
        metrics["cpu_hardware_interrupt"] = values.get("hi", 0.0)
        metrics["cpu_software_interrupt"] = values.get("si", 0.0)
        metrics["cpu_stolen"] = values.get("st", 0.0)

        # ------------------------------------------------------
        # Line 4
        # ------------------------------------------------------

        line = lines[3]

        match = re.search(
            r"MiB Mem\s*:\s*([\d.]+)\s*total,\s*([\d.]+)\s*free,\s*([\d.]+)\s*used,\s*([\d.]+)\s*buff/cache",
            line,
        )

        if match:

            metrics["memory_total"] = float(
                match.group(1)
            )

            metrics["memory_free"] = float(
                match.group(2)
            )

            metrics["memory_used"] = float(
                match.group(3)
            )

            metrics["memory_buffer_cache"] = float(
                match.group(4)
            )

        # ------------------------------------------------------
        # Line 5
        # ------------------------------------------------------

        line = lines[4]

        match = re.search(
            r"MiB Swap:\s*([\d.]+)\s*total,\s*([\d.]+)\s*free,\s*([\d.]+)\s*used\.\s*([\d.]+)\s*avail Mem",
            line,
        )

        if match:

            metrics["swap_total"] = float(
                match.group(1)
            )

            metrics["swap_free"] = float(
                match.group(2)
            )

            metrics["swap_used"] = float(
                match.group(3)
            )

            metrics["memory_available"] = float(
                match.group(4)
            )

        # ------------------------------------------------------
        # Top-2 Processes by CPU
        # ------------------------------------------------------

        processes = self._parse_processes(lines)

        top_processes = sorted(
            processes,
            key=lambda process: process["cpu"],
            reverse=True,
        )[:2]

        for index in range(2):

            prefix = f"top_process_{index + 1}"

            if index < len(top_processes):

                metrics[f"{prefix}_name"] = top_processes[index]["name"]

                metrics[f"{prefix}_cpu"] = top_processes[index]["cpu"]

                metrics[f"{prefix}_mem"] = top_processes[index]["mem"]

            else:

                metrics[f"{prefix}_name"] = None

                metrics[f"{prefix}_cpu"] = None

                metrics[f"{prefix}_mem"] = None

        return metrics

    # ==========================================================
    # Parse Process Table (from `top` output)
    # ==========================================================

    def _parse_processes(
        self,
        lines,
    ):

        processes = []

        header_index = None

        for index, line in enumerate(lines):

            if (

                "PID" in line

                and "%CPU" in line

                and "COMMAND" in line

            ):

                header_index = index

                break

        if header_index is None:

            return processes

        for line in lines[header_index + 1:]:

            parts = line.split()

            if len(parts) < 12:

                continue

            try:

                cpu = float(parts[8])

                mem = float(parts[9])

            except ValueError:

                continue

            processes.append(
                {
                    "name": parts[11],
                    "cpu": cpu,
                    "mem": mem,
                }
            )

        return processes

    # ==========================================================
    # Parse /proc/diskstats
    # ==========================================================

    def parse_diskstats(
        self,
        output,
        device,
    ):

        for line in output.splitlines():

            parts = line.split()

            if len(parts) < 10:

                continue

            if parts[2] != device:

                continue

            return {
                "sectors_read": int(parts[5]),
                "sectors_written": int(parts[9]),
            }

        return None

    # ==========================================================
    # Parse /proc/net/dev
    # ==========================================================

    def parse_net_dev(
        self,
        output,
        interface,
    ):

        for line in output.splitlines():

            line = line.strip()

            if ":" not in line:

                continue

            name, data = line.split(":", 1)

            if name.strip() != interface:

                continue

            fields = data.split()

            if len(fields) < 9:

                return None

            return {
                "rx_bytes": int(fields[0]),
                "tx_bytes": int(fields[8]),
            }

        return None

    # ==========================================================
    # Disk I/O Rates (MB/s from delta sector counts)
    # ==========================================================

    def disk_io_rates(
        self,
        current,
        previous,
        elapsed_seconds,
    ):

        if (

            current is None

            or previous is None

            or not elapsed_seconds

            or elapsed_seconds <= 0

        ):

            return {
                "disk_read_mb_s": None,
                "disk_write_mb_s": None,
            }

        read_delta = current["sectors_read"] - previous["sectors_read"]

        write_delta = current["sectors_written"] - previous["sectors_written"]

        if read_delta < 0 or write_delta < 0:

            return {
                "disk_read_mb_s": None,
                "disk_write_mb_s": None,
            }

        return {
            "disk_read_mb_s": round((read_delta * 512) / (1024 ** 2) / elapsed_seconds, 2),
            "disk_write_mb_s": round((write_delta * 512) / (1024 ** 2) / elapsed_seconds, 2),
        }

    # ==========================================================
    # Network I/O Rates (MB/s from delta byte counts)
    # ==========================================================

    def net_io_rates(
        self,
        current,
        previous,
        elapsed_seconds,
    ):

        if (

            current is None

            or previous is None

            or not elapsed_seconds

            or elapsed_seconds <= 0

        ):

            return {
                "net_rx_mb_s": None,
                "net_tx_mb_s": None,
            }

        rx_delta = current["rx_bytes"] - previous["rx_bytes"]

        tx_delta = current["tx_bytes"] - previous["tx_bytes"]

        if rx_delta < 0 or tx_delta < 0:

            return {
                "net_rx_mb_s": None,
                "net_tx_mb_s": None,
            }

        return {
            "net_rx_mb_s": round(rx_delta / (1024 ** 2) / elapsed_seconds, 2),
            "net_tx_mb_s": round(tx_delta / (1024 ** 2) / elapsed_seconds, 2),
        }

    # ==========================================================
    # Parse GraphDB Metrics
    # ==========================================================

    def parse_graphdb(
        self,
        output,
    ):

        metrics = {}

        for line in output.splitlines():

            line = line.strip()

            if not line:

                continue

            if line.startswith("#"):

                continue

            parts = line.split()

            if len(parts) != 2:

                continue

            key = parts[0]

            value = parts[1]

            try:

                value = float(value)

            except ValueError:

                pass

            metrics[key] = value

        return metrics