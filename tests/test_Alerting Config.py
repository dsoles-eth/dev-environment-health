import pytest
from unittest import mock
import alerting_config

@pytest.fixture
def mock_config_data():
    return {
        "cpu_threshold": 80,
        "memory_threshold": 90,
        "disk_threshold": 95
    }

@pytest.fixture
def mock_metrics():
    return {
        "cpu": 85,
        "memory": 92,
        "disk": 96
    }