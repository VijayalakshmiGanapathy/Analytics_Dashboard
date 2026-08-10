'''

test_upload_manager.py

'''


from pathlib import Path
from unittest.mock import MagicMock, mock_open, patch, call

import pytest

from config.constants import STUDY_BASE_URL,SAVE_DOMAINS_ENDPOINT

from core.upload_manager import UploadManager


class TestUploadManagerConfiguration:
    """Tests for UploadManager configuration."""

    def test_init(self):
        """Verify UploadManager initializes correctly."""

        # Arrange
        client = MagicMock()
        monitor = MagicMock()

        # Act
        manager = UploadManager(
            client=client,
            monitor=monitor,
        )

        # Assert
        assert manager.client == client
        assert manager.monitor == monitor


class TestUploadManagerBehavior:
    """Tests for UploadManager behavior."""


    # ==========================================================
    # UM_001 - upload_file()
    # ==========================================================


    @patch("builtins.open", new_callable=mock_open, read_data=b"csv")
    def test_upload_file_success(self, mock_file):
        """
            Test ID : UM_001

            Verify upload_file() uploads a valid CSV file successfully.
        """

        # Arrange
        manager = UploadManager(MagicMock())

        file_path = Path("DM.csv")

        response = MagicMock()
        response.json.return_value = {
            "status": "success",
        }

        manager.client.post.return_value = response

        # Act
        result = manager.upload_file(
            "B01_DM",
            file_path,
        )

        # Assert
        assert result == {
            "status": "success",
        }

        manager.client.post.assert_called_once()

        _, kwargs = manager.client.post.call_args

        assert kwargs["params"]["domain"] == "DM"


    # ==========================================================
    # UM_002 - upload_file_suppqual()
    # ==========================================================


    @patch("builtins.open", new_callable=mock_open, read_data=b"csv")
    def test_upload_file_suppqual(self, mock_file):
        """
            Test ID : UM_002
            
            Verify SUPP domains are mapped to SUPPQUAL.
        """

        # Arrange
        manager = UploadManager(MagicMock())

        file_path = Path("SUPPAE.csv")

        response = MagicMock()
        response.json.return_value = {}

        manager.client.post.return_value = response

        # Act
        manager.upload_file(
            "B01_DM",
            file_path,
        )

        # Assert
        _, kwargs = manager.client.post.call_args

        assert kwargs["params"]["domain"] == "SUPPQUAL"




    # ==========================================================
    # UM_003 - upload_file_url()
    # ==========================================================

    @patch("builtins.open", new_callable=mock_open, read_data=b"csv")
    def test_upload_file_url(self, mock_file):
        """
            Test ID : UM_003
            
            Verify upload endpoint is correct.
        """

        # Arrange
        manager = UploadManager(MagicMock())

        response = MagicMock()
        response.json.return_value = {}

        manager.client.post.return_value = response

        # Act
        manager.upload_file(
            "B01_DM",
            Path("DM.csv"),
        )

        # Assert
        args, _ = manager.client.post.call_args

        assert (
            args[0]
            == f"{STUDY_BASE_URL}/study/studies/B01_DM/files/upload"
        )



    # ==========================================================
    # UM_004 - upload_file_api_failure()
    # ==========================================================

    @patch("builtins.open", new_callable=mock_open, read_data=b"csv")
    def test_upload_file_api_failure(self, mock_file):
        """
            Test ID : UM_004
            
            Verify upload API exceptions are propagated.
        """

        # Arrange
        manager = UploadManager(MagicMock())

        manager.client.post.side_effect = Exception(
            "Upload Failed"
        )

        # Act / Assert
        with pytest.raises(Exception, match="Upload Failed"):
            manager.upload_file(
                "B01_DM",
                Path("DM.csv"),
            )


    # ==========================================================
    # UM_005 - get_record_count()
    # ==========================================================

    @patch(
        "builtins.open",
        new_callable=mock_open,
        read_data=(
            "ID,NAME\n"
            "1,John\n"
            "2,Jane\n"
            "3,David\n"
        ),
    )
    def test_get_record_count_success(self, mock_file):
        """
        Test ID : UM_005

        Verify get_record_count() returns the correct number of
        records excluding the header row.
        """

        # Arrange
        manager = UploadManager(MagicMock())

        # Act
        count = manager.get_record_count(
            Path("DM.csv")
        )

        # Assert
        assert count == 3


    # ==========================================================
    # UM_006 - get_record_count()
    # ==========================================================

    @patch(
    "builtins.open",
    new_callable=mock_open,
    read_data="ID,NAME\n",
)
    def test_get_record_count_header_only(self, mock_file):
        """
        Test ID : UM_006

        Verify get_record_count() returns zero when the CSV
        contains only the header row.
        """

        # Arrange
        manager = UploadManager(MagicMock())

        # Act
        count = manager.get_record_count(
            Path("DM.csv")
        )

        # Assert
        assert count == 0


    # ==========================================================
    # UM_007 - get_record_count()
    # ==========================================================

    @patch(
        "builtins.open",
        side_effect=FileNotFoundError,
    )
    def test_get_record_count_file_not_found(self, mock_file):
        """
        Test ID : UM_007

        Verify FileNotFoundError is propagated when the CSV
        file does not exist.
        """

        # Arrange
        manager = UploadManager(MagicMock())

        # Act / Assert
        with pytest.raises(FileNotFoundError):
            manager.get_record_count(
                Path("DM.csv")
            )


    #==========================================================
    #UM_008 - upload_batch()
    #==========================================================

    @patch("core.upload_manager.success")
    @patch("core.upload_manager.info")
    @patch("core.upload_manager.StepTimer")
    @patch.object(UploadManager, "upload_file")
    @patch.object(UploadManager, "get_record_count")
    def test_upload_batch_single_file(
        self,
        mock_record_count,
        mock_upload_file,
        mock_timer_class,
        mock_info,
        mock_success,
    ):
        """
        Test ID : UM_008

        Verify upload_batch() uploads a single CSV file successfully.
        """

        # Arrange
        mock_record_count.return_value = 10
        mock_upload_file.return_value = {"status": "success"}

        total_timer = MagicMock()
        file_timer = MagicMock()

        total_timer.stop.return_value = 5.0
        file_timer.stop.return_value = 1.0

        mock_timer_class.side_effect = [
            total_timer,
            file_timer,
        ]

        manager = UploadManager(MagicMock())

        batch = MagicMock()
        dirty = MagicMock()

        csv_file = MagicMock()
        csv_file.name = "DM.csv"

        dirty.glob.return_value = [csv_file]
        batch.__truediv__.return_value = dirty

        # Act
        manager.upload_batch("B01_DM", batch)

        # Assert
        mock_record_count.assert_called_once_with(csv_file)
        mock_upload_file.assert_called_once_with(
            "B01_DM",
            csv_file,
        )


    #==========================================================
    #UM_009 - upload_batch()
    #==========================================================

    @patch("core.upload_manager.StepTimer")
    @patch.object(UploadManager, "upload_file")
    @patch.object(UploadManager, "get_record_count")
    def test_upload_batch_multiple_files(
        self,
        mock_record_count,
        mock_upload_file,
        mock_timer_class,
    ):
        """
        Test ID : UM_009

        Verify upload_batch() uploads multiple CSV files.
        """

        # Arrange
        mock_record_count.side_effect = [10, 20]

        mock_upload_file.side_effect = [
            {"status": "success"},
            {"status": "success"},
        ]

        timers = [MagicMock() for _ in range(3)]

        timers[0].stop.return_value = 5
        timers[1].stop.return_value = 1
        timers[2].stop.return_value = 1

        mock_timer_class.side_effect = timers

        manager = UploadManager(MagicMock())

        batch = MagicMock()
        dirty = MagicMock()

        dm = Path("DM.csv")
        ae = Path("AE.csv")

        dirty.glob.return_value = [
            ae,
            dm,
        ]
        batch.__truediv__.return_value = dirty

        # Act
        manager.upload_batch("B01_DM", batch)

        # Assert
        assert mock_upload_file.call_count == 2
        assert mock_record_count.call_count == 2


    #==========================================================
    #UM_010 - upload_batch()
    #==========================================================
    
    @patch("core.upload_manager.warning")
    @patch("core.upload_manager.StepTimer")
    @patch.object(UploadManager, "upload_file")
    @patch.object(UploadManager, "get_record_count")
    def test_upload_batch_existing_file(
        self,
        mock_record_count,
        mock_upload_file,
        mock_timer_class,
        mock_warning,
    ):
        """
        Test ID : UM_010

        Verify existing datasets are skipped.
        """

        # Arrange
        mock_record_count.return_value = 5

        mock_upload_file.return_value = {
            "status": "exists",
        }

        total = MagicMock()
        file_timer = MagicMock()

        total.stop.return_value = 5
        file_timer.stop.return_value = 1

        mock_timer_class.side_effect = [
            total,
            file_timer,
        ]

        manager = UploadManager(MagicMock())

        batch = MagicMock()
        dirty = MagicMock()

        csv_file = MagicMock()
        csv_file.name = "DM.csv"

        dirty.glob.return_value = [csv_file]
        batch.__truediv__.return_value = dirty

        # Act
        manager.upload_batch("B01_DM", batch)

        # Assert
        mock_warning.assert_called_once()


    #==========================================================
    #UM_011 - upload_batch()
    #==========================================================

    @patch("core.upload_manager.StepTimer")
    @patch.object(UploadManager, "upload_file")
    @patch.object(UploadManager, "get_record_count")
    def test_upload_batch_monitor_enabled(
        self,
        mock_record_count,
        mock_upload_file,
        mock_timer_class,
    ):
        """
        Test ID : UM_011

        Verify monitor methods are called during upload.
        """

        mock_record_count.return_value = 10
        mock_upload_file.return_value = {"status": "success"}

        timers = [MagicMock(), MagicMock()]
        timers[0].stop.return_value = 5
        timers[1].stop.return_value = 1

        mock_timer_class.side_effect = timers

        monitor = MagicMock()

        manager = UploadManager(
            MagicMock(),
            monitor=monitor,
        )

        batch = MagicMock()
        dirty = MagicMock()

        csv_file = MagicMock()
        csv_file.name = "DM.csv"

        dirty.glob.return_value = [csv_file]
        batch.__truediv__.return_value = dirty

        manager.upload_batch("B01_DM", batch)

        monitor.capture.assert_called_once()
        monitor.batch_info.assert_called_once()
        monitor.record_step_timeline.assert_called_once()


    #==========================================================
    #UM_012 - upload_batch()
    #==========================================================

    @patch("core.upload_manager.StepTimer")
    @patch.object(UploadManager, "upload_file")
    @patch.object(UploadManager, "get_record_count")
    def test_upload_batch_without_monitor(
        self,
        mock_record_count,
        mock_upload_file,
        mock_timer_class,
    ):
        """
        Test ID : UM_012

        Verify upload_batch() executes successfully without a monitor.
        """

        mock_record_count.return_value = 10
        mock_upload_file.return_value = {"status": "success"}

        timers = [MagicMock(), MagicMock()]
        timers[0].stop.return_value = 5
        timers[1].stop.return_value = 1

        mock_timer_class.side_effect = timers

        manager = UploadManager(MagicMock())

        batch = MagicMock()
        dirty = MagicMock()

        csv_file = MagicMock()
        csv_file.name = "DM.csv"

        dirty.glob.return_value = [csv_file]
        batch.__truediv__.return_value = dirty

        # Act
        manager.upload_batch("B01_DM", batch)

        # Assert
        assert mock_upload_file.called


    # ==========================================================
    # UM_014 - upload_batch()
    # ==========================================================

    @patch("core.upload_manager.StepTimer")
    @patch.object(UploadManager, "upload_file")
    @patch.object(UploadManager, "get_record_count")
    def test_upload_batch_record_count_failure(
        self,
        mock_record_count,
        mock_upload_file,
        mock_timer_class,
    ):
        """
        Test ID : UM_014

        Verify upload_batch() propagates an exception when
            get_record_count() fails.
        """

        # Arrange
        mock_record_count.side_effect = FileNotFoundError

        total_timer = MagicMock()
        file_timer = MagicMock()

        mock_timer_class.side_effect = [
            total_timer,
            file_timer,
        ]

        manager = UploadManager(MagicMock())

        batch = MagicMock()
        dirty = MagicMock()

        csv_file = Path("DM.csv")

        dirty.glob.return_value = [csv_file]
        batch.__truediv__.return_value = dirty

        # Act / Assert
        with pytest.raises(FileNotFoundError):
            manager.upload_batch(
                "B01_DM",
                batch,
            )



    # ==========================================================
    # UM_015 - upload_batch()
    # ==========================================================

    @patch("core.upload_manager.success")
    @patch("core.upload_manager.StepTimer")
    def test_upload_batch_empty_folder(
        self,
        mock_timer_class,
        mock_success,
    ):
        """
        Test ID : UM_015

        Verify upload_batch() handles an empty
        imputed folder successfully.
        """

        # Arrange
        total_timer = MagicMock()
        total_timer.stop.return_value = 2.5

        mock_timer_class.return_value = total_timer

        manager = UploadManager(MagicMock())

        batch = MagicMock()
        dirty = MagicMock()

        dirty.glob.return_value = []

        batch.__truediv__.return_value = dirty

        # Act
        manager.upload_batch(
            "B01_DM",
            batch,
        )

        # Assert
        mock_success.assert_called_once()


    # ==========================================================
    # UM_016 - upload_batch()
    # ==========================================================

    @patch("core.upload_manager.StepTimer")
    @patch.object(UploadManager, "upload_file")
    @patch.object(UploadManager, "get_record_count")
    def test_upload_batch_record_timeline(
        self,
        mock_record_count,
        mock_upload_file,
        mock_timer_class,
    ):
        """
        Test ID : UM_016

        Verify upload_batch() records the upload
        timeline in the execution monitor.
        """

        # Arrange
        mock_record_count.return_value = 15

        mock_upload_file.return_value = {
            "status": "success",
        }

        total_timer = MagicMock()
        file_timer = MagicMock()

        total_timer.stop.return_value = 3.0
        file_timer.stop.return_value = 1.0

        mock_timer_class.side_effect = [
            total_timer,
            file_timer,
        ]

        monitor = MagicMock()

        manager = UploadManager(
            MagicMock(),
            monitor=monitor,
        )

        batch = MagicMock()
        dirty = MagicMock()

        csv_file = Path("DM.csv")

        dirty.glob.return_value = [csv_file]
        batch.__truediv__.return_value = dirty

        # Act
        manager.upload_batch(
            "B01_DM",
            batch,
        )

        # Assert
        monitor.record_step_timeline.assert_called_once()