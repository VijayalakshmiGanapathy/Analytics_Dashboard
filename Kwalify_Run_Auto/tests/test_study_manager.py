from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from core.study_manager import StudyManager
from config.constants import CREATED_BY

class TestStudyManagerConfiguration:
    """Tests for StudyManager configuration."""

    def test_init(self):
        """Verify StudyManager initializes correctly."""

        # Arrange
        client = MagicMock()
        monitor = MagicMock()

        # Act
        manager = StudyManager(
            client=client,
            monitor=monitor,
            run_mode="single",
            batch="B01",
        )

        # Assert
        assert manager.client == client
        assert manager.monitor == monitor
        assert manager.run_mode == "single"
        assert manager.single_batch == "B01"


class TestStudyManagerBehavior:
    """Tests for StudyManager behavior."""  

    def test_get_batches_folder_missing(self):
        """Verify FileNotFoundError when batch folder is missing."""

        # Arrange
        manager = StudyManager(MagicMock())
        manager.batch_folder = MagicMock()
        manager.batch_folder.exists.return_value = False

        # Act / Assert
        with pytest.raises(FileNotFoundError):
            manager.get_batches() 


    def test_get_batches_single_batch_missing(self):
        """Verify FileNotFoundError when the requested batch is missing."""

        # Arrange
        manager = StudyManager(
            MagicMock(),
            run_mode="single",
            batch="B01",
        )

        batch_folder = MagicMock()
        batch_folder.exists.return_value = True

        missing_batch = MagicMock()
        missing_batch.exists.return_value = False

        batch_folder.__truediv__.return_value = missing_batch

        manager.batch_folder = batch_folder

        # Act / Assert
        with pytest.raises(FileNotFoundError):
            manager.get_batches() 


    def test_get_batches_single_success(self):
        """Verify single batch is returned."""

        # Arrange
        manager = StudyManager(
            MagicMock(),
            run_mode="single",
            batch="B01",
        )

        batch_folder = MagicMock()
        batch_folder.exists.return_value = True

        batch = MagicMock(spec=Path)
        batch.exists.return_value = True

        batch_folder.__truediv__.return_value = batch

        manager.batch_folder = batch_folder

        # Act
        result = manager.get_batches()

        # Assert
        assert result == [batch]



    def test_get_batches_all_mode(self):
        """Verify all batch folders are returned."""

        # Arrange
        manager = StudyManager(
            MagicMock(),
            run_mode="all",
        )

        batch_folder = MagicMock()
        batch_folder.exists.return_value = True

        folder1 = Path("B01")
        folder2 = Path("B02")

        batch_folder.iterdir.return_value = [
            folder2,
            folder1,
        ]

        manager.batch_folder = batch_folder

        # Patch is_dir() for the Path objects
        with patch.object(Path, "is_dir", return_value=True):

            # Act
            result = manager.get_batches()

        # Assert
        assert result == [folder1, folder2]


    def test_get_batches_empty_folder(self):
        """Verify empty list is returned when no batch folders exist."""

        # Arrange
        manager = StudyManager(
            MagicMock(),
            run_mode="all",
        )

        batch_folder = MagicMock()
        batch_folder.exists.return_value = True
        batch_folder.iterdir.return_value = []

        manager.batch_folder = batch_folder

        # Act
        result = manager.get_batches()

        # Assert
        assert result == []


    def test_get_existing_studies(self):
        """Verify existing study IDs are returned."""

        # Arrange
        manager = StudyManager(MagicMock())

        response = MagicMock()
        response.json.return_value = {
            "resp": [
                {"study_id": "B01"},
                {"study_id": "B02"},
                {"study_id": "B03"},
            ]
        }

        manager.client.get.return_value = response

        # Act
        studies = manager.get_existing_studies()

        # Assert
        assert studies == {
            "B01",
            "B02",
            "B03",
        }


    def test_get_existing_studies_api_failure(self):
        """Verify API exceptions are propagated."""

        # Arrange
        manager = StudyManager(MagicMock())

        manager.client.get.side_effect = Exception(
            "API Failure"
        )

        # Act / Assert
        with pytest.raises(Exception, match="API Failure"):
            manager.get_existing_studies()


    @patch.object(StudyManager, "get_existing_studies")
    def test_study_exists_true(
        self,
        mock_existing,
    ):
        """Verify study_exists returns True."""

        # Arrange
        mock_existing.return_value = {
            "B01",
            "B02",
        }

        manager = StudyManager(MagicMock())

        # Act
        result = manager.study_exists("B01")

        # Assert
        assert result is True


    @patch.object(StudyManager, "get_existing_studies")
    def test_study_exists_false(
        self,
        mock_existing,
    ):
        """Verify study_exists returns False."""

        # Arrange
        mock_existing.return_value = {
            "B01",
            "B02",
        }

        manager = StudyManager(MagicMock())

        # Act
        result = manager.study_exists("B10")

        # Assert
        assert result is False


    @patch("core.study_manager.success")
    @patch("core.study_manager.StepTimer")
    def test_create_study_success(
        self,
        mock_timer_class,
        mock_success,
    ):
        """Verify create_study returns API response."""

        # Arrange
        timer = MagicMock()
        timer.stop.return_value = 1.25
        mock_timer_class.return_value = timer

        manager = StudyManager(MagicMock())

        response = MagicMock()
        response.json.return_value = {
            "status": "success"
        }

        manager.client.post.return_value = response

        # Act
        result = manager.create_study("B01_DM")

        # Assert
        assert result == {
            "status": "success"
        }

        timer.start.assert_called_once()
        timer.stop.assert_called_once()
        mock_success.assert_called_once()


    @patch("core.study_manager.StepTimer")
    def test_create_study_payload(
        self,
        mock_timer_class,
    ):
        """Verify correct payload is sent."""

        timer = MagicMock()
        timer.stop.return_value = 1
        mock_timer_class.return_value = timer

        manager = StudyManager(MagicMock())

        response = MagicMock()
        response.json.return_value = {}

        manager.client.post.return_value = response

        # Act
        manager.create_study("B01_DM")

        # Assert
        _, kwargs = manager.client.post.call_args

        payload = kwargs["json"]

        assert payload["study_id"] == "B01_DM"
        assert payload["study_title"] == "B01_DM"
        assert payload["protocol_number"] == "B01"
        assert payload["status"] == "Active"
        assert payload["created_by"] == CREATED_BY


    @patch("core.study_manager.StepTimer")
    def test_create_study_monitor_enabled(
        self,
        mock_timer_class,
    ):
        """Verify monitor.capture is called."""

        timer = MagicMock()
        timer.stop.return_value = 1
        mock_timer_class.return_value = timer

        monitor = MagicMock()

        manager = StudyManager(
            MagicMock(),
            monitor=monitor,
        )

        response = MagicMock()
        response.json.return_value = {}

        manager.client.post.return_value = response

        # Act
        manager.create_study("B01_DM")

        # Assert
        monitor.capture.assert_called_once_with(
            batch="B01_DM",
            step="Before Study Creation",
        )


    @patch("core.study_manager.StepTimer")
    def test_create_study_without_monitor(
        self,
        mock_timer_class,
    ):
        """Verify create_study works without monitor."""

        timer = MagicMock()
        timer.stop.return_value = 1
        mock_timer_class.return_value = timer

        manager = StudyManager(MagicMock())

        response = MagicMock()
        response.json.return_value = {}

        manager.client.post.return_value = response

        # Act
        result = manager.create_study("B01_DM")

        # Assert
        assert result == {}


    @patch("core.study_manager.StepTimer")
    def test_create_study_api_failure(
        self,
        mock_timer_class,
    ):
        """Verify API exception is propagated."""

        timer = MagicMock()
        mock_timer_class.return_value = timer

        manager = StudyManager(MagicMock())

        manager.client.post.side_effect = Exception(
            "API Failure"
        )

        with pytest.raises(Exception, match="API Failure"):
            manager.create_study("B01_DM")



    @patch("core.study_manager.StepTimer")
    def test_create_study_invalid_json(
        self,
        mock_timer_class,
    ):
        """Verify JSON parsing errors are propagated."""

        timer = MagicMock()
        timer.stop.return_value = 1
        mock_timer_class.return_value = timer

        manager = StudyManager(MagicMock())

        response = MagicMock()
        response.json.side_effect = ValueError(
            "Invalid JSON"
        )

        manager.client.post.return_value = response

        with pytest.raises(ValueError, match="Invalid JSON"):
            manager.create_study("B01_DM")


    @patch("core.study_manager.info")
    def test_get_batch_domains(self, mock_info):
        """Verify domains are detected from CSV files."""

        manager = StudyManager(MagicMock())

        batch = MagicMock()
        batch.name = "B01"

        dirty = MagicMock()

        ae = MagicMock()
        ae.stem = "AE"

        dm = MagicMock()
        dm.stem = "DM"

        dirty.glob.return_value = [ae, dm]

        batch.__truediv__.return_value = dirty

        domains = manager.get_batch_domains(batch)

        assert domains == ["AE", "DM"]

        mock_info.assert_called_once() 


    @patch("core.study_manager.info")
    def test_get_batch_domains_suppqual(self, mock_info):
        """Verify SUPP domains are mapped correctly."""

        manager = StudyManager(MagicMock())

        batch = MagicMock()

        dirty = MagicMock()

        supp = MagicMock()
        supp.stem = "SUPPAE"

        dirty.glob.return_value = [supp]

        batch.__truediv__.return_value = dirty

        domains = manager.get_batch_domains(batch)

        assert domains == ["SUPPQUAL"]


    @patch("core.study_manager.info")
    def test_get_batch_domains_empty(self, mock_info):
        """Verify empty folder returns no domains."""

        manager = StudyManager(MagicMock())

        batch = MagicMock()

        dirty = MagicMock()
        dirty.glob.return_value = []

        batch.__truediv__.return_value = dirty

        domains = manager.get_batch_domains(batch)

        assert domains == []


    @patch("core.study_manager.info")
    def test_get_batch_domains_monitor(self, mock_info):
        """Verify monitor receives batch information."""

        monitor = MagicMock()

        manager = StudyManager(
            MagicMock(),
            monitor=monitor,
        )

        batch = MagicMock()
        batch.name = "B01"

        dirty = MagicMock()

        dm = MagicMock()
        dm.stem = "DM"

        dirty.glob.return_value = [dm]

        batch.__truediv__.return_value = dirty

        manager.get_batch_domains(batch)

        monitor.batch_info.assert_called_once_with(
            batch="B01",
            domain_count=1,
        )


    def test_get_domain_mapping(self):
        """Verify domain mapping is returned."""

        manager = StudyManager(MagicMock())

        response = MagicMock()

        response.json.return_value = {
            "resp": {
                "domains": [
                    {
                        "domain_code": "AE",
                        "domain_def_id": 1,
                    },
                    {
                        "domain_code": "DM",
                        "domain_def_id": 2,
                    },
                ]
            }
        }

        manager.client.get.return_value = response

        mapping = manager.get_domain_mapping()

        assert mapping == {
            "AE": 1,
            "DM": 2,
        }



    def test_get_domain_mapping_api_failure(self):
        """Verify API exceptions are propagated."""

        manager = StudyManager(MagicMock())

        manager.client.get.side_effect = Exception(
            "API Failure"
        )

        with pytest.raises(Exception, match="API Failure"):
            manager.get_domain_mapping()



    @patch("core.study_manager.success")
    @patch("core.study_manager.StepTimer")
    @patch.object(StudyManager, "get_domain_mapping")
    def test_save_domains_success(
        self,
        mock_mapping,
        mock_timer_class,
        mock_success,
    ):
        """Verify domains are saved successfully."""

        # Arrange
        mock_mapping.return_value = {
            "AE": 1,
            "DM": 2,
        }

        timer = MagicMock()
        timer.stop.return_value = 1.20
        mock_timer_class.return_value = timer

        manager = StudyManager(MagicMock())

        response = MagicMock()
        response.json.return_value = {
            "status": "success",
        }

        manager.client.post.return_value = response

        # Act
        result = manager.save_domains(
            "B01_DM",
            ["AE", "DM"],
        )

        # Assert
        assert result == {
            "status": "success",
        }

        manager.client.post.assert_called_once()

        timer.start.assert_called_once()
        timer.stop.assert_called_once()

        mock_success.assert_called_once()


    @patch("core.study_manager.StepTimer")
    @patch.object(StudyManager, "get_domain_mapping")
    def test_save_domains_unknown_domains(
        self,
        mock_mapping,
        mock_timer_class,
    ):
        """Verify unknown domains are ignored."""

        mock_mapping.return_value = {
            "AE": 1,
        }

        timer = MagicMock()
        timer.stop.return_value = 1
        mock_timer_class.return_value = timer

        manager = StudyManager(MagicMock())

        response = MagicMock()
        response.json.return_value = {}

        manager.client.post.return_value = response

        # Act
        manager.save_domains(
            "B01_DM",
            ["AE", "XX"],
        )

        # Assert
        _, kwargs = manager.client.post.call_args

        assert kwargs["json"]["domain_def_ids"] == [1]



    @patch("core.study_manager.StepTimer")
    @patch.object(StudyManager, "get_domain_mapping")
    def test_save_domains_empty(
        self,
        mock_mapping,
        mock_timer_class,
    ):
        """Verify empty domain list is handled."""

        mock_mapping.return_value = {
            "AE": 1,
        }

        timer = MagicMock()
        timer.stop.return_value = 1
        mock_timer_class.return_value = timer

        manager = StudyManager(MagicMock())

        response = MagicMock()
        response.json.return_value = {}

        manager.client.post.return_value = response

        # Act
        manager.save_domains(
            "B01_DM",
            [],
        )

        # Assert
        _, kwargs = manager.client.post.call_args

        assert kwargs["json"]["domain_def_ids"] == []


    @patch("core.study_manager.StepTimer")
    @patch.object(StudyManager, "get_domain_mapping")
    def test_save_domains_api_failure(
        self,
        mock_mapping,
        mock_timer_class,
    ):
        """Verify API failures are propagated."""

        mock_mapping.return_value = {
            "AE": 1,
        }

        timer = MagicMock()
        mock_timer_class.return_value = timer

        manager = StudyManager(MagicMock())

        manager.client.post.side_effect = Exception(
            "API Failure"
        )

        # Act / Assert
        with pytest.raises(Exception, match="API Failure"):
            manager.save_domains(
                "B01_DM",
                ["AE"],
            )