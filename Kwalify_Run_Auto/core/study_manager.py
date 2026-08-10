"""
Study manager.

Responsible for determining which batch folders need to be processed.
"""

from config.config import (
    BATCHES_FOLDER,
    RUN_MODE,
    SINGLE_BATCH,
)

from config.constants import (
    STUDY_BASE_URL,
    STUDIES_ENDPOINT,
    SPONSOR,
    EXPECTED_SUBJECT_COUNT,
    SDTM_VERSION,
    SDTM_VERSION_ID,
    STUDY_DESCRIPTION_SUFFIX,
    CREATED_BY,
    DOMAINS_ENDPOINT,
)

from core.logger import info, success
from core.timer import StepTimer


class StudyManager:

    def __init__(
        self,
        client,
        monitor=None,
        run_mode=None,
        batch=None,
    ):
        self.client = client
        self.monitor = monitor
        self.batch_folder = BATCHES_FOLDER

        self.run_mode = (
            run_mode
            or RUN_MODE
        )

        self.single_batch = (
            batch
            or SINGLE_BATCH
        )

    def get_batches(self):
        """
        Return a list of batch folders to process.
        """

        if not self.batch_folder.exists():
            raise FileNotFoundError(
                f"Batch folder not found:\n{self.batch_folder}"
            )

        if self.run_mode.lower() == "single":

            batch = self.batch_folder / self.single_batch

            if not batch.exists():
                raise FileNotFoundError(
                    f"Batch '{self.single_batch}' not found."
                )

            return [batch]

        return sorted(
            folder
            for folder in self.batch_folder.iterdir()
            if folder.is_dir()
        )

    def get_existing_studies(self):
        """
        Retrieve all existing study IDs.
        """

        response = self.client.get(
            f"{STUDY_BASE_URL}{STUDIES_ENDPOINT}"
        )

        data = response.json()

        return {
            study["study_id"]
            for study in data["resp"]
        }

    def study_exists(self, study_name):
        """
        Check whether a study already exists.
        """

        return study_name in self.get_existing_studies()

    def create_study(self, batch_name):
        """
        Create a new study.
        """

        if self.monitor:

            self.monitor.capture(
                batch=batch_name,
                step="Before Study Creation",
            )

        timer = StepTimer()
        timer.start()

        payload = {
            "study_id": batch_name,
            "protocol_number": batch_name[:3],
            "study_title": batch_name,
            "phase": "",
            "therapeutic_area": "",
            "principle_investigator": "",
            "expected_subject_count": EXPECTED_SUBJECT_COUNT,
            "study_description": (
                f"{batch_name} {STUDY_DESCRIPTION_SUFFIX}"
            ),
            "sdtm_version": SDTM_VERSION,
            "sdtm_version_id": SDTM_VERSION_ID,
            "ct_version": "",
            "status": "Active",
            "sponsor": SPONSOR,
            "created_by": CREATED_BY,
        }

        response = self.client.post(
            f"{STUDY_BASE_URL}{STUDIES_ENDPOINT}",
            json=payload,
        )

        elapsed = timer.stop()

        success(
            f"Study created ({elapsed:.2f}s)"
        )

        return response.json()

    def get_batch_domains(self, batch_path):
        """
        Read all CSV files and determine required SDTM domains.
        """

        dirty_folder = batch_path / "imputed"

        domains = set()

        for file in dirty_folder.glob("*.csv"):

            filename = file.stem.upper()

            if filename.startswith("SUPP"):
                domains.add("SUPPQUAL")
            else:
                domains.add(filename[:2])

        info(f"Domains detected: {', '.join(sorted(domains))}")

        if self.monitor:
            self.monitor.batch_info(
                batch=batch_path.name,
                domain_count=len(domains),
            )

        return sorted(domains)

    def get_domain_mapping(self):
        """
        Get SDTM domain IDs.
        """

        response = self.client.get(
            f"{STUDY_BASE_URL}{DOMAINS_ENDPOINT}"
        )

        data = response.json()

        mapping = {}

        for domain in data["resp"]["domains"]:
            mapping[
                domain["domain_code"]
            ] = domain["domain_def_id"]

        return mapping

    def save_domains(self, study_name, domains):
        """
        Save selected domains to study.
        """

        timer = StepTimer()
        timer.start()

        mapping = self.get_domain_mapping()

        domain_ids = []

        for domain in domains:
            if domain in mapping:
                domain_ids.append(
                    mapping[domain]
                )

        payload = {
            "domain_def_ids": domain_ids,
            "created_by": CREATED_BY,
        }

        response = self.client.post(
            f"{STUDY_BASE_URL}/study/studies/{study_name}/domains",
            json=payload,
        )

        success(
            f"{len(domain_ids)} domains configured ({timer.stop():.2f}s)"
        )

        return response.json()