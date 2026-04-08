import pytest
import unittest.mock as mock
from log_rotation_status import check_log_rotation, get_log_metadata, check_disk_capacity


@pytest.fixture
def mock_os_path():
    with mock.patch('log_rotation_status.os.path') as mock_os_path:
        mock_os_path.exists.return_value = True
        mock_os_path.getsize.return_value = 1024
        yield mock_os_path


@pytest.fixture
def mock_subprocess():
    with mock.patch('log_rotation_status.subprocess') as mock_subprocess:
        mock_subprocess.check_output.return_value = b'active'
        yield mock_subprocess


@pytest.fixture
def mock_os_stat():
    with mock.patch('log_rotation_status.os.stat') as mock_os_stat:
        stat_result = mock.Mock()
        stat_result.st_size = 50000
        mock_os_stat.return_value = stat_result
        yield mock_os_stat


@pytest.fixture
def valid_log_path():
    return "/var/log/app.log"


@pytest.fixture
def rotated_log_path():
    return "/var/log/app.log.1"


class TestCheckLogRotation:
    @pytest.mark.parametrize("log_path, expected_size, expected_active", [
        ("/var/log/app.log", 1024, True),
        ("/var/log/app.log.1", 51200, True),
        ("/var/log/app.log.2", 102400, True),
    ])
    def test_check_rotation_valid_files(self, mock_os_path, valid_log_path, rotated_log_path, expected_size, expected_active):
        mock_os_path.getsize.return_value = expected_size
        with mock.patch('log_rotation_status.os.path.exists', return_value=True):
            result = check_log_rotation(valid_log_path)
            assert result['status'] == 'healthy'
            assert result['file_exists'] is True
            assert 'log_size' in result

    def test_check_rotation_missing_file(self, mock_os_path):
        with mock.patch('log_rotation_status.os.path.exists', return_value=False):
            result = check_log_rotation("/nonexistent/path.log")
            assert result['status'] == 'error'
            assert result['error'] == 'File not found'
            assert result['file_exists'] is False

    def test_check_rotation_zero_size(self, mock_os_path):
        mock_os_path.getsize.return_value = 0
        with mock.patch('log_rotation_status.os.path.exists', return_value=True):
            result = check_log_rotation(valid_log_path)
            assert result['status'] == 'warning'
            assert result['file_exists'] is True


class TestGetLogMetadata:
    @pytest.mark.parametrize("filename, should_exist", [
        ("app.log", True),
        ("app.log.1", True),
        ("app.log.2", True),
    ])
    def test_get_metadata_success(self, mock_os_path, mock_os_stat, filename, should_exist):
        mock_os_path.exists.return_value = should_exist
        result = get_log_metadata(f"/var/log/{filename}")
        assert 'path' in result
        assert 'size' in result
        if should_exist:
            assert result['exists'] is True

    def test_get_metadata_path_error(self, mock_os_path):
        mock_os_path.exists.return_value = False
        result = get_log_metadata("/var/log/invalid.log")
        assert result['exists'] is False
        assert 'error' in result

    def test_get_metadata_permissions_error(self, mock_os_path, mock_os_stat):
        mock_os_path.exists.return_value = True
        mock_os_stat.side_effect = PermissionError("No access")
        result = get_log_metadata("/var/log/app.log")
        assert result['error'] == "Permission denied"
        assert result['exists'] is False


class TestCheckDiskCapacity:
    @pytest.mark.parametrize("available_gb, threshold, expected_status", [
        (50, 80, 'healthy'),
        (10, 80, 'warning'),
        (1, 80, 'critical'),
    ])
    def test_disk_health_variations(self, mock_subprocess, available_gb, threshold, expected_status):
        with mock.patch('log_rotation_status.psutil.disk_usage', return_value=mock.Mock(free=available_gb * 1024 * 1024 * 1024, total=100 * 1024 * 1024 * 1024)):
            result = check_disk_capacity(threshold=threshold)
            assert result['status'] == expected_status
            assert 'usage_percent' in result

    def test_disk_check_failure(self, mock_subprocess):
        with mock.patch('log_rotation_status.psutil.disk_usage', side_effect=Exception("IO error")):
            result = check_disk_capacity(threshold=80)
            assert result['status'] == 'error'
            assert 'error' in result

    def test_disk_check_no_threshold(self, mock_subprocess):
        with mock.patch('log_rotation_status.psutil.disk_usage', return_value=mock.Mock(free=50000000000, total=100000000000)):
            result = check_disk_capacity()
            assert result['status'] == 'healthy'