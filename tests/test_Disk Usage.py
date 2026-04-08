import pytest
from unittest import mock
from disk_usage import analyze_volumes, get_temp_usage, report_health_status

@pytest.fixture
def mock_stat_result():
    return mock.Mock(st_size=1024, st_mode=33188)

@pytest.fixture
def mock_disk_usage_result():
    return mock.Mock(total=1000000000, used=500000000, free=500000000)

@pytest.fixture
def mock_filesystem_ops(mock_stat_result, mock_disk_usage_result):
    with mock.patch('disk_usage.os.path.exists') as mock_exists, \
         mock.patch('disk_usage.os.stat') as mock_stat, \
         mock.patch('disk_usage.shutil.disk_usage') as mock_disk_usage:
        mock_exists.return_value = True
        mock_stat.return_value = mock_stat_result
        mock_disk_usage.return_value = mock_disk_usage_result
        yield mock_exists, mock_stat, mock_disk_usage

@pytest.fixture
def mock_api_client():
    with mock.patch('disk_usage.api_client') as mock_api:
        mock_api.post_status.return_value = mock.Mock(status_code=200, json=lambda: {"status": "ok"})
        yield mock_api

class TestAnalyzeVolumes:
    
    def test_analyze_volumes_success(self, mock_filesystem_ops):
        paths = ['/var/project', '/tmp/data']
        result = analyze_volumes(paths)
        assert 'volumes' in result
        assert len(result['volumes']) == 2
        for vol in result['volumes']:
            assert 'path' in vol
            assert 'size' in vol

    def test_analyze_volumes_empty_list(self, mock_filesystem_ops):
        paths = []
        result = analyze_volumes(paths)
        assert result['volumes'] == []
        assert result['status'] == 'success'
        assert result['error'] is None

    def test_analyze_volumes_permission_error(self, mock_filesystem_ops, monkeypatch):
        mock_exists, mock_stat, mock_disk_usage = mock_filesystem_ops
        mock_exists.side_effect = PermissionError("No access")
        
        paths = ['/root/secret']
        result = analyze_volumes